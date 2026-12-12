"""Step 3f: the goalkeeper question (PLAN.md section 6f). Was it the goalkeeper?

Run from the project root:
    .venv\\Scripts\\python src\\03f_post_shot.py

The rules were fixed and published before this script was first run (PLAN.md section 6f,
DECISIONS.md D54-D55). This script only applies them. For each team, the gap between the goals it
conceded and my xG (section 6e) is split into the shots part, from the shot to the goal line, and the
goalkeeper part: the goals minus a post-shot xG, which is the chance of each shot on target given my
xG of the shot and where it was going. It writes five tables in results/:
- post_shot_league.csv: how well each model predicts which of the league's shots on target became
  goals (the log loss, lower is better, and the AUC): the share of goals given to every shot on target,
  my xG as it is, my xG alone fitted on the shots on target, the post-shot xG, and the post-shot xG
  with the goalkeeper's position (the check). Each team's shots get their values from models fitted
  without that team.
- post_shot_coefficients.csv: the coefficients of the post-shot xG and of the check, fitted on all the
  league's shots on target, with each input scaled as in own_xg_coefficients.csv.
- post_shot_teams.csv: for every team, with the post-shot xG and with the check, the shots and shots on
  target conceded, the goals, my xG, the post-shot xG, the two parts and their ranks (1 = lowest).
- post_shot_goalkeepers.csv: for Juventus, the shots on target, goals and post-shot xG faced by each
  goalkeeper (the one shown in each shot's freeze frame). Shown, not judged.
- post_shot_tests.csv: the judgement of the goalkeeper part for Juventus, with the post-shot xG and with
  the check, side by side, and whether my expectation was met. Next to the share of the replays, it
  shows the exact chance that the replays estimate, and a note where using it instead would change a
  result (shown, not judged; D48).
"""
import math
import sys

import numpy as np
import pandas as pd

import how_kinds
import metrics
import own_xg
import post_shot
import sbdata
from config import COMPETITION_NAME, FAR_FEWER_SHARE, N_REPLAYS, RESULTS_DIR, SEASON_NAME, SEED, TEAM

SHARE = "the share of goals among the shots on target, for every shot on target"
AS_IT_IS = "my xG, as it is"
MY_XG_ALONE = "my xG alone, fitted on the shots on target"
MAIN = "post-shot xG"
CHECK = "post-shot xG with the goalkeeper's position (check)"
MODELS = {
    MY_XG_ALONE: [post_shot.LOG_ODDS],
    MAIN: post_shot.POST_INPUTS,
    CHECK: post_shot.POST_INPUTS + own_xg.GK_INPUTS,
}
NO_KEEPER = "no goalkeeper in the frame"

# The judgement of PLAN.md section 6f.
PART = "goalkeeper part"
MEASURE = "goals conceded from shots on target minus post-shot xG"
RULE = (
    f"replay {TEAM}'s shots on target {N_REPLAYS:,} times (seed {SEED}), each a goal with a chance equal to its "
    f"post-shot xG; supported if fewer than {FAR_FEWER_SHARE:.0%} of the replays end with as few goals as "
    f"{TEAM} conceded from them, or fewer"
)
SUPPORTED = "supported: far fewer goals than an average goalkeeper would have let in from the same shots on target"
NOT_SUPPORTED = "not supported: within what chance can explain (not proof that the goalkeepers were only average)"


def load_shots(matches: pd.DataFrame) -> pd.DataFrame:
    """Every non-penalty shot of the season, read as in step 3e, with its outcome, its end and its goalkeeper.

    The inputs of my xG are made from the same columns as in step 3e (own_xg.shot_inputs), and the run
    stops below if my xG of each team differs from results/own_xg_teams.csv.
    """
    rows = []
    for match_id in matches["match_id"]:
        events = sbdata.read_json(f"events/{match_id}.json")
        kinds = sbdata.shot_kind_rows(events, match_id)
        frames = sbdata.shot_frame_rows(events, match_id)
        details = [event["shot"] for event in events if event["type"]["name"] == "Shot"]
        # The three lists follow the shots in the order of the file; strict stops if their lengths differ.
        for kind, frame, detail in zip(kinds, frames, details, strict=True):
            if kind["shot_type"] == "Penalty":
                continue
            if kind["x"] is None or frame["freeze_frame"] is None:
                raise ValueError(f"Match {match_id}: a non-penalty shot has no location or no freeze frame")
            # The end has two numbers (x, y) or three (with the height); a missing one is NaN, and a shot on
            # target without all three stops the run below (post_shot.where_going).
            end = list(detail.get("end_location") or []) + [math.nan] * 3
            rows.append(
                {
                    **kind,
                    "outcome": detail["outcome"]["name"],
                    "goal": detail["outcome"]["name"] == "Goal",
                    "end_x": end[0],
                    "end_y": end[1],
                    "end_z": end[2],
                    "goalkeeper": post_shot.goalkeeper_name(frame["freeze_frame"]),
                    **own_xg.frame_measures(frame["freeze_frame"], kind["x"], kind["y"]),
                }
            )
    shots = metrics.conceded_shots(matches, pd.DataFrame(rows), include_penalties=False)
    shots["last_pass"] = shots["key_pass"].map(how_kinds.last_pass_kind)
    return shots


