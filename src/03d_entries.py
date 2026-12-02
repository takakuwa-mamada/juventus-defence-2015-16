"""Step 3d: the fourth question (PLAN.md section 6d). Where did the opponents' attacks stop?

Run from the project root:
    .venv\\Scripts\\python src\\03d_entries.py

The rules were fixed and published before this script was first run (PLAN.md
section 6d, DECISIONS.md D41-D42). This script only applies them. It writes three tables in results/:
- entries_league.csv: the league's possessions, entries and non-penalty shots, and the three steps of
  section 6d per team-match (possessions, share of entries, shots per entry), for all the possessions and
  for the check (only the possessions that started outside the final third). Shown, not judged.
- entries_teams.csv: the same for every team, per match, with its gap from the league split into the
  possession part, the entry part and the shots-per-entry part, and ranks. First all the possessions, then
  the check, each compared with the league counted in the same way;
- entries_tests.csv: the parts and the two judgements for Juventus, with their rules and results, and then
  the same for the check.
"""
import sys

import numpy as np
import pandas as pd

import entries
import metrics
import sbdata
import where_how
from config import (
    COMPETITION_NAME,
    FINAL_THIRD_X,
    MOSTLY_BEFORE_THE_FINAL_THIRD,
    N_RANDOM_SETS,
    RESULTS_DIR,
    ROOT,
    SEASON_NAME,
    SEED,
    SUPPORTED_SHARE,
    TEAM,
)

# The ways of counting the possessions: the rows of entries_league.csv, the first column of entries_teams.csv,
# and the end of the names of the columns of entries.team_match_counts.
COUNTED = {
    "all": "",
    "started outside the final third (the check)": "_outside",
}
# The three factors of section 6d (columns of entries_league.csv and entries_teams.csv), and their parts.
FACTORS = ["possessions_per_team_match", "share_of_entries", "shots_per_entry"]
PARTS = ["possession_part", "entry_part", "shots_per_entry_part"]
# The name of each part in entries_tests.csv, and what it measures.
PART_ROWS = {
    "possession_part": ("possession part", "possession part: the logarithm of the ratio of possessions per match "
                        "(team / league) / the logarithm of the ratio of shots per match x the gap"),
    "entry_part": ("entry part", "entry part: the same with the share of entries"),
    "shots_per_entry_part": ("shots-per-entry part", "shots-per-entry part: the same with the shots per entry"),
}

# The rules of PLAN.md section 6d, written from the settings in config.py.
RANDOM_SETS_TEXT = f"{N_RANDOM_SETS:,} random sets of whole team-matches (seed {SEED})"
ENTRIES_RULE = (
    f"supported if fewer than {SUPPORTED_SHARE:.0%} of {RANDOM_SETS_TEXT}, each with at least as many possessions "
    f"as {TEAM}'s opponents had, have a share of entries as low as {TEAM}'s, or lower"
)
SHOTS_PER_ENTRY_RULE = (
    f"supported if fewer than {SUPPORTED_SHARE:.0%} of {RANDOM_SETS_TEXT}, each with at least as many entries "
    f"as {TEAM} conceded, have as few shots per entry as {TEAM}, or fewer"
)
ENTRIES_RESULTS = (
    "supported: the opponents reached the final third in a lower share of their possessions than chance can explain",
    "not supported: the share of entries is within what chance can explain",
)
SHOTS_PER_ENTRY_RESULTS = (
    "supported: the opponents took fewer shots per entry than chance can explain",
    "not supported: the shots per entry are within what chance can explain",
)
CHECK_TEXT = "with only the possessions that started outside the final third, and the shots taken in them"
EXPECTATION_RULE = (
    f"mostly before the final third: the entry part is at least {MOSTLY_BEFORE_THE_FINAL_THIRD:.0%} (two thirds) "
    f"of the entry part + the shots-per-entry part (D42)"
)
SHOWN_ONLY = "shown, not judged"
POSSESSION_NOTE = "shown, not judged: possession was already judged in section 6 (D19)"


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
    teams = team_table(team_matches, league)
    sets = random_sets(team_matches, teams)
    if not same_random_orders(sets):
        return 1
    tests = judge(league, teams, team_matches, sets)
    if tests is None:
        return 1

    write_csv(league, "entries_league.csv")
    write_csv(teams, "entries_teams.csv")
    write_csv(tests, "entries_tests.csv")
    print_summary(possessions, league, teams, team_matches, sets, tests)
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


