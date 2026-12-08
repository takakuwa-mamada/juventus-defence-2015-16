"""Step 3e: the xG check (PLAN.md section 6e). Do the answers that use xG hold with an xG model of my own?

Run from the project root:
    .venv\\Scripts\\python src\\03e_own_xg.py

The rules were fixed and published before this script was first run (PLAN.md section 6e,
DECISIONS.md D46-D47). This script only applies them. It writes four tables in results/:
- own_xg_league.csv: how well each xG predicts the league's goals (the log loss, lower is better,
  and the AUC), for the league's share of goals given to every shot, StatsBomb's xG, my xG, and my
  xG with the goalkeeper's position (the check). Each shot of my xG comes from the model fitted
  without the team that conceded it.
- own_xg_coefficients.csv: the coefficients of my xG and of the check, fitted on all the league's
  shots. Each input was scaled to an average of 0 and a standard deviation of 1 before the fit, so a
  coefficient is the change in log(p / (1 - p)) for one standard deviation of its input; the table
  also gives each input's average and standard deviation.
- own_xg_teams.csv: for every team, with my xG and with the check, the xG per shot conceded, the xG
  conceded per match, goals minus xG, and their ranks (1 = lowest).
- own_xg_tests.csv: the two judgements of section 6e for Juventus with StatsBomb's xG (the results
  of section 6, not replaced), my xG and the check, side by side; and whether my expectation was met.
  Next to the share of the replays, it shows the exact chance that the replays estimate, and a note
  where using it instead would change a result (shown, not judged; D48).
"""
import sys

import numpy as np
import pandas as pd

import how_kinds
import metrics
import own_xg
import sbdata
from config import (
    COMPETITION_NAME, FAR_FEWER_SHARE, N_REPLAYS, N_TEAMS, RESULTS_DIR, SEASON_NAME, SEED, TEAM,
)

SHARE = "the league's share of goals, for every shot"
STATSBOMB = "StatsBomb's xG"
MAIN = "my xG"
CHECK = "my xG with the goalkeeper's position (check)"
MODELS = {MAIN: own_xg.INPUTS, CHECK: own_xg.INPUTS + own_xg.GK_INPUTS}
NO_KEEPER = "no goalkeeper in the frame"

# The two judgements of section 6, made again with each xG (PLAN.md section 6e). The words are those
# of step 3 (src/03_metrics.py), so the rows with StatsBomb's xG can be checked against its table.
WEAKEST = "weakest chances"
REPLAY = "goals about what xG predicted"
FIRST_RULE = f"supported only if {TEAM} is 1st (lowest) of the {N_TEAMS} teams; a shared first counts as first"
REPLAY_RULE = (
    f"replay the season {N_REPLAYS:,} times (seed {SEED}); far fewer goals than xG if fewer than "
    f"{FAR_FEWER_SHARE:.0%} of the replays end with as few goals as {TEAM} conceded, or fewer"
)
FAR_FEWER = "far fewer goals than xG: the keeper or luck also mattered"
NOT_FAR_FEWER = "not far fewer than xG: the gap is within what chance can explain (not proof of no luck)"


def load_shots(matches: pd.DataFrame) -> pd.DataFrame:
    """Every non-penalty shot of the season, with what the model needs, and the team that conceded it.

    The kinds and the places are read with the functions of sections 6b and 6c, so they are the same as there.
    """
    rows = []
    for match_id in matches["match_id"]:
        events = sbdata.read_json(f"events/{match_id}.json")
        kinds = sbdata.shot_kind_rows(events, match_id)
        frames = sbdata.shot_frame_rows(events, match_id)
        outcomes = [event["shot"]["outcome"]["name"] for event in events if event["type"]["name"] == "Shot"]
        # The three lists follow the shots in the order of the file; strict stops if their lengths differ.
        for kind, frame, outcome in zip(kinds, frames, outcomes, strict=True):
            if kind["shot_type"] == "Penalty":
                continue
            if kind["x"] is None or frame["freeze_frame"] is None:
                raise ValueError(f"Match {match_id}: a non-penalty shot has no location or no freeze frame")
            measures = own_xg.frame_measures(frame["freeze_frame"], kind["x"], kind["y"])
            rows.append({**kind, "goal": outcome == "Goal", **measures})
    shots = metrics.conceded_shots(matches, pd.DataFrame(rows), include_penalties=False)
    shots["last_pass"] = shots["key_pass"].map(how_kinds.last_pass_kind)
    return shots


