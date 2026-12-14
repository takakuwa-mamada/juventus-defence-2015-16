"""Step 3g: the question on three more leagues (PLAN.md section 6g). Was it only Juventus?

The rules were fixed and published before this script was first run (PLAN.md section 6g,
DECISIONS.md D58-D59). This script only applies them. It reads Serie A and the same season of
La Liga, the Premier League and Ligue 1, with each event's team named as in the match file
(matched by team id), and writes four tables in results/:
- leagues_checks.csv: the data checks of the three more leagues (PLAN.md sections 5 and 6g, D60).
  If one fails, the script stops before anything else is calculated.
- leagues_league.csv: for each league, all its team-matches together, the non-penalty shots,
  their xG and goals, the own goals and the possessions, and the same per team-match.
- leagues_teams.csv: every team of the four leagues: the measures, the three parts of its gap to
  its league in goals per match, and the ranks in its league (shown, not judged).
- leagues_tests.csv: the judgements of the best defence of each league, whether it conceded few
  goals in the same way as Juventus, my expectation, and the judgements that pass 5% / 15.

Run from the project root:
    .venv\\Scripts\\python src\\03g_leagues.py
"""
import sys
from dataclasses import asdict

import numpy as np
import pandas as pd

import checks
import leagues
import metrics
import own_xg
import sbdata
import where_how
from config import (
    BEST_DEFENCES_TABLE,
    COMPETITION_NAME,
    MISSING_MATCHES,
    N_RANDOM_SETS,
    N_REPLAYS,
    N_TEAMS,
    OTHER_LEAGUES,
    RESULTS_DIR,
    ROOT,
    SEASON_NAME,
    SEED,
    SOME_OF_THE_OTHERS,
    SUPPORTED_SHARE,
    TEAM,
)

# Team names with accents ("Atlético Madrid") must not stop the run on a console that cannot show them.
sys.stdout.reconfigure(errors="backslashreplace")

# The three judgements of section 6g, in the order of the three parts of the gap.
JUDGED = ("fewer shots", "weaker chances", "fewer goals than xG")
TEST_COLUMNS = [
    "league", "team", "part", "measure", "value", "league_value", "rank_in_league", "part_of_gap", "share_of_gap",
    "share_of_random_sets", "share_of_replays_at_or_below", "exact_chance_at_or_below", "rule", "result", "note",
]


def main() -> int:
    competitions = sbdata.read_json("competitions.json")
    reference = pd.read_csv(BEST_DEFENCES_TABLE, encoding="utf-8")
    check_rows, loaded = [], {}
    for league in (COMPETITION_NAME, *OTHER_LEAGUES):
        # Serie A is checked by 02_checks.py. The three more leagues get the same checks here (D60).
        if league != COMPETITION_NAME:
            found = checks.check_season(competitions, league, SEASON_NAME)
            if not found.passed:  # without the season's ids, nothing else can be checked
                check_rows.append({"league": league, **asdict(found)})
                break
        matches, events, n_events, possessions = load_league(competitions, league)
        if league != COMPETITION_NAME:
            results = [found] + data_checks(league, matches, events, n_events, reference)
            check_rows += [{"league": league, **asdict(result)} for result in results]
        loaded[league] = (matches, events, possessions)
    # Nothing is calculated from data that failed a check.
    if not finish_checks(check_rows):
        return 1

    table = pd.DataFrame([league_row(league, *data) for league, data in loaded.items()])
    teams = {
        league: leagues.team_table(
            metrics.conceded_table(matches, events, include_penalties=False),
            metrics.opponent_possessions(matches, possessions),
        )
        for league, (matches, events, possessions) in loaded.items()
    }
    if not same_as_step_3(teams[COMPETITION_NAME]):
        return 1
    for row in table.itertuples():
        print(
            f"{row.league}: {row.matches} matches, {row.shots} non-penalty shots, {row.goals} goals, "
            f"xG {row.xg:.1f}; per team-match {row.shots_per_team_match:.2f} shots, "
            f"{row.xg_per_shot:.4f} xG per shot, {row.goals_per_xg:.3f} goals per xG"
        )
    write(table, "leagues_league.csv")
    write(pd.concat(teams, names=["league", "team"]).reset_index(), "leagues_teams.csv")

    found = {}
    for league, (matches, events, _) in loaded.items():
        found |= judge_league(league, matches, events, teams[league])
    same_replay_as_step_3(found[(COMPETITION_NAME, TEAM)])
    tests = tests_table(found, teams)
    write(tests, "leagues_tests.csv")
    print_summary(tests)
    return 0


