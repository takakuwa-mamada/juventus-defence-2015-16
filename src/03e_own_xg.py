"""Step 3e: the xG check (PLAN.md section 6e). Do the answers that use xG hold with an xG model of my own?

Run from the project root:
    .venv\\Scripts\\python src\\03e_own_xg.py

The rules were fixed and published before this script was first run (PLAN.md section 6e,
DECISIONS.md D46-D47). This script only applies them. It writes two tables in results/:
- own_xg_league.csv: how well each xG predicts the league's goals (the log loss, lower is better,
  and the AUC), for the league's share of goals given to every shot, StatsBomb's xG, my xG, and my
  xG with the goalkeeper's position (the check). Each shot of my xG comes from the model fitted
  without the team that conceded it.
- own_xg_coefficients.csv: the coefficients of my xG and of the check, fitted on all the league's
  shots. Each input was scaled to an average of 0 and a standard deviation of 1 before the fit, so a
  coefficient is the change in log(p / (1 - p)) for one standard deviation of its input; the table
  also gives each input's average and standard deviation.
"""
import sys

import numpy as np
import pandas as pd

import how_kinds
import metrics
import own_xg
import sbdata
from config import COMPETITION_NAME, RESULTS_DIR, SEASON_NAME

SHARE = "the league's share of goals, for every shot"
STATSBOMB = "StatsBomb's xG"
MAIN = "my xG"
CHECK = "my xG with the goalkeeper's position (check)"
MODELS = {MAIN: own_xg.INPUTS, CHECK: own_xg.INPUTS + own_xg.GK_INPUTS}
NO_KEEPER = "no goalkeeper in the frame"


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

    write(league_table(shots, xg), "own_xg_league.csv")
    write(coefficients_table(inputs, goals), "own_xg_coefficients.csv")
    return 0


if __name__ == "__main__":
    sys.exit(main())