def check_against_step_3(shots: pd.DataFrame) -> None:
    """Stop if the shots or goals that each team conceded differ from results/team_metrics.csv."""
    published = pd.read_csv(RESULTS_DIR / "team_metrics.csv", encoding="utf-8").set_index("team")
    mine = shots.groupby("conceded_by").agg(shots=("goal", "size"), goals=("goal", "sum"))
    if set(mine.index) != set(published.index):
        sys.exit("Stopped: the teams differ from results/team_metrics.csv.")
    mine = mine.reindex(published.index)
    if not (mine["shots"] == published["shots_conceded"]).all():
        sys.exit("Stopped: the non-penalty shots conceded differ from results/team_metrics.csv.")
    if not (mine["goals"] == published["goals_conceded_from_shots"]).all():
        sys.exit("Stopped: the goals conceded from non-penalty shots differ from results/team_metrics.csv.")


def check_my_xg_against_step_3e(shots: pd.DataFrame, my_xg: pd.Series) -> None:
    """Stop if my xG differs from that of step 3e: results/own_xg_teams.csv and own_xg_league.csv.

    There, each shot's my xG comes from the model fitted without the team that conceded it (section 6e).
    """
    mine = my_xg.groupby(shots["conceded_by"]).sum()
    teams = pd.read_csv(RESULTS_DIR / "own_xg_teams.csv", encoding="utf-8")
    theirs = teams[teams["xg"] == "my xG"].set_index("team")["xg_conceded"]
    if set(mine.index) != set(theirs.index):
        sys.exit("Stopped: the teams differ from results/own_xg_teams.csv.")
    mine = mine.reindex(theirs.index)
    # The tables have 4 decimals, so the numbers may differ by rounding only.
    if not ((mine - theirs).abs() <= 0.00006).all():
        sys.exit("Stopped: my xG conceded differs from results/own_xg_teams.csv.")
    league = pd.read_csv(RESULTS_DIR / "own_xg_league.csv", encoding="utf-8").set_index("xg").loc["my xG"]
    goals = shots["goal"].astype(float)
    if abs(own_xg.log_loss(my_xg, goals) - league["log_loss"]) > 0.00005 or abs(own_xg.auc(my_xg, goals) - league["auc"]) > 0.00005:
        sys.exit("Stopped: the log loss or the AUC of my xG differs from results/own_xg_league.csv.")


def check_order_against_step_3(shots: pd.DataFrame) -> None:
    """Stop if TEAM's shots are not in the order of step 3.

    The replays give each shot its random numbers in order, so the order of the shots is part of the result.
    Replaying TEAM's non-penalty shots with StatsBomb's xG, as step 3 does, must give the share of the
    replays in results/hypothesis_tests.csv.
    """
    published = pd.read_csv(RESULTS_DIR / "hypothesis_tests.csv", encoding="utf-8").set_index("part")
    theirs = shots[shots["conceded_by"] == TEAM]
    share = float((metrics.replay_goals(theirs["xg"].to_numpy(float), N_REPLAYS, SEED) <= theirs["goal"].sum()).mean())
    if abs(share - published.loc["goals about what xG predicted", "share_of_replays_at_or_below"]) >= 0.00005:
        sys.exit(f"Stopped: {TEAM}'s shots are not in the order of step 3 (its replays with StatsBomb's xG differ from results/hypothesis_tests.csv).")


def where_each_shot_was_going(shots: pd.DataFrame, on: pd.Series, inputs: pd.DataFrame) -> pd.DataFrame:
    """The side and the height of each shot on target (empty for the others), then the goalkeeper's position of the check."""
    where = pd.DataFrame(np.nan, index=shots.index, columns=["side", "height"])
    side, height = post_shot.where_going(*(shots.loc[on, column] for column in ["x", "y", "end_x", "end_y", "end_z"]))
    where.loc[on, "side"] = side
    where.loc[on, "height"] = height
    return where.join(inputs[own_xg.GK_INPUTS])