def load_league(competitions: list[dict], league: str):
    competition_id, season_id = sbdata.find_season(competitions, league, SEASON_NAME)
    matches_json = sbdata.read_json(f"matches/{competition_id}/{season_id}.json")
    matches = sbdata.matches_table(matches_json)
    print(f"{league}: reading the events of {len(matches)} matches...", flush=True)
    # Each event's team is named as in the match file, matched by team id (PLAN.md section 6g).
    events, n_events, possessions = sbdata.load_events(
        matches["match_id"].tolist(), team_names=sbdata.team_names_by_id(matches_json)
    )
    return matches, events, n_events, possessions


def data_checks(league: str, matches, events, n_events, reference: pd.DataFrame) -> list[checks.CheckResult]:
    """Checks 2 to 7 of PLAN.md section 5 for one of the three more leagues, with the changes of section 6g."""
    goals = checks.goals_per_match(matches, events)
    table = checks.league_table(matches)
    typed = reference[reference["league"] == league]
    return [
        checks.check_fixtures(matches, N_TEAMS, MISSING_MATCHES.get(league, frozenset())),
        checks.check_events_files(matches, n_events),
        checks.check_goals_vs_scores(matches, goals),
        checks.check_best_defences(table, typed, leagues.fewest_conceded(table)),
        checks.check_xg_range(events),
        checks.check_best_defences_events(checks.conceded_from_events(matches, goals), table["played"], typed),
    ]


def league_row(league: str, matches, events, possessions) -> dict:
    """The league's non-penalty shots, xG and goals, all its team-matches together (PLAN.md section 6g)."""
    conceded = metrics.conceded_table(matches, events, include_penalties=False)
    team_matches = int(conceded["matches"].sum())
    shots, xg, goals = int(conceded["shots"].sum()), float(conceded["xg"].sum()), int(conceded["goals"].sum())
    n_possessions = int(possessions["possessions"].sum())
    return {
        "league": league,
        "matches": len(matches),
        "team_matches": team_matches,
        "shots": shots,
        "xg": xg,
        "goals": goals,
        "own_goals": int(conceded["own_goals"].sum()),
        "possessions": n_possessions,
        "shots_per_team_match": shots / team_matches,
        "xg_per_shot": xg / shots,
        "goals_per_xg": goals / xg,
        "goals_per_team_match": goals / team_matches,
        "possessions_per_team_match": n_possessions / team_matches,
    }


def same_as_step_3(serie_a: pd.DataFrame) -> bool:
    """Serie A read here, with the teams named by id, must give each team's numbers of step 3 (team_metrics.csv)."""
    step_3 = pd.read_csv(RESULTS_DIR / "team_metrics.csv", encoding="utf-8").set_index("team")
    if sorted(serie_a.index) != sorted(step_3.index):
        print(f"STOP  Serie A's teams here differ from results/team_metrics.csv: {sorted(serie_a.index)}")
        return False
    here = serie_a.reindex(step_3.index)
    columns = {
        "matches": "matches",
        "shots": "shots_conceded",
        "goals": "goals_conceded_from_shots",
        "own_goals": "own_goals_conceded",
        "opponent_possessions": "opponent_possessions",
    }
    different = [name for name, theirs in columns.items() if not (here[name] == step_3[theirs]).all()]
    # team_metrics.csv rounds each team's xG to 4 decimals, so the two differ by less than 0.0001.
    if ((here["xg"] - step_3["xg_conceded"]).abs() >= 0.0001).any():
        different.append("xg")
    if different:
        print(f"STOP  Serie A read here differs from results/team_metrics.csv (step 3) in: {different}")
    return not different


def team_match_table(matches: pd.DataFrame, shots: pd.DataFrame) -> pd.DataFrame:
    """One row per team per match, in the order of metrics.opponents, as in steps 3b and 3d: the non-penalty
    shots that the team conceded and their xG. A team-match with no shot conceded is kept, with zeros."""
    sums = (
        shots.groupby(["match_id", "conceded_by"])
        .agg(shots=("xg", "size"), xg=("xg", "sum"))
        .reset_index()
        .rename(columns={"conceded_by": "team"})
    )
    keys = metrics.opponents(matches)[["match_id", "team"]]
    table = keys.merge(sums, on=["match_id", "team"], how="left", validate="one_to_one").fillna({"shots": 0, "xg": 0.0})
    table["shots"] = table["shots"].astype(int)
    if table["shots"].sum() != len(shots):
        raise ValueError("Some shots were not counted in any team-match")
    return table


