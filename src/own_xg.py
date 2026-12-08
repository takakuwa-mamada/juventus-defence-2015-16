"""The calculations of the xG check (PLAN.md section 6e): an xG model of my own.

These functions only calculate. They do not read files, so the key ones can be
tested with tiny hand-built examples (tests/test_own_xg.py).

The model is a logistic regression: for each shot, log(p / (1 - p)) is a constant plus
each input times its coefficient, where p is the chance that the shot becomes a goal.
The coefficients are found with Newton's method, using numpy only (D47).
"""
import math
from dataclasses import dataclass

import numpy as np
import pandas as pd

import how_kinds
import metrics
import where_how

# 3 or more defenders in the way count as 3 (D47): few shots have more, so each of them would pull the fit.
IN_THE_WAY_MAX = 3
# How far in front of the goal line the goalkeeper stood is kept between 0 and 40 yards (D47).
GK_OFF_LINE_MAX = 40.0

# The inputs of my xG, in the order of PLAN.md section 6e. The last-pass columns are those of section 6c:
# one for each kind except "any other pass", the reference.
PLACE = ["distance", "log distance", "angle"]
KINDS = [how_kinds.HEADER, "other body part", "direct free kick", how_kinds.PRESSURE] + [
    how_kinds.LAST_PASS + kind for kind in how_kinds.LAST_PASS_KINDS if kind != how_kinds.REFERENCE
]
DEFENDERS = ["defenders in the way", "log(1 + nearest defender)"]
INPUTS = PLACE + KINDS + DEFENDERS
# The three more inputs of the check: the goalkeeper's position (PLAN.md section 6e).
GK_INPUTS = ["goalkeeper off the line", "goalkeeper in the way", "no goalkeeper in the frame"]

# Newton's method takes at most this many steps. It has settled when no coefficient moves by more than SETTLED.
MAX_STEPS = 50
SETTLED = 1e-10


def goalkeeper(frame: list[dict]) -> tuple[float, float] | None:
    """Where the goalkeeper of the team that conceded the shot stood, or None if the frame does not show one."""
    keepers = [p for p in frame if not p["teammate"] and p["position"]["name"] == "Goalkeeper"]
    if len(keepers) > 1:
        raise ValueError("A freeze frame shows more than one goalkeeper of the team that conceded the shot")
    return (keepers[0]["location"][0], keepers[0]["location"][1]) if keepers else None


def frame_measures(frame: list[dict], x: float, y: float) -> dict:
    """What the model reads from a shot's freeze frame: the defenders (as in section 6b) and the goalkeeper."""
    keeper = goalkeeper(frame)
    corners = ((x, y), (where_how.GOAL_X, where_how.POST_YS[0]), (where_how.GOAL_X, where_how.POST_YS[1]))
    return {
        "in_the_way": where_how.defenders_in_the_way(frame, x, y),
        "nearest_defender": where_how.nearest_defender(frame, x, y),
        "gk_x": keeper[0] if keeper else math.nan,
        "gk_in_the_way": keeper is not None and where_how.in_triangle(keeper[0], keeper[1], corners),
    }


