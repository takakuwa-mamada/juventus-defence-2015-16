"""Tests for the key calculations of the question on three more leagues (PLAN.md section 6g, D11).

Run from the project root:
    .venv\\Scripts\\python -m pytest
"""
import json

import pandas as pd
import pytest

import checks
import leagues
import sbdata


def round_robin(teams, missing=()):
    """Every team plays every other team at home and away, except the (home, away) pairs in missing."""
    pairs = [(home, away) for home in teams for away in teams if home != away and (home, away) not in missing]
    return pd.DataFrame(
        {
            "match_id": range(1, len(pairs) + 1),
            "home_team": [home for home, _ in pairs],
            "away_team": [away for _, away in pairs],
            "home_score": 1,
            "away_score": 0,
        }
    )


def test_fixture_check_allows_only_the_listed_missing_matches():
    teams = ["A", "B", "C"]
    assert checks.check_fixtures(round_robin(teams), n_teams=3).passed

    one_missing = round_robin(teams, missing={("B", "A")})
    # A missing match fails, unless it is the one listed; listing another match fails.
    assert not checks.check_fixtures(one_missing, n_teams=3).passed
    assert checks.check_fixtures(one_missing, n_teams=3, missing={("B", "A")}).passed
    assert not checks.check_fixtures(one_missing, n_teams=3, missing={("C", "A")}).passed
    # A listed match that the data does have fails too: the list must be exactly what is missing.
    assert not checks.check_fixtures(round_robin(teams), n_teams=3, missing={("B", "A")}).passed


def test_events_are_named_as_in_the_match_file_by_team_id(tmp_path):
    matches_json = [
        {
            "match_id": 7,
            "home_team": {"home_team_id": 140, "home_team_name": "Stade Malherbe Caen"},
            "away_team": {"away_team_id": 147, "away_team_name": "Olympique de Marseille"},
        }
    ]
    names = sbdata.team_names_by_id(matches_json)
    assert names == {7: {140: "Stade Malherbe Caen", 147: "Olympique de Marseille"}}

    # In some Ligue 1 matches, the events use a shorter name than the match file, with the same team id.
    marseille, caen = {"id": 147, "name": "Marseille"}, {"id": 140, "name": "Caen"}
    goal = {
        "type": {"name": "Shot"},
        "team": dict(marseille),
        "possession_team": dict(marseille),
        "possession": 2,
        "period": 1,
        "minute": 10,
        "shot": {"outcome": {"name": "Goal"}, "type": {"name": "Open Play"}, "statsbomb_xg": 0.3},
    }
    tackle = {"type": {"name": "Duel"}, "team": dict(caen), "possession_team": dict(marseille), "possession": 2}
    (tmp_path / "events").mkdir()
    (tmp_path / "events" / "7.json").write_text(json.dumps([goal, tackle]), encoding="utf-8")

    events, n_events, possessions = sbdata.load_events([7], raw_dir=tmp_path, team_names=names)
    assert events["team"].tolist() == ["Olympique de Marseille"]
    assert n_events == {7: 2}
    assert possessions.to_dict("records") == [{"match_id": 7, "team": "Olympique de Marseille", "possessions": 1}]

    # Without the names, the events keep their own names, as for the first questions.
    events, _, _ = sbdata.load_events([7], raw_dir=tmp_path)
    assert events["team"].tolist() == ["Marseille"]

    # An event of a team that did not play in the match stops the run, in "team" or in "possession_team".
    stranger = {"id": 999, "name": "Someone else"}
    for key in ("team", "possession_team"):
        event = {"type": {"name": "Pass"}, "team": dict(caen), "possession_team": dict(marseille)}
        event[key] = dict(stranger)
        with pytest.raises(ValueError, match="999"):
            sbdata.name_teams_by_id([event], names[7], match_id=7)


def test_fewest_conceded_is_per_match_and_keeps_exact_ties():
    # By the totals, C conceded the fewest (34), but per match A and B did (35 in 38 is fewer than 34 in 36).
    table = pd.DataFrame({"played": [38, 38, 36, 38], "goals_against": [35, 35, 34, 40]}, index=["A", "B", "C", "D"])
    assert leagues.fewest_conceded(table) == ["A", "B"]

    # 19 in 38 and 18 in 36 are exactly the same per match, so both teams are kept.
    table = pd.DataFrame({"played": [38, 36, 38], "goals_against": [19, 18, 20]}, index=["A", "B", "C"])
    assert leagues.fewest_conceded(table) == ["A", "B"]


def test_best_defence_checks_add_the_matches_that_are_not_in_the_open_data():
    # A 2-0 B, B 1-1 C, counted from the events.
    matches = pd.DataFrame({"match_id": [1, 2], "home_team": ["A", "B"], "away_team": ["B", "C"]})
    goals = pd.DataFrame({"match_id": [1, 2], "home_goals_events": [2, 1], "away_goals_events": [0, 1]})
    assert checks.conceded_from_events(matches, goals).to_dict() == {"A": 0, "B": 3, "C": 1}

    # From the final scores: P played 37 of its 38 matches in the open data, and conceded 0 in the missing one.
    table = pd.DataFrame({"played": [37, 38], "goals_against": [19, 30]}, index=["P", "Q"])
    reference = pd.DataFrame(
        {
            "league": ["L"],
            "team": ["P"],
            "name_on_source": ["P FC"],
            "played": [38],
            "goals_against": [19],
            "matches_not_in_data": [1],
            "goals_against_not_in_data": [0],
        }
    )
    assert checks.check_best_defences(table, reference, chosen=["P"]).passed
    assert checks.check_best_defences_events(table["goals_against"], table["played"], reference).passed

    # A typing mistake in the goals conceded, or a forgotten missing match, fails both checks.
    for wrong in (reference.assign(goals_against=20), reference.assign(matches_not_in_data=0)):
        assert not checks.check_best_defences(table, wrong, chosen=["P"]).passed
        assert not checks.check_best_defences_events(table["goals_against"], table["played"], wrong).passed
    # The goals conceded counted from the events must agree too.
    events_count = pd.Series({"P": 18, "Q": 30})
    assert not checks.check_best_defences_events(events_count, table["played"], reference).passed
    # The teams typed in must be the ones with the fewest goals conceded per match.
    assert not checks.check_best_defences(table, reference, chosen=["Q"]).passed
    assert not checks.check_best_defences(table, reference, chosen=["P", "Q"]).passed