def expected_left_out(where: pd.DataFrame, teams: pd.Series, on: pd.Series, columns: list[str]) -> dict[str, list[str]]:
    """The inputs that the fits of one post-shot model may leave out (team -> inputs). Anything else stops the run.

    A fit leaves an input out only if every shot on target that it is fitted on has the same value. In this
    season this can only happen to "no goalkeeper in the frame", in the check: for the fit without the team
    that conceded all the shots on target whose frame shows no goalkeeper, or for every fit if there are none.
    """
    if NO_KEEPER not in columns:
        return {}
    without_keeper = sorted(set(teams[on & (where[NO_KEEPER] == 1)]))
    if not without_keeper:
        return {team: [NO_KEEPER] for team in sorted(teams.unique())}
    return {without_keeper[0]: [NO_KEEPER]} if len(without_keeper) == 1 else {}


def league_table(goals: pd.Series, values: dict[str, np.ndarray]) -> pd.DataFrame:
    """How well each model predicts which of the league's shots on target became goals."""
    rows = []
    for name, chance in values.items():
        rows.append(
            {
                "model": name,
                "shots_on_target": len(chance),
                "goals": int(goals.sum()),
                "xg_sum": float(np.sum(chance)),
                "log_loss": own_xg.log_loss(chance, goals),
                "auc": own_xg.auc(chance, goals),
            }
        )
    return pd.DataFrame(rows)


def coefficients_table(inputs: pd.DataFrame, where: pd.DataFrame, goals: pd.Series, on: pd.Series) -> pd.DataFrame:
    """The coefficients of the post-shot xG and of the check, fitted on all the league's shots on target.

    Their my xG comes from my xG fitted on all the league's shots, as in own_xg_coefficients.csv.
    """
    my_model = own_xg.fit(inputs[own_xg.INPUTS], goals)
    post_inputs = post_shot.post_inputs(own_xg.predict(my_model, inputs[own_xg.INPUTS])[on.to_numpy()], where[on])
    rows = []
    for name in [MAIN, CHECK]:
        model = own_xg.fit(post_inputs[MODELS[name]], goals[on])
        if my_model.left_out or model.left_out:
            sys.exit(f"Stopped: the fit on all the league's shots on target left out {my_model.left_out + model.left_out} ({name}).")
        print(f"{name}: fitted on all {int(on.sum())} shots on target in {model.steps} steps of Newton's method")
        rows.append({"model": name, "input": "constant", "coefficient": model.coefficients[0]})
        for column, average, spread, coefficient in zip(model.columns, model.means, model.sds, model.coefficients[1:]):
            rows.append(
                {"model": name, "input": column, "average": average, "standard_deviation": spread, "coefficient": coefficient}
            )
    return pd.DataFrame(rows, columns=["model", "input", "average", "standard_deviation", "coefficient"])


def judge(name: str, table: pd.DataFrame, team_post: np.ndarray) -> dict:
    """The judgement of PLAN.md section 6f for TEAM with one post-shot xG.

    team_post is the post-shot xG of TEAM's shots on target, in the order of the files. The row also shows
    the exact chance that the replays estimate (shown, not judged; D48), TEAM's rank (shown, not judged), and the
    most goals that would still have counted as far fewer, by the replays and by the exact chance (shown, not
    judged; like the limit of section 6, D57).
    """
    goals = int(table.loc[TEAM, "goals_conceded_from_shots"])
    replays = metrics.replay_goals(team_post, N_REPLAYS, SEED)
    share = float((replays <= goals).mean())
    exact = own_xg.chance_at_or_below(team_post, goals)
    # The share of the replays moves around the exact chance by about this much (one standard deviation).
    # Four times as much would mean that the two were not worked out from the same shots.
    if abs(share - exact) > 4 * np.sqrt(exact * (1 - exact) / N_REPLAYS):
        sys.exit(f"Stopped: with {name}, the replays ({share:.4f}) are too far from the exact chance ({exact:.4f}).")
    every_goals = range(len(team_post) + 1)
    limit = post_shot.most_goals_far_fewer([(replays <= g).mean() for g in every_goals], FAR_FEWER_SHARE)
    exact_limit = post_shot.most_goals_far_fewer(
        [own_xg.chance_at_or_below(team_post, g) for g in every_goals], FAR_FEWER_SHARE
    )
    return {
        "part": PART,
        "model": name,
        "measure": MEASURE,
        "value": table.loc[TEAM, "goalkeeper_part"],
        "rank_of_20": table.loc[TEAM, "rank_goalkeeper_part"],
        "share_of_replays_at_or_below": share,
        "exact_chance_at_or_below": exact,
        "most_goals_far_fewer": limit,
        "most_goals_far_fewer_exact": exact_limit,
        "rule": RULE,
        "result": SUPPORTED if share < FAR_FEWER_SHARE else NOT_SUPPORTED,
    }