def check_against_step_3(shots: pd.DataFrame) -> None:
    """Stop if the shots, goals or StatsBomb's xG that each team conceded differ from results/team_metrics.csv."""
    published = pd.read_csv(RESULTS_DIR / "team_metrics.csv", encoding="utf-8").set_index("team")
    mine = shots.groupby("conceded_by").agg(shots=("goal", "size"), goals=("goal", "sum"), xg=("xg", "sum"))
    if set(mine.index) != set(published.index):
        sys.exit("Stopped: the teams differ from results/team_metrics.csv.")
    mine = mine.reindex(published.index)
    if not (mine["shots"] == published["shots_conceded"]).all():
        sys.exit("Stopped: the non-penalty shots conceded differ from results/team_metrics.csv.")
    if not (mine["goals"] == published["goals_conceded_from_shots"]).all():
        sys.exit("Stopped: the goals conceded from non-penalty shots differ from results/team_metrics.csv.")
    # team_metrics.csv has 4 decimals, so the sums may differ by rounding only.
    if not ((mine["xg"] - published["xg_conceded"]).abs() <= 0.00006).all():
        sys.exit("Stopped: StatsBomb's xG conceded differs from results/team_metrics.csv.")


def check_kinds_against_step_3c(inputs: pd.DataFrame) -> None:
    """Stop if the model's kinds of shot differ from those of section 6c (results/how_kinds_league.csv)."""
    published = pd.read_csv(RESULTS_DIR / "how_kinds_league.csv", encoding="utf-8").set_index("kind")["shots"]
    last_pass = [column for column in own_xg.KINDS if column.startswith(how_kinds.LAST_PASS)]
    counts = {column: inputs[column].sum() for column in [how_kinds.HEADER, how_kinds.PRESSURE] + last_pass}
    # "Any other pass", the reference, has no column: it is every shot with none of the other kinds of last pass.
    counts[how_kinds.LAST_PASS + how_kinds.REFERENCE] = (inputs[last_pass].sum(axis=1) == 0).sum()
    for kind, count in counts.items():
        if count != published[kind]:
            sys.exit(f"Stopped: {int(count)} shots of the kind '{kind}', but {published[kind]} in results/how_kinds_league.csv.")


def expected_left_out(inputs: pd.DataFrame, teams: pd.Series, columns: list[str]) -> dict[str, list[str]]:
    """The inputs that the fits of one model may leave out (team -> inputs). Anything else stops the run.

    A fit leaves an input out only if every shot it is fitted on has the same value. In this season this
    can only happen to "no goalkeeper in the frame", in the check, if all such shots were conceded by one
    team: the fit without that team has none of them.
    """
    if NO_KEEPER not in columns:
        return {}
    teams_without_keeper = sorted(set(teams[inputs[NO_KEEPER] == 1]))
    return {teams_without_keeper[0]: [NO_KEEPER]} if len(teams_without_keeper) == 1 else {}


def league_table(shots: pd.DataFrame, xg: dict[str, pd.Series]) -> pd.DataFrame:
    """How well each xG predicts the league's goals."""
    goals = shots["goal"].astype(float)
    rows = []
    for name, values in xg.items():
        rows.append(
            {
                "xg": name,
                "shots": len(values),
                "goals": int(goals.sum()),
                "xg_sum": float(np.sum(values)),
                "log_loss": own_xg.log_loss(values, goals),
                "auc": own_xg.auc(values, goals),
            }
        )
    return pd.DataFrame(rows)


def coefficients_table(inputs: pd.DataFrame, goals: pd.Series) -> pd.DataFrame:
    """The coefficients of my xG and of the check, fitted on all the league's shots."""
    rows = []
    for name, columns in MODELS.items():
        model = own_xg.fit(inputs[columns], goals)
        if model.left_out:
            sys.exit(f"Stopped: the fit on all the league's shots left out {model.left_out} ({name}).")
        print(f"{name}: fitted on all {len(inputs)} shots in {model.steps} steps of Newton's method")
        rows.append({"model": name, "input": "constant", "coefficient": model.coefficients[0]})
        for column, average, spread, coefficient in zip(model.columns, model.means, model.sds, model.coefficients[1:]):
            rows.append(
                {"model": name, "input": column, "average": average, "standard_deviation": spread, "coefficient": coefficient}
            )
    return pd.DataFrame(rows, columns=["model", "input", "average", "standard_deviation", "coefficient"])


