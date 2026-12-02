"""Step 3d: the fourth question (PLAN.md section 6d). Where did the opponents' attacks stop?

Run from the project root:
    .venv\\Scripts\\python src\\03d_entries.py

The rules were fixed and published before this script was first run (PLAN.md
section 6d, DECISIONS.md D41-D42). This script only applies them. It writes, in results/:
- entries_league.csv: the league's possessions, entries and non-penalty shots, and the three steps of
  section 6d per team-match (possessions, share of entries, shots per entry), for all the possessions and
  for the check (only the possessions that started outside the final third). Shown, not judged.
"""
import sys

import pandas as pd

import entries
import sbdata
from config import COMPETITION_NAME, FINAL_THIRD_X, RESULTS_DIR, ROOT, SEASON_NAME

# The rows of entries_league.csv, and the end of the names of the columns of entries.team_match_counts.
COUNTED = {
    "all": "",
    "started outside the final third (the check)": "_outside",
}


def main() -> int:
    competitions = sbdata.read_json("competitions.json")
    competition_id, season_id = sbdata.find_season(competitions, COMPETITION_NAME, SEASON_NAME)
    matches = sbdata.matches_table(sbdata.read_json(f"matches/{competition_id}/{season_id}.json"))
    print(f"Reading the events of {len(matches)} matches...", flush=True)
    rows = []
    for match_id in matches["match_id"]:
        rows.extend(entries.possession_summaries(sbdata.read_json(f"events/{match_id}.json"), match_id))
    possessions = pd.DataFrame(rows, columns=entries.POSSESSION_COLUMNS)
    team_matches = entries.team_match_counts(possessions, matches)
    if not same_as_step_3(team_matches):
        return 1

    league = league_table(team_matches)
    write_csv(league, "entries_league.csv")
    print_summary(possessions, league)
    return 0


def same_as_step_3(team_matches: pd.DataFrame) -> bool:
    """Every team's opponent possessions and non-penalty shots conceded must be the ones of step 3.

    Step 3 counted them in another way (results/team_metrics.csv), so a mistake in how this step reads the
    possessions or the shots, for example a penalty counted as a shot, would show here.
    """
    published = pd.read_csv(RESULTS_DIR / "team_metrics.csv", encoding="utf-8").set_index("team")
    sums = team_matches.groupby("team")[["possessions", "shots"]].sum().reindex(published.index)
    wrong = [
        team
        for team in published.index
        if sums.loc[team, "possessions"] != published.loc[team, "opponent_possessions"]
        or sums.loc[team, "shots"] != published.loc[team, "shots_conceded"]
    ]
    for team in wrong:
        print(f"STOP  {team}: the opponent possessions or the shots conceded differ from step 3 (results/team_metrics.csv)")
    if not wrong:
        print(f"The opponent possessions and the shots conceded of all {len(published)} teams match step 3.")
    return not wrong


def league_table(team_matches: pd.DataFrame) -> pd.DataFrame:
    """The league's numbers, with all the team-matches together, as section 6d compares every team with them."""
    n = len(team_matches)
    rows = []
    for counted, end in COUNTED.items():
        possessions, entered, shots = (int(team_matches[name + end].sum()) for name in ("possessions", "entries", "shots"))
        per_match, share, per_entry = entries.factors(possessions, entered, shots, n)
        rows.append(
            {
                "possessions_counted": counted,
                "team_matches": n,
                "possessions": possessions,
                "entries": entered,
                "shots": shots,
                "possessions_per_team_match": per_match,
                "share_of_entries": share,
                "shots_per_entry": per_entry,
                "shots_per_team_match": shots / n,
            }
        )
    return pd.DataFrame(rows)


def write_csv(frame: pd.DataFrame, name: str) -> None:
    out = RESULTS_DIR / name
    out.parent.mkdir(parents=True, exist_ok=True)
    # 4 decimal places, as in steps 3b and 3c.
    frame.to_csv(out, index=False, encoding="utf-8", lineterminator="\n", float_format="%.4f")
    print(f"Written: {out.relative_to(ROOT).as_posix()}")


def print_summary(possessions: pd.DataFrame, league: pd.DataFrame) -> None:
    never = possessions["first_x"].isna()
    print(f"\nLeague: {len(possessions):,} possessions. An entry reached x >= {FINAL_THIRD_X} with the ball. "
          f"In {never.sum():,} possessions ({never.mean():.1%}) the team never had the ball.")
    for row in league.itertuples():
        print(f"- {row.possessions_counted}: {row.possessions:,} possessions, {row.entries:,} entries, {row.shots:,} "
              f"non-penalty shots. Per team-match: {row.possessions_per_team_match:.1f} possessions x "
              f"{row.share_of_entries:.1%} entries x {row.shots_per_entry:.3f} shots per entry = "
              f"{row.shots_per_team_match:.2f} shots")


if __name__ == "__main__":
    sys.exit(main())