def compared(name: str, yes: dict[str, bool]) -> str:
    """The check is compared with the post-shot xG, as the rules say (PLAN.md section 6f)."""
    if name == MAIN:
        return "the main result (PLAN.md section 6f)"
    if yes[name] == yes[MAIN]:
        return f"the same as with the {MAIN}"
    return f"not the same as with the {MAIN}: this answer depends on whether the goalkeepers' positioning is counted as theirs"


def expectation(yes: dict[str, bool]) -> str:
    """My expectation (D55) is met if the goalkeeper part is supported with the post-shot xG."""
    return f"met: the {PART} is supported" if yes[MAIN] else f"not met: the {PART} is not supported"


def tests_table(rows: dict[str, dict]) -> pd.DataFrame:
    """The judgements side by side, the check compared with the post-shot xG, and the row of my expectation (D55).

    Where using the exact chance instead of the replays would change a judgement, the comparison or my
    expectation, the note says how (D48). The notes are shown, not judged: the rules use the replays.
    """
    by_rule = {name: row["share_of_replays_at_or_below"] < FAR_FEWER_SHARE for name, row in rows.items()}
    by_exact = {name: row["exact_chance_at_or_below"] < FAR_FEWER_SHARE for name, row in rows.items()}
    table = []
    for name, row in rows.items():
        row = dict(row, compared=compared(name, by_rule))
        other = compared(name, by_exact)
        if by_exact[name] != by_rule[name] or other != row["compared"]:
            verdict = (SUPPORTED if by_exact[name] else NOT_SUPPORTED).split(":")[0]
            row["note"] = f"if the exact chance were used instead of the replays: {verdict}; {other} (shown, not judged)"
        table.append(row)
    result, with_exact = expectation(by_rule), expectation(by_exact)
    table.append(
        {
            "part": "my expectation",
            "model": MAIN,
            "measure": f"the judgement of the {PART} with the {MAIN}",
            "rule": f"met if the {PART} is supported with the {MAIN} (D55)",
            "result": result,
            "note": None if with_exact == result else (
                f"if the exact chance were used instead of the replays: {with_exact.split(':')[0]} (shown, not judged)"
            ),
        }
    )
    frame = pd.DataFrame(table, columns=[
        "part", "model", "measure", "value", "rank_of_20", "share_of_replays_at_or_below", "exact_chance_at_or_below",
        "most_goals_far_fewer", "most_goals_far_fewer_exact", "rule", "result", "compared", "note",
    ])
    for column in ("rank_of_20", "most_goals_far_fewer", "most_goals_far_fewer_exact"):
        frame[column] = frame[column].astype("Int64")  # whole numbers, empty on the row of my expectation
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
    check_order_against_step_3(shots)
    on = post_shot.on_target(shots["outcome"])
    if (shots["goalkeeper"].isna() != shots["gk_x"].isna()).any():
        sys.exit("Stopped: the goalkeeper named in a frame is not the goalkeeper whose position the check reads.")

    inputs = own_xg.shot_inputs(shots)
    goals = shots["goal"].astype(float)
    teams = shots["conceded_by"]
    by_team, my_xg, left_out = post_shot.my_xg_without_each_team(inputs[own_xg.INPUTS], goals, teams)
    if left_out:
        sys.exit(f"Stopped: the fits of my xG left out {left_out}.")
    check_my_xg_against_step_3e(shots, my_xg)
    print(
        f"{len(shots)} non-penalty shots, {int(on.sum())} on target, {int(goals.sum())} goals; "
        f"the shots in the order of step 3, and my xG the same as in step 3e"
    )

    where = where_each_shot_was_going(shots, on, inputs)
    in_front = shots["end_x"] > shots["x"]
    print(
        f"Where the shots on target were going: {int((on & ~shots['goal'] & in_front).sum())} saves carried on to the "
        f"goal line, {int((shots['goal'] & (shots['end_x'] != 120)).sum())} goals that did not end on it; "
        f"{int((on & ~in_front).sum())} kept the recorded side (the end is not in front of where it was taken); "
        f"counted as at a post: {int((where.loc[on, 'side'] == post_shot.POST_SIDE).sum())}, "
        f"as at the bar: {int((where.loc[on, 'height'] == post_shot.BAR_HEIGHT).sum())}"
    )
    post = {}
    for name, columns in MODELS.items():
        post[name], left_out = post_shot.post_shot_without_each_team(by_team, where, goals, teams, on, columns)
        expected = expected_left_out(where, teams, on, columns)
        if left_out != expected:
            sys.exit(f"Stopped: the fits of {name} left out {left_out}, but only {expected} was expected.")
        print(f"{name}: one model per team, each fitted without the shots that team conceded; left out: {left_out}")

    on_array = on.to_numpy()
    goals_on = goals[on]
    league = league_table(goals_on, {
        SHARE: np.full(int(on.sum()), goals_on.mean()),
        AS_IT_IS: my_xg[on].to_numpy(),
        **{name: post[name][on].to_numpy() for name in MODELS},
    })

    is_team = (teams == TEAM).to_numpy()
    team_tables, rows, keepers = {}, {}, []
    for name in [MAIN, CHECK]:
        team_tables[name] = post_shot.team_table(teams, shots["goal"].astype(int), on_array, my_xg, post[name])
        rows[name] = judge(name, team_tables[name], post[name][on_array & is_team].to_numpy())
        table = post_shot.goalkeeper_table(
            shots.loc[on_array & is_team, "goalkeeper"], shots.loc[on_array & is_team, "goal"], post[name][on_array & is_team]
        ).reset_index()
        table.insert(0, "model", name)
        keepers.append(table)
    by_team_table = []
    for name in [MAIN, CHECK]:
        frame = team_tables[name].reset_index()
        frame.insert(0, "model", name)
        by_team_table.append(frame)
    tests = tests_table(rows)

    write(league, "post_shot_league.csv")
    write(coefficients_table(inputs, where, goals, on), "post_shot_coefficients.csv")
    write(pd.concat(by_team_table, ignore_index=True), "post_shot_teams.csv")
    write(pd.concat(keepers, ignore_index=True), "post_shot_goalkeepers.csv")
    write(tests, "post_shot_tests.csv")
    print_summary(league, team_tables, pd.concat(keepers, ignore_index=True), tests)
    return 0