def judge_league(league: str, matches, events, teams: pd.DataFrame) -> dict:
    """The shares of the judgements of the best defence of one league (PLAN.md section 6g), and the numbers
    of its check. The best defence is found again from the final scores, as check 5 did."""
    chosen = leagues.fewest_conceded(checks.league_table(matches))
    if league == COMPETITION_NAME and chosen != [TEAM]:
        sys.exit(f"STOP  The fewest goals conceded per match in {league}: {chosen}, not {TEAM}")
    shots = metrics.conceded_shots(matches, events, include_penalties=False)
    team_matches = team_match_table(matches, shots)
    n_shots = team_matches["shots"].to_numpy()
    goals_per_xg = teams["goals"].sum() / teams["xg"].sum()
    league_matched_xg = leagues.matched_xg(shots["xg"], goals_per_xg)
    print(f"{league}: {int((shots['xg'] * goals_per_xg > 1).sum())} non-penalty shots have a matched xG above 1, set to 1")

    found = {}
    for team in chosen:
        row = teams.loc[team]
        first, until = leagues.random_sets(n_shots, int(row["matches"]), int(row["shots"]), N_RANDOM_SETS, SEED)
        # The team's shots in the order of step 3, as the replays give each shot its random numbers in order.
        xg = shots.loc[shots["conceded_by"] == team, "xg"].to_numpy(float)
        matched = leagues.matched_xg(xg, goals_per_xg)
        found[(league, team)] = {
            # Same number of team-matches, so whole shots can be compared, with exact ties.
            "fewer shots": {"share": where_how.share_as_extreme(
                np.array([n_shots[one_set].sum() for one_set in first]), int(row["shots"]), lower_is_extreme=True
            )},
            "weaker chances": {"share": where_how.share_as_extreme(
                where_how.set_averages(team_matches["xg"].to_numpy(), n_shots, until), row["xg_per_shot"], lower_is_extreme=True
            )},
            "fewer goals than xG": replay(xg, int(row["goals"])),
            "check": replay(matched, int(row["goals"])) | {
                "value": row["goals"] / matched.sum(),
                "league_value": teams["goals"].sum() / league_matched_xg.sum(),
            },
        }
    return found


def replay(xg: np.ndarray, goals: int) -> dict:
    """The share of the replays of section 6 that end with as few goals or fewer, and its exact chance (D48)."""
    share = float((metrics.replay_goals(xg, N_REPLAYS, SEED) <= goals).mean())
    exact = own_xg.chance_at_or_below(xg, goals)
    # The share moves around the exact chance by about one spread. Four spreads away, they cannot come from the same shots.
    if abs(share - exact) > 4 * np.sqrt(exact * (1 - exact) / N_REPLAYS):
        sys.exit(f"STOP  The replays ({share:.4f}) are too far from the exact chance ({exact:.4f})")
    return {"share": share, "exact": exact}


def same_replay_as_step_3(juventus: dict) -> None:
    """Juventus's replay here must be that of step 3 (results/hypothesis_tests.csv): the same shots, in the same order."""
    published = pd.read_csv(RESULTS_DIR / "hypothesis_tests.csv", encoding="utf-8").set_index("part")
    if abs(juventus["fewer goals than xG"]["share"] - published.loc["goals about what xG predicted", "share_of_replays_at_or_below"]) >= 0.00005:
        sys.exit(f"STOP  {TEAM}'s replay here differs from results/hypothesis_tests.csv (step 3)")


def conclusions(found: dict, exact: bool) -> dict:
    """What the shares say: each judgement, whether each team conceded few goals in the same way as Juventus,
    how many of the four others did, and the judgements that pass 5% / 15. With exact=True, the replays are
    judged on their exact chance instead (shown, not judged; D48)."""
    def share(item: dict) -> float:
        return item["exact"] if exact and "exact" in item else item["share"]

    supported = {key: {part: share(item[part]) < SUPPORTED_SHARE for part in (*JUDGED, "check")} for key, item in found.items()}
    same_way = {key: leagues.same_way_as_juventus(*(says[part] for part in JUDGED)) for key, says in supported.items()}
    line = SUPPORTED_SHARE / (len(found) * len(JUDGED))
    return {
        "supported": supported,
        "same_way": same_way,
        "others": sum(same_way[key] for key in found if key != (COMPETITION_NAME, TEAM)),
        "line": line,
        "strict": [f"{team}: {part}" for (_, team), item in found.items() for part in JUDGED if share(item[part]) < line],
    }