def shot_inputs(shots: pd.DataFrame) -> pd.DataFrame:
    """The inputs of my xG for each shot (INPUTS), then the goalkeeper's inputs of the check (GK_INPUTS).

    shots needs x, y, body_part, shot_type, under_pressure, last_pass (one of how_kinds.LAST_PASS_KINDS),
    and the frame measures: in_the_way, nearest_defender, gk_x (NaN if the frame shows no goalkeeper)
    and gk_in_the_way.
    """
    x, y = shots["x"].to_numpy(float), shots["y"].to_numpy(float)
    kinds = how_kinds.kind_columns(shots)  # header, under pressure and the last-pass columns, as in section 6c
    inputs = pd.DataFrame(index=shots.index)
    inputs["distance"] = where_how.goal_distance(x, y)
    inputs["log distance"] = np.log(inputs["distance"])
    inputs["angle"] = where_how.goal_angle(x, y)
    inputs[how_kinds.HEADER] = kinds[how_kinds.HEADER]
    inputs["other body part"] = (shots["body_part"] == "Other").astype(float)
    # Only a free kick is a direct free kick. The very few shots taken straight from a corner have no column.
    inputs["direct free kick"] = (shots["shot_type"] == "Free Kick").astype(float)
    inputs[how_kinds.PRESSURE] = kinds[how_kinds.PRESSURE]
    for column in KINDS:
        if column.startswith(how_kinds.LAST_PASS):
            inputs[column] = kinds[column]
    inputs["defenders in the way"] = np.minimum(shots["in_the_way"].astype(float), IN_THE_WAY_MAX)
    inputs["log(1 + nearest defender)"] = np.log1p(shots["nearest_defender"].astype(float))
    off_line = (where_how.GOAL_X - shots["gk_x"].astype(float)).clip(0.0, GK_OFF_LINE_MAX)
    no_keeper = off_line.isna()
    # A frame without the goalkeeper gets the median of the others, and its own yes-or-no column says so.
    inputs["goalkeeper off the line"] = off_line.fillna(off_line.median())
    inputs["goalkeeper in the way"] = shots["gk_in_the_way"].astype(bool).astype(float)
    inputs["no goalkeeper in the frame"] = no_keeper.astype(float)
    inputs = inputs[INPUTS + GK_INPUTS]
    # A distance of 0 (no logarithm) or a frame without any defender would give no number: stop, do not guess.
    if not np.isfinite(inputs.to_numpy(float)).all():
        raise ValueError("Some inputs are not finite numbers (a distance of 0, or a frame without a defender?)")
    return inputs


@dataclass
class Model:
    """A fitted model: the inputs it uses, how each was scaled, and the coefficients (the constant first)."""

    columns: list[str]
    means: np.ndarray
    sds: np.ndarray
    coefficients: np.ndarray
    left_out: list[str]
    steps: int


def chances(log_odds: np.ndarray) -> tuple[np.ndarray, np.ndarray]:
    """The chance of a goal, 1 / (1 + e^-log_odds), and of a miss, written so that neither is ever rounded to 0."""
    return np.exp(-np.logaddexp(0.0, -log_odds)), np.exp(-np.logaddexp(0.0, log_odds))


def newton_logistic(design: np.ndarray, goals: np.ndarray) -> tuple[np.ndarray, int]:
    """The coefficients of a logistic regression by Newton's method, and the number of steps it took.

    The first column of design is all 1 (the constant). Each step solves (X'WX) move = X'(goals - p),
    where W is p (1 - p) for each shot. The step stops when no coefficient moves by more than SETTLED.
    """
    coefficients = np.zeros(design.shape[1])
    for step in range(1, MAX_STEPS + 1):
        goal, miss = chances(design @ coefficients)
        weight = goal * miss
        try:
            move = np.linalg.solve((design * weight[:, None]).T @ design, design.T @ (goals - goal))
        except np.linalg.LinAlgError as error:
            raise RuntimeError("The fit did not settle: the inputs cannot be told apart") from error
        coefficients = coefficients + move
        if np.max(np.abs(move)) < SETTLED:
            return coefficients, step
    raise RuntimeError(
        f"The fit did not settle in {MAX_STEPS} steps: an input may split goals from misses, so no best coefficient exists"
    )


def fit(inputs: pd.DataFrame, goals: pd.Series) -> Model:
    """Fit my xG on these shots. goals is 1 for a goal and 0 for a miss.

    Each input is scaled to an average of 0 and a spread of 1 on these shots: this keeps Newton's method
    steady and does not change the predictions. An input with one value for every shot cannot be fitted,
    so it is left out of this fit and reported in Model.left_out.
    """
    values = inputs.to_numpy(float)
    y = np.asarray(goals, dtype=float)
    if not np.isin(y, (0.0, 1.0)).all():
        raise ValueError("goals must be 1 (a goal) or 0 (a miss)")
    kept = np.ptp(values, axis=0) > 0  # max - min: exactly 0 when every shot has the same value
    means, sds = values[:, kept].mean(axis=0), values[:, kept].std(axis=0)
    design = np.column_stack([np.ones(len(values)), (values[:, kept] - means) / sds])
    coefficients, steps = newton_logistic(design, y)
    return Model(
        columns=[c for c, k in zip(inputs.columns, kept) if k],
        means=means,
        sds=sds,
        coefficients=coefficients,
        left_out=[c for c, k in zip(inputs.columns, kept) if not k],
        steps=steps,
    )