def print_summary(league: pd.DataFrame, team_tables: dict[str, pd.DataFrame], keepers: pd.DataFrame, tests: pd.DataFrame) -> None:
    for row in league.itertuples():
        print(f"- {row.model}: log loss {row.log_loss:.4f}, AUC {row.auc:.3f}, sum {row.xg_sum:.1f} ({row.goals} goals)")
    for name, table in team_tables.items():
        juve = table.loc[TEAM]
        print(
            f"{TEAM}, {name}: {int(juve['shots_on_target_conceded'])} shots on target of {int(juve['shots_conceded'])}, "
            f"{int(juve['goals_conceded_from_shots'])} goals, my xG {juve['my_xg_conceded']:.2f}, post-shot xG "
            f"{juve['post_shot_xg_conceded']:.2f}; shots part {juve['shots_part']:+.2f} (rank {int(juve['rank_shots_part'])}), "
            f"goalkeeper part {juve['goalkeeper_part']:+.2f} (rank {int(juve['rank_goalkeeper_part'])})"
        )
    for row in keepers.itertuples():
        # The names are printed in ASCII, so that a console without UTF-8 can show them.
        print(
            f"  {row.model} | {ascii(row.goalkeeper)[1:-1]}: {row.shots_on_target_faced} shots on target, "
            f"{row.goals_conceded} goals, post-shot xG {row.post_shot_xg_faced:.2f}"
        )
    for test in tests.itertuples():
        share = "" if pd.isna(test.share_of_replays_at_or_below) else (
            f", replays at or below: {test.share_of_replays_at_or_below:.2%} (exact chance {test.exact_chance_at_or_below:.2%})"
        )
        more = "".join(f"\n    ({text})" for text in [test.compared, test.note] if not pd.isna(text))
        print(f"- {test.part}, {test.model}{share}\n    -> {test.result}{more}")


if __name__ == "__main__":
    sys.exit(main())