def tests_table(found: dict, teams: dict[str, pd.DataFrame]) -> pd.DataFrame:
    """The judgements of section 6g, one team after another, then my expectation and the line of 5% / 15."""
    by_rule, by_exact = conclusions(found, exact=False), conclusions(found, exact=True)
    rows = []
    for (league, team), item in found.items():
        row, all_of_it = teams[league].loc[team], teams[league][["matches", "shots", "xg", "goals"]].sum()
        league_values = {
            "goals_per_match": all_of_it["goals"] / all_of_it["matches"],
            "shots_per_match": all_of_it["shots"] / all_of_it["matches"],
            "xg_per_shot": all_of_it["xg"] / all_of_it["shots"],
            "goals_per_xg": all_of_it["goals"] / all_of_it["xg"],
        }
        said, said_exact = by_rule["supported"][(league, team)], by_exact["supported"][(league, team)]

        def line(part, measure, column, part_column, rule, **more) -> dict:
            # The rank is that of the part: 1 is the team furthest below its league (D59). The gap ranks as goals per match.
            values = {"value": row[column], "league_value": league_values[column], "rank_in_league": row[f"rank_{part_column}"]}
            return {"league": league, "team": team, "part": part, "measure": measure, **values, "rule": rule, **more}

        def exact_note(part: str) -> str:
            if said_exact[part] == said[part]:
                return ""
            return f"if the exact chance were used instead of the replays: {'supported' if said_exact[part] else 'not supported'} (shown, not judged)"

        rows.append(line("gap", "goals conceded from non-penalty shots per match", "goals_per_match", "goals_per_match",
                         "the three parts add up to the gap; shown, not judged", part_of_gap=row["gap"], result="shown, not judged"))
        for part, measure, column, share_column, rule in [
            ("fewer shots", "non-penalty shots conceded per match", "shots_per_match", "share_of_random_sets",
             f"supported if fewer than {SUPPORTED_SHARE:.0%} of {N_RANDOM_SETS:,} random sets of whole team-matches of its league "
             f"(seed {SEED}), each with as many team-matches as {team} played, have as few non-penalty shots per match, or fewer"),
            ("weaker chances", "xG per non-penalty shot conceded", "xg_per_shot", "share_of_random_sets",
             f"supported if fewer than {SUPPORTED_SHARE:.0%} of {N_RANDOM_SETS:,} random sets of whole team-matches of its league "
             f"(seed {SEED}, the same random orders), each with at least as many non-penalty shots as {team} conceded, "
             "have an xG per shot as low, or lower"),
            ("fewer goals than xG", "goals conceded from non-penalty shots per xG", "goals_per_xg", "share_of_replays_at_or_below",
             f"replay {team}'s non-penalty shots conceded {N_REPLAYS:,} times (seed {SEED}), each a goal with a chance equal "
             f"to its xG; supported if fewer than {SUPPORTED_SHARE:.0%} of the replays end with as few goals as {team} "
             "conceded from them, or fewer"),
        ]:
            part_column = leagues.PARTS[JUDGED.index(part)]
            rows.append(line(
                part, measure, column, part_column, rule, part_of_gap=row[part_column], share_of_gap=row[part_column] / row["gap"],
                **{share_column: item[part]["share"]}, exact_chance_at_or_below=item[part].get("exact"),
                result="supported" if said[part] else "not supported", note=exact_note(part),
            ))
        same_as_main = said["check"] == said[JUDGED[-1]]
        rows.append({
            "league": league, "team": team, "part": "fewer goals than xG (check)",
            "measure": "goals conceded from non-penalty shots per xG, with each shot's xG matched to its league",
            "value": item["check"]["value"], "league_value": item["check"]["league_value"],
            "share_of_replays_at_or_below": item["check"]["share"], "exact_chance_at_or_below": item["check"]["exact"],
            "rule": "the same replay, with each shot's xG x its league's non-penalty goals / xG (a result above 1 is set to 1)",
            "result": "supported" if said["check"] else "not supported",
            "note": "; ".join(filter(None, [
                "the same as the main judgement" if same_as_main
                else "not the same as the main judgement: the result depends on how xG is matched to each league",
                exact_note("check"),
            ])),
        })
        rows.append({
            "league": league, "team": team, "part": "the same way as Juventus",
            "measure": "fewer shots and weaker chances supported, and fewer goals than xG not supported",
            "rule": "decided on the main judgements, not on the check", "result": same_way_text(team, said),
            "note": "" if by_exact["same_way"][(league, team)] == by_rule["same_way"][(league, team)]
            else f"if the exact chances were used instead of the replays: {'yes' if by_exact['same_way'][(league, team)] else 'no'} (shown, not judged)",
        })

    low, high = SOME_OF_THE_OTHERS
    n_others = len(found) - 1

    def expectation(n: int) -> str:
        return f"{'met' if low <= n <= high else 'not met'}: {n} of the {n_others} other teams"

    rows.append({
        "part": "my expectation", "measure": f"the number of the {n_others} other teams that conceded few goals in the same way as {TEAM}",
        "value": by_rule["others"], "rule": f"some: met if {low} to {high} of the {n_others} other teams (D59)",
        "result": expectation(by_rule["others"]),
        "note": "" if expectation(by_exact["others"]) == expectation(by_rule["others"])
        else f"if the exact chances were used instead of the replays: {expectation(by_exact['others'])} (shown, not judged)",
    })
    rows.append({
        "part": f"5% / {len(found) * len(JUDGED)}",
        "measure": f"the main judgements that are still supported with a line of {SUPPORTED_SHARE:.0%} / {len(found) * len(JUDGED)}, the number of judgements of section 6g",
        "value": by_rule["line"], "rule": "shown, not judged", "result": "; ".join(by_rule["strict"]) or "none",
        "note": "" if by_exact["strict"] == by_rule["strict"]
        else f"if the exact chances were used instead of the replays: {'; '.join(by_exact['strict']) or 'none'} (shown, not judged)",
    })
    tests = pd.DataFrame(rows, columns=TEST_COLUMNS)
    tests["rank_in_league"] = tests["rank_in_league"].astype("Int64")  # whole numbers, empty where there is no rank
    return tests