def predict(model: Model, inputs: pd.DataFrame) -> np.ndarray:
    """The xG of each shot under a fitted model."""
    scaled = (inputs[model.columns].to_numpy(float) - model.means) / model.sds
    return chances(model.coefficients[0] + scaled @ model.coefficients[1:])[0]


def leave_one_team_out(inputs: pd.DataFrame, goals: pd.Series, teams: pd.Series) -> tuple[pd.Series, dict[str, list[str]]]:
    """Each team's shots get their xG from a model fitted on the other teams' shots (PLAN.md section 6e).

    teams is the team that conceded each shot. Returns the xG of every shot, and the inputs that a fit left
    out (team -> inputs), for the fits that left any out.
    """
    if not (teams.index.equals(inputs.index) and goals.index.equals(inputs.index)):
        raise ValueError("inputs, goals and teams must have the same rows")
    xg = pd.Series(np.nan, index=inputs.index)
    left_out = {}
    for team in sorted(teams.unique()):
        theirs = (teams == team).to_numpy()
        model = fit(inputs[~theirs], goals[~theirs])
        xg[theirs] = predict(model, inputs[theirs])
        if model.left_out:
            left_out[team] = model.left_out
    return xg, left_out


def team_table(teams: pd.Series, goals, xg, matches: pd.Series) -> pd.DataFrame:
    """Each team's shots, goals and xG conceded, the xG per shot and per match, goals minus xG, and the ranks.

    teams is the team that conceded each shot, and matches the number of matches of each team. The ranks are
    those of section 6: 1 = lowest, and teams with the same value share the best of their ranks.
    """
    shots = pd.DataFrame({"team": teams.to_numpy(), "goal": goals, "xg": xg})
    grouped = shots.groupby("team")
    # A team with no shots or no matches would get empty numbers, and no rank, without a word.
    if set(grouped.groups) != set(matches.index):
        raise ValueError("every team needs both shots conceded and matches")
    table = pd.DataFrame(
        {
            "matches": matches,
            "shots_conceded": grouped.size(),
            "goals_conceded_from_shots": grouped["goal"].sum(),
            "xg_conceded": grouped["xg"].sum(),
        }
    ).sort_index()
    table.index.name = "team"
    table["xg_per_shot_conceded"] = table["xg_conceded"] / table["shots_conceded"]
    table["xg_conceded_per_match"] = table["xg_conceded"] / table["matches"]
    table["goals_minus_xg"] = table["goals_conceded_from_shots"] - table["xg_conceded"]
    for column in ["xg_per_shot_conceded", "xg_conceded_per_match", "goals_minus_xg"]:
        table[f"rank_{column}"] = metrics.ranks_lowest_first(table[column])
    return table


def chance_at_or_below(xg, goals: int) -> float:
    """The exact chance that a set of shots ends with this many goals or fewer.

    Each shot becomes a goal with a chance equal to its xG, apart from the other shots, as in the
    replays of section 6, which estimate this chance with random draws (D17). Here no random draw is
    needed: the shots are added one at a time to the chances of 0, 1, 2, ... goals so far.
    """
    chances_of_goals = np.array([1.0])  # before the first shot: 0 goals for sure
    for p in np.asarray(xg, dtype=float):
        # After this shot, k goals = k goals before and a miss, or k - 1 goals before and a goal.
        chances_of_goals = np.convolve(chances_of_goals, [1.0 - p, p])
    return float(chances_of_goals[: goals + 1].sum())


def log_loss(xg, goals) -> float:
    """The average of -log(the chance given to what really happened): lower is better."""
    p, y = np.asarray(xg, dtype=float), np.asarray(goals, dtype=float)
    if not ((p > 0) & (p < 1)).all():
        raise ValueError("Every xG must be above 0 and below 1, or the log loss has no value")
    return float(-np.mean(y * np.log(p) + (1 - y) * np.log1p(-p)))


def auc(xg, goals) -> float:
    """Of all the pairs of a goal and a miss, the share where the goal has the higher xG (a tie counts half)."""
    is_goal = np.asarray(goals, dtype=bool)
    ranks = pd.Series(np.asarray(xg, dtype=float)).rank(method="average").to_numpy()
    n_goals, n_misses = is_goal.sum(), (~is_goal).sum()
    # The goals' ranks add up to n_goals (n_goals + 1) / 2 plus one for each pair in which the goal is higher.
    return float((ranks[is_goal].sum() - n_goals * (n_goals + 1) / 2) / (n_goals * n_misses))