def check_team_table_against_step_3(table: pd.DataFrame) -> None:
    """Stop if own_xg.team_table, given StatsBomb's xG, does not give the numbers and ranks of results/team_metrics.csv."""
    published = pd.read_csv(RESULTS_DIR / "team_metrics.csv", encoding="utf-8").set_index("team").reindex(table.index)
    for column in ["matches", "rank_xg_per_shot_conceded", "rank_xg_conceded_per_match"]:
        if not (table[column] == published[column]).all():
            sys.exit(f"Stopped: with StatsBomb's xG, the column {column} differs from results/team_metrics.csv.")
    # team_metrics.csv has 4 decimals, so the numbers may differ by rounding only.
    for column in ["xg_per_shot_conceded", "xg_conceded_per_match", "goals_minus_xg"]:
        if not ((table[column] - published[column]).abs() <= 0.00006).all():
            sys.exit(f"Stopped: with StatsBomb's xG, the column {column} differs from results/team_metrics.csv.")


def rank_of(values: pd.Series) -> tuple[int, str]:
    """TEAM's rank (1 = lowest), and the same in words ("2nd of 20"), naming any team with the same value.

    The same as in src/03_metrics.py.
    """
    rank, shared = metrics.rank_lowest(values, TEAM)
    text = f"{ordinal(rank)} of {len(values)}"
    if shared:
        others = sorted(team for team in values.index[values == values[TEAM]] if team != TEAM)
        text += f" (shared with {', '.join(others)})"
    return rank, text


def ordinal(n: int) -> str:
    """1 -> 1st, 2 -> 2nd, 3 -> 3rd, 4 -> 4th, 11 -> 11th, 21 -> 21st."""
    suffix = "th" if 10 <= n % 100 <= 20 else {1: "st", 2: "nd", 3: "rd"}.get(n % 10, "th")
    return f"{n}{suffix}"


def judge(name: str, table: pd.DataFrame, team_xg: np.ndarray) -> list[dict]:
    """The two judgements of section 6e for TEAM with one xG: a row for each.

    team_xg is the xG of TEAM's shots conceded, in the order of the files, as in step 3.
    The replay row also shows the exact chance that the replays estimate (shown, not judged; D48).
    """
    rank, rank_text = rank_of(table["xg_per_shot_conceded"])
    goals = table.loc[TEAM, "goals_conceded_from_shots"]
    share = float((metrics.replay_goals(team_xg, N_REPLAYS, SEED) <= goals).mean())
    exact = own_xg.chance_at_or_below(team_xg, goals)
    # The share of the replays moves around the exact chance by about this much (one standard deviation).
    # Four times as much would mean that the two were not worked out from the same shots.
    if abs(share - exact) > 4 * np.sqrt(exact * (1 - exact) / N_REPLAYS):
        sys.exit(f"Stopped: with {name}, the replays ({share:.4f}) are too far from the exact chance ({exact:.4f}).")
    rows = [
        {
            "part": WEAKEST,
            "xg": name,
            "measure": "xG per shot conceded",
            "value": table.loc[TEAM, "xg_per_shot_conceded"],
            "rank_of_20": rank,
            "share_of_replays_at_or_below": None,
            "exact_chance_at_or_below": None,
            "rule": FIRST_RULE,
            "result": f"{'supported' if rank == 1 else 'not supported'}: {TEAM} is {rank_text}",
        },
        {
            "part": REPLAY,
            "xg": name,
            "measure": "goals conceded from shots minus xG conceded, no penalties",
            "value": table.loc[TEAM, "goals_minus_xg"],
            "rank_of_20": None,
            "share_of_replays_at_or_below": share,
            "exact_chance_at_or_below": exact,
            "rule": REPLAY_RULE,
            "result": FAR_FEWER if share < FAR_FEWER_SHARE else NOT_FAR_FEWER,
        },
    ]
    return rows


