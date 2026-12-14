"""Step 3g: the question on three more leagues (PLAN.md section 6g). Was it only Juventus?

The rules were fixed and published before this script was first run (PLAN.md section 6g,
DECISIONS.md D58-D59). This script only applies them. It reads Serie A and the same season of
La Liga, the Premier League and Ligue 1, with each event's team named as in the match file
(matched by team id), and writes two tables in results/:
- leagues_checks.csv: the data checks of the three more leagues (PLAN.md sections 5 and 6g, D60).
  If one fails, the script stops before anything else is calculated.
- leagues_league.csv: for each league, all its team-matches together, the non-penalty shots,
  their xG and goals, the own goals and the possessions, and the same per team-match.

Run from the project root:
    .venv\\Scripts\\python src\\03g_leagues.py
"""
import sys
from dataclasses import asdict

import pandas as pd

import checks
import leagues
import metrics
import sbdata
from config import (
    BEST_DEFENCES_TABLE,
    COMPETITION_NAME,
    MISSING_MATCHES,
    N_TEAMS,
    OTHER_LEAGUES,
    RESULTS_DIR,
    ROOT,
    SEASON_NAME,
)

# Team names with accents ("Atlético Madrid") must not stop the run on a console that cannot show them.
sys.stdout.reconfigure(errors="backslashreplace")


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
    if not same_as_step_3(table.set_index("league").loc[COMPETITION_NAME]):
        return 1
    for row in table.itertuples():
        print(
            f"{row.league}: {row.matches} matches, {row.shots} non-penalty shots, {row.goals} goals, "
            f"xG {row.xg:.1f}; per team-match {row.shots_per_team_match:.2f} shots, "
            f"{row.xg_per_shot:.4f} xG per shot, {row.goals_per_xg:.3f} goals per xG"
        )
    write(table, "leagues_league.csv")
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


def same_as_step_3(serie_a: pd.Series) -> bool:
    """Serie A read here, with the teams named by id, must give the numbers of step 3 (team_metrics.csv)."""
    step_3 = pd.read_csv(RESULTS_DIR / "team_metrics.csv", encoding="utf-8")
    expected = {
        "team_matches": step_3["matches"].sum(),
        "shots": step_3["shots_conceded"].sum(),
        "goals": step_3["goals_conceded_from_shots"].sum(),
        "own_goals": step_3["own_goals_conceded"].sum(),
        "possessions": step_3["opponent_possessions"].sum(),
    }
    different = {name: (serie_a[name], value) for name, value in expected.items() if serie_a[name] != value}
    # team_metrics.csv rounds each of the 20 teams' xG to 4 decimals.
    if abs(serie_a["xg"] - step_3["xg_conceded"].sum()) > N_TEAMS * 0.00005:
        different["xg"] = (serie_a["xg"], step_3["xg_conceded"].sum())
    if different:
        print(f"STOP  Serie A read here differs from results/team_metrics.csv (here, step 3): {different}")
    return not different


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