def team_table(team_matches: pd.DataFrame, league: pd.DataFrame) -> pd.DataFrame:
    """One row per team for each way of counting the possessions: the three factors per match, the gap in shots
    per match from the league counted in the same way, and its three parts (section 6d), with ranks.

    Rank 1 is the lowest value, the one that helps the defence most. Only the factors get a rank: a part also
    depends on the size of the team's whole gap, so its rank can differ from the rank of its factor. The ranks
    are shown only; they decide nothing.
    """
    tables = []
    for counted, end in COUNTED.items():
        in_league = league.set_index("possessions_counted").loc[counted]
        sums = team_matches.groupby("team").agg(
            team_matches=("match_id", "size"),
            possessions=("possessions" + end, "sum"),
            entries=("entries" + end, "sum"),
            shots=("shots" + end, "sum"),
        )
        rows = []
        for team, counts in sums.iterrows():
            team_factors = entries.factors(counts["possessions"], counts["entries"], counts["shots"], counts["team_matches"])
            parts = entries.split_gap(team_factors, tuple(in_league[FACTORS]))
            shots_per_match = counts["shots"] / counts["team_matches"]
            rows.append(
                {
                    "possessions_counted": counted,
                    "team": team,
                    **counts.to_dict(),
                    **dict(zip(FACTORS, team_factors)),
                    "shots_per_team_match": shots_per_match,
                    "gap": shots_per_match - in_league["shots_per_team_match"],
                    **dict(zip(PARTS, parts)),
                }
            )
        table = pd.DataFrame(rows)
        for factor in FACTORS:
            table["rank_" + factor] = metrics.ranks_lowest_first(table[factor])
        tables.append(table)
    teams = pd.concat(tables, ignore_index=True)
    # The rule says that the three parts add up to the gap exactly. Stop if they do not, beyond rounding.
    off = float((teams[PARTS].sum(axis=1) - teams["gap"]).abs().max())
    if off > 1e-9:
        raise ValueError(f"The three parts do not add up to the gap: off by up to {off}")
    return teams


def team_row(teams: pd.DataFrame, counted: str) -> pd.Series:
    return teams[(teams["possessions_counted"] == counted) & (teams["team"] == TEAM)].iloc[0]


def random_sets(team_matches: pd.DataFrame, teams: pd.DataFrame) -> dict[str, list[np.ndarray]]:
    """The random sets of section 6d, made as in section 6b, one list for each count that a judgement is made over.

    The key is the column of team_matches whose count fills the sets: up to TEAM's opponent possessions for the
    share of entries, and up to the entries that TEAM conceded for the shots per entry (also for the check).
    The same seed gives the same random order of the team-matches for every list; only the lengths differ.
    """
    sets = {}
    for counted, end in COUNTED.items():
        team = team_row(teams, counted)
        for count in ("possessions", "entries"):
            sets[count + end] = where_how.random_sets(
                team_matches[count + end].to_numpy(), int(team[count]), N_RANDOM_SETS, SEED
            )
    return sets


def same_random_orders(sets: dict[str, list[np.ndarray]]) -> bool:
    """Section 6d uses the same random orders for every judgement; only the length of the sets differs.

    So for every number i, the i-th set of each list must be the start of the longest i-th set.
    """
    lists = list(sets.values())
    for i in range(N_RANDOM_SETS):
        longest = max((one_list[i] for one_list in lists), key=len)
        if not all(np.array_equal(one_list[i], longest[: len(one_list[i])]) for one_list in lists):
            print(f"STOP  random set {i} does not follow the same random order in every judgement")
            return False
    print(f"The {N_RANDOM_SETS:,} random orders are the same for every judgement; only the length of the sets differs.")
    return True


def judge(
    league: pd.DataFrame, teams: pd.DataFrame, team_matches: pd.DataFrame, sets: dict[str, list[np.ndarray]]
) -> pd.DataFrame | None:
    """Apply each rule of PLAN.md section 6d to TEAM: all the possessions first, then the check.

    Returns None, after a STOP message, if the rule of my expectation does not apply (see expectation_row).
    """
    column = {name: team_matches[name].to_numpy(dtype=float) for name in entries.COUNT_COLUMNS}
    rows = [
        row("league", f"the league's non-penalty shots per team-match, over all {len(team_matches)} team-matches",
            league.set_index("possessions_counted").loc["all", "shots_per_team_match"], None, None, None,
            SHOWN_ONLY, SHOWN_ONLY),
    ]
    supported = {}
    for counted, end in COUNTED.items():
        team = team_row(teams, counted)
        name_end, measure_end = ("", "") if not end else (" (check)", f", {CHECK_TEXT}")
        rows.append(row("gap" + name_end, "non-penalty shots conceded per match minus the league's" + measure_end,
                        team["gap"], None, None, None, "the three parts add up to the gap", SHOWN_ONLY))
        for part, (name, measure) in PART_ROWS.items():
            note = POSSESSION_NOTE if part == "possession_part" else SHOWN_ONLY
            rows.append(row(name + name_end, measure + measure_end, team[part], None, None, None, note,
                            f"{team[part] / team['gap']:.0%} of the gap"))

        # Each random set is calculated in the same way as the team: all its counts added, then divided.
        share_sets = where_how.set_averages(column["entries" + end], column["possessions" + end], sets["possessions" + end])
        per_entry_sets = where_how.set_averages(column["shots" + end], column["entries" + end], sets["entries" + end])
        judgements = [
            ("entries", "share of entries: the share of the opponents' possessions that reached the final third "
             "with the ball", "share_of_entries", share_sets, ENTRIES_RULE, ENTRIES_RESULTS),
            ("shots per entry", "shots per entry: non-penalty shots conceded per entry", "shots_per_entry",
             per_entry_sets, SHOTS_PER_ENTRY_RULE, SHOTS_PER_ENTRY_RESULTS),
        ]
        for name, measure, factor, set_values, rule, (if_supported, if_not) in judgements:
            share = where_how.share_as_extreme(set_values, team[factor], lower_is_extreme=True)
            supported[name + name_end] = share < SUPPORTED_SHARE
            result = if_supported if supported[name + name_end] else if_not
            if end:
                result += (
                    "; the same judgement as with all possessions"
                    if supported[name + name_end] == supported[name]
                    else "; a different judgement from all possessions, so the result depends on the possessions "
                    "that started in the final third"
                )
            rows.append(row(name + name_end, measure + measure_end, team[factor], team["rank_" + factor],
                            "lowest first", share, rule + measure_end, result))
        if not end:
            expectation = expectation_row(team)
            if expectation is None:
                return None
            rows.append(expectation)
    tests = pd.DataFrame(rows)
    tests["rank_of_20"] = tests["rank_of_20"].astype("Int64")  # whole numbers, empty where there is no rank
    return tests