def says_yes(rows: list[dict], exact: bool) -> dict[str, bool]:
    """Whether each judgement says yes: "supported" for the weakest chances, "far fewer goals than xG" for the replay.

    With exact=True, the replay is judged on the exact chance instead of the share of the replays. The rules
    use the replays; the exact chance is only shown next to them (D48).
    """
    weakest, replay = rows
    share = replay["exact_chance_at_or_below" if exact else "share_of_replays_at_or_below"]
    return {WEAKEST: weakest["rank_of_20"] == 1, REPLAY: share < FAR_FEWER_SHARE}


def check_against_section_6(rows: list[dict]) -> None:
    """Stop if the judgements with StatsBomb's xG differ from those of step 3 (results/hypothesis_tests.csv).

    They can only be the same if this script has the same shots in the same order, the same replays and the same rules.
    """
    published = pd.read_csv(RESULTS_DIR / "hypothesis_tests.csv", encoding="utf-8").set_index("part")
    for row in rows:
        theirs = published.loc[row["part"]]
        same = all(row[column] == theirs[column] for column in ["measure", "rule", "result"])
        # The table has 4 decimals. A replay share is a whole number of replays out of 10,000, so it must be the same.
        same = same and abs(row["value"] - theirs["value"]) <= 0.00005
        if row["part"] == WEAKEST:
            same = same and row["rank_of_20"] == theirs["rank_of_20"]
        else:
            same = same and abs(row["share_of_replays_at_or_below"] - theirs["share_of_replays_at_or_below"]) < 0.00005
        if not same:
            sys.exit(f"Stopped: the judgement '{row['part']}' with StatsBomb's xG differs from results/hypothesis_tests.csv.")


# Each judgement is compared as the rules say (PLAN.md section 6e): my xG with StatsBomb's xG, and the check with my xG.
COMPARED_WITH = {
    STATSBOMB: (None, "the result of section 6, not replaced"),
    MAIN: (STATSBOMB, "the xG model"),
    CHECK: (MAIN, "the goalkeeper's position"),
}


def compared(name: str, part: str, yes: dict[str, dict[str, bool]]) -> str:
    other, depends_on = COMPARED_WITH[name]
    if other is None:
        return depends_on
    if yes[name][part] == yes[other][part]:
        return f"the same as with {other}"
    return f"not the same as with {other}: this answer depends on {depends_on}"


def expectation(yes: dict[str, dict[str, bool]]) -> str:
    """My expectation (D47) is met if both judgements with my xG are the same as with StatsBomb's xG."""
    differ = [part for part in [WEAKEST, REPLAY] if yes[MAIN][part] != yes[STATSBOMB][part]]
    if not differ:
        return f"met: both judgements are the same as with {STATSBOMB}"
    if len(differ) == 1:
        return f"not met: the judgement '{differ[0]}' is not the same as with {STATSBOMB}"
    return f"not met: neither judgement is the same as with {STATSBOMB}"


def tests_table(rows: dict[str, list[dict]]) -> pd.DataFrame:
    """The judgements side by side, each compared as the rules say, and the row of my expectation (D47).

    Where using the exact chance instead of the replays would change a judgement, a comparison or my expectation,
    the note says how (D48). The notes are shown, not judged: the rules use the replays.
    """
    by_rule = {name: says_yes(name_rows, exact=False) for name, name_rows in rows.items()}
    by_exact = {name: says_yes(name_rows, exact=True) for name, name_rows in rows.items()}
    table = []
    for part_index, part in enumerate([WEAKEST, REPLAY]):
        for name in COMPARED_WITH:
            row = dict(rows[name][part_index])
            row["compared"] = compared(name, part, by_rule)
            if part == REPLAY:
                verdict = (FAR_FEWER if by_exact[name][part] else NOT_FAR_FEWER).split(":")[0]
                other = compared(name, part, by_exact)
                if by_exact[name][part] != by_rule[name][part] or other != row["compared"]:
                    row["note"] = f"if the exact chance were used instead of the replays: {verdict}; {other} (shown, not judged)"
            table.append(row)
    result, with_exact = expectation(by_rule), expectation(by_exact)
    table.append(
        {
            "part": "my expectation",
            "xg": MAIN,
            "measure": f"the two judgements with {MAIN}, against those with {STATSBOMB}",
            "rule": f"met if both judgements with {MAIN} are the same as with {STATSBOMB} (D47)",
            "result": result,
            "note": None if with_exact == result else (
                f"if the exact chances were used instead of the replays: {with_exact.split(':')[0]} (shown, not judged)"
            ),
        }
    )
    frame = pd.DataFrame(table, columns=[
        "part", "xg", "measure", "value", "rank_of_20", "share_of_replays_at_or_below", "exact_chance_at_or_below",
        "rule", "result", "compared", "note",
    ])
    frame["rank_of_20"] = frame["rank_of_20"].astype("Int64")  # whole numbers, empty where there is no rank
    return frame


