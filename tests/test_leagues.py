"""Tests for the key calculations of the question on three more leagues (PLAN.md section 6g, D11).

Run from the project root:
    .venv\\Scripts\\python -m pytest
"""
import json

import numpy as np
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


def test_team_table_splits_each_gap_into_three_parts_against_its_league():
    # Two teams, 2 matches each. The league, all 4 team-matches together: 10 shots per team-match,
    # 0.075 xG per shot, 4/3 goals per xG, 1 goal per team-match.
    conceded = pd.DataFrame(
        {"matches": [2, 2], "shots": [10, 30], "xg": [1.0, 2.0], "goals": [1, 3], "own_goals": [0, 1]},
        index=pd.Index(["A", "B"], name="team"),
    )
    table = leagues.team_table(conceded, pd.Series({"B": 180, "A": 200}))
    a, b = table.loc["A"], table.loc["B"]
    assert (a.shots_per_match, a.xg_per_shot, a.goals_per_xg, a.goals_per_match) == pytest.approx((5, 0.1, 1, 0.5))
    assert a.opponent_possessions_per_match == 100 and b.opponent_possessions_per_match == 90
    # A conceded 0.5 goals per match fewer than its league: half the shots, so its whole gap is the shots
    # part; its better chances and its fewer goals per xG cancel out. Worked out by hand with logarithms.
    assert (a.gap, a.shots_part, a.chances_part, a.goals_part) == pytest.approx((-0.5, -0.5, 0.207519, -0.207519), abs=1e-6)
    assert (b.gap, b.shots_part, b.chances_part, b.goals_part) == pytest.approx((0.5, 0.5, -0.145244, 0.145244), abs=1e-6)
    # Ranks in the league: 1 is the lowest, so the furthest below the league in a part.
    assert (a.rank_shots_per_match, a.rank_xg_per_shot, a.rank_goals_per_xg) == (1, 2, 1)
    assert (a.rank_shots_part, a.rank_chances_part, a.rank_goals_part) == (1, 2, 1)
    assert (a.rank_opponent_possessions_per_match, b.rank_opponent_possessions_per_match) == (2, 1)


def test_fewer_shots_and_weaker_chances_sets_share_their_random_orders():
    shots = np.array([5, 0, 3, 7, 2, 4, 6, 1])  # shots conceded in 8 team-matches
    first, until = leagues.random_sets(shots, n_played=3, target=12, n_sets=200, seed=1)
    for a, b in zip(first, until):
        assert len(a) == 3  # "fewer shots": as many team-matches as the team played
        assert shots[b].sum() >= 12 and shots[b[:-1]].sum() < 12  # "weaker chances": until the target
        shorter, longer = (a, b) if len(a) <= len(b) else (b, a)
        assert np.array_equal(longer[: len(shorter)], shorter)  # the same random order, cut at another place
    assert len({tuple(a.tolist()) for a in first}) > 1


def test_matched_xg_scales_each_shot_and_sets_any_result_above_1_to_1():
    assert leagues.matched_xg(np.array([0.5, 0.96, 0.02]), 1.05) == pytest.approx([0.525, 1.0, 0.021])


def test_the_same_way_as_juventus_is_fewer_shots_and_weaker_chances_but_not_fewer_goals_than_xg():
    assert leagues.same_way_as_juventus(fewer_shots=True, weaker_chances=True, fewer_goals=False)
    assert not leagues.same_way_as_juventus(fewer_shots=True, weaker_chances=True, fewer_goals=True)
    assert not leagues.same_way_as_juventus(fewer_shots=True, weaker_chances=False, fewer_goals=False)
    assert not leagues.same_way_as_juventus(fewer_shots=False, weaker_chances=True, fewer_goals=False)