def same_way_text(team: str, said: dict) -> str:
    if leagues.same_way_as_juventus(*(said[part] for part in JUDGED)):
        return "yes"
    why = [f"{part} {'supported' if part == JUDGED[-1] else 'not supported'}" for part in JUDGED
           if said[part] == (part == JUDGED[-1])]
    text = "no: " + ", ".join(why)
    if team == TEAM:
        text += f" ({TEAM} itself does not come out this way; the definition stays as it is)"
    return text


def print_summary(tests: pd.DataFrame) -> None:
    for test in tests.itertuples():
        where = f"{test.team} ({test.league}), " if isinstance(test.team, str) else ""
        numbers = "" if pd.isna(test.value) else f": {test.value:.4f}"
        if not pd.isna(test.league_value):
            numbers += f" (league {test.league_value:.4f})"
        if not pd.isna(test.part_of_gap):
            numbers += f", part {test.part_of_gap:+.4f}"
            numbers += f" ({test.share_of_gap:.0%} of the gap)" if not pd.isna(test.share_of_gap) else ""
            numbers += f", rank {test.rank_in_league} in its league" if not pd.isna(test.rank_in_league) else ""
        for column, words in [("share_of_random_sets", "random sets as low"), ("share_of_replays_at_or_below", "replays at or below")]:
            if not pd.isna(getattr(test, column)):
                numbers += f", {words}: {getattr(test, column):.2%}"
        if not pd.isna(test.exact_chance_at_or_below):
            numbers += f" (exact chance {test.exact_chance_at_or_below:.2%})"
        note = f" [{test.note}]" if isinstance(test.note, str) and test.note else ""
        print(f"{where}{test.part}{numbers} -> {test.result}{note}")


def finish_checks(rows: list[dict]) -> bool:
    """Write the checks table, print one line per check, and return True only if every check passed."""
    write(pd.DataFrame(rows), "leagues_checks.csv")
    for row in rows:
        print(f"{'PASS' if row['passed'] else 'FAIL'}  {row['league']:<15} {row['check']:<2} {row['description']}")
        print(f"           {row['detail']}")
    failed = sum(not row["passed"] for row in rows)
    print(f"{len(rows) - failed} of {len(rows)} checks passed\n")
    return failed == 0


def write(frame: pd.DataFrame, name: str) -> None:
    out = RESULTS_DIR / name
    frame.to_csv(out, index=False, encoding="utf-8", lineterminator="\n", float_format="%.4f")
    print(f"-> {out.relative_to(ROOT).as_posix()}")


if __name__ == "__main__":
    sys.exit(main())