def write(frame: pd.DataFrame, name: str) -> None:
    out = RESULTS_DIR / name
    frame.to_csv(out, index=False, encoding="utf-8", lineterminator="\n", float_format="%.4f")
    print(f"Wrote {out.relative_to(RESULTS_DIR.parent)}")


def main() -> int:
    competitions = sbdata.read_json("competitions.json")
    competition_id, season_id = sbdata.find_season(competitions, COMPETITION_NAME, SEASON_NAME)
    matches = sbdata.matches_table(sbdata.read_json(f"matches/{competition_id}/{season_id}.json"))
    shots = load_shots(matches)
    check_against_step_3(shots)
    if not ((shots["xg"] > 0) & (shots["xg"] < 1)).all():
        sys.exit("Stopped: a StatsBomb xG is 0 or 1, so its log loss has no value.")
    print(f"{len(shots)} non-penalty shots, {int(shots['goal'].sum())} goals; the same as step 3 for every team")

    inputs = own_xg.shot_inputs(shots)
    check_kinds_against_step_3c(inputs)
    goals = shots["goal"].astype(float)
    teams = shots["conceded_by"]
    xg = {SHARE: np.full(len(shots), goals.mean()), STATSBOMB: shots["xg"]}
    for name, columns in MODELS.items():
        xg[name], left_out = own_xg.leave_one_team_out(inputs[columns], goals, teams)
        expected = expected_left_out(inputs, teams, columns)
        if left_out != expected:
            sys.exit(f"Stopped: the fits of {name} left out {left_out}, but only {expected} was expected.")
        print(f"{name}: one model per team, each fitted without the shots that team conceded; left out: {left_out}")

    matches_per_team = metrics.opponents(matches).groupby("team").size()
    is_team = (teams == TEAM).to_numpy()
    team_tables, rows = {}, {}
    for name in [STATSBOMB, MAIN, CHECK]:
        values = np.asarray(xg[name], dtype=float)
        team_tables[name] = own_xg.team_table(teams, shots["goal"].to_numpy(), values, matches_per_team)
        rows[name] = judge(name, team_tables[name], values[is_team])
    check_team_table_against_step_3(team_tables[STATSBOMB])
    check_against_section_6(rows[STATSBOMB])
    print("With StatsBomb's xG, the team numbers, the ranks and the two judgements are the same as in step 3")

    by_team = []
    for name in MODELS:
        frame = team_tables[name].reset_index()
        frame.insert(0, "xg", name)
        by_team.append(frame)
    tests = tests_table(rows)

    write(league_table(shots, xg), "own_xg_league.csv")
    write(coefficients_table(inputs, goals), "own_xg_coefficients.csv")
    write(pd.concat(by_team, ignore_index=True), "own_xg_teams.csv")
    write(tests, "own_xg_tests.csv")
    print_summary(team_tables, tests)
    return 0


def print_summary(team_tables: dict[str, pd.DataFrame], tests: pd.DataFrame) -> None:
    for name, table in team_tables.items():
        juve = table.loc[TEAM]
        print(
            f"{TEAM}, {name}: {juve['xg_per_shot_conceded']:.4f} per shot conceded "
            f"(rank {int(juve['rank_xg_per_shot_conceded'])}), {int(juve['goals_conceded_from_shots'])} goals "
            f"against {juve['xg_conceded']:.2f} xG (goals minus xG {juve['goals_minus_xg']:+.2f})"
        )
    for test in tests.itertuples():
        share = "" if pd.isna(test.share_of_replays_at_or_below) else (
            f", replays at or below: {test.share_of_replays_at_or_below:.2%} (exact chance {test.exact_chance_at_or_below:.2%})"
        )
        more = "".join(f"\n    ({text})" for text in [test.compared, test.note] if not pd.isna(text))
        print(f"- {test.part}, {test.xg}{share}\n    -> {test.result}{more}")


if __name__ == "__main__":
    sys.exit(main())