def expectation_row(team: pd.Series) -> dict | None:
    """My expectation (D42), with all the possessions: the entry part is two thirds or more of the entry part +
    the shots-per-entry part.

    The rule is made for a sum below zero: fewer shots than the league, after the possession part. The published
    team table already showed this before the rules were fixed (D42), so the script stops if it is not so.
    """
    two_parts = team["entry_part"] + team["shots_per_entry_part"]
    if two_parts >= 0:
        print(f"STOP  {TEAM}'s entry part + shots-per-entry part is not below zero, so the rule of my expectation "
              f"(D42) does not apply")
        return None
    share = team["entry_part"] / two_parts
    met = share >= MOSTLY_BEFORE_THE_FINAL_THIRD
    result = f"{'met' if met else 'not met'}: the entry part is {share:.0%} of the two parts"
    if share > 1:
        result += ", so the shots-per-entry part has the other sign"
    elif share < 0:
        result += ", so the entry part has the other sign"
    return row("my expectation", "share of the entry part in the entry part + the shots-per-entry part", share,
               None, None, None, EXPECTATION_RULE, result)


def row(part, measure, value, rank, rank_order, share, rule, result) -> dict:
    return {
        "part": part,
        "measure": measure,
        "value": float(value),
        "rank_of_20": rank,
        "rank_order": rank_order,
        "share_of_random_sets": share,
        "rule": rule,
        "result": result,
    }


def write_csv(frame: pd.DataFrame, name: str) -> None:
    out = RESULTS_DIR / name
    out.parent.mkdir(parents=True, exist_ok=True)
    # 4 decimal places, as in steps 3b and 3c; ranks and judgements were made before rounding.
    frame.to_csv(out, index=False, encoding="utf-8", lineterminator="\n", float_format="%.4f")
    print(f"Written: {out.relative_to(ROOT).as_posix()}")


def print_summary(
    possessions: pd.DataFrame,
    league: pd.DataFrame,
    teams: pd.DataFrame,
    team_matches: pd.DataFrame,
    sets: dict[str, list[np.ndarray]],
    tests: pd.DataFrame,
) -> None:
    never = possessions["first_x"].isna()
    print(f"\nLeague: {len(possessions):,} possessions. An entry reached x >= {FINAL_THIRD_X} with the ball. "
          f"In {never.sum():,} possessions ({never.mean():.1%}) the team never had the ball.")
    for counted, end in COUNTED.items():
        in_league, team = league.set_index("possessions_counted").loc[counted], team_row(teams, counted)
        print(f"- {counted}: per match, possessions x share of entries x shots per entry = shots")
        for who, r in (("league", in_league), (TEAM, team)):
            print(f"    {who}: {r['possessions_per_team_match']:.1f} x {r['share_of_entries']:.1%} x "
                  f"{r['shots_per_entry']:.3f} = {r['shots_per_team_match']:.2f}")
        for count in ("possessions", "entries"):
            counts = team_matches[count + end].to_numpy()
            sizes = np.array([len(s) for s in sets[count + end]])
            totals = np.array([counts[s].sum() for s in sets[count + end]])
            print(f"    random sets filled with {count}: {sizes.min()}-{sizes.max()} team-matches, "
                  f"{totals.min():,}-{totals.max():,} {count} (mean {totals.mean():,.1f})")
    for test in tests.itertuples():
        rank = "" if pd.isna(test.rank_of_20) else f", rank {test.rank_of_20} of 20 ({test.rank_order})"
        share = "" if pd.isna(test.share_of_random_sets) else f", random sets as low: {test.share_of_random_sets:.1%}"
        print(f"- {test.part}: {test.value:.4f}{rank}{share}\n    -> {test.result}")


if __name__ == "__main__":
    sys.exit(main())
