"""The calculations of the goalkeeper question (PLAN.md section 6f): a post-shot xG.

These functions only calculate. They do not read files, so the key ones can be
tested with tiny hand-built examples (tests/test_post_shot.py).

For each shot on target, the post-shot xG is the chance that it becomes a goal, given my xG of the
shot (section 6e) and where it was going. It is a logistic regression, fitted with the code of
section 6e (own_xg.fit). A team's goals minus my xG then splits into two parts:
- the shots part: the post-shot xG of its shots on target, minus my xG of all its shots;
- the goalkeeper part: its goals, minus the post-shot xG of its shots on target.
"""
import numpy as np
import pandas as pd

import metrics
import own_xg
import where_how

# The outcomes on target (PLAN.md section 6f), and those that are not (D55): "Saved Off Target" is a save
# of a shot that was going wide, and "Post" a shot that hit the post or the bar and stayed out.
ON_TARGET = ("Goal", "Saved", "Saved to Post")
NOT_ON_TARGET = ("Off T", "Blocked", "Wayward", "Post", "Saved Off Target")

# The goal: its middle is halfway between the posts, each post is 4 yards from the middle, and the bar is 8 feet high.
MIDDLE_Y = (where_how.POST_YS[0] + where_how.POST_YS[1]) / 2
POST_SIDE = (where_how.POST_YS[1] - where_how.POST_YS[0]) / 2
BAR_HEIGHT = 8 / 3  # yards

# The inputs of the post-shot xG, in the order of PLAN.md section 6f.
LOG_ODDS = "log-odds of my xG"
POST_INPUTS = [LOG_ODDS, "side", "height", "side squared", "height squared", "side times height"]

# The name given to a shot whose freeze frame shows no goalkeeper.
NOT_SHOWN = "no goalkeeper in the frame"
ROUNDING = 1e-12  # a fall in a share of goals 'or fewer' this small is rounding, not a mistake


def on_target(outcomes: pd.Series) -> pd.Series:
    """True for a shot on target: a goal, a save, or a save onto the post or the bar."""
    unknown = sorted(set(outcomes) - set(ON_TARGET) - set(NOT_ON_TARGET))
    if unknown:
        raise ValueError(f"Outcomes that the rules do not name: {unknown}")
    return outcomes.isin(ON_TARGET)


def where_going(x, y, end_x, end_y, end_z) -> tuple[np.ndarray, np.ndarray]:
    """Where each shot on target was going at the goal line: its side and its height, in yards.

    x and y are where the shot was taken, and end_x, end_y and end_z where StatsBomb says it ended: for a
    goal, where it crossed the goal line; for a save, where the goalkeeper stopped it. The straight line
    from where the shot was taken through its end is carried on to the goal line, and the height is kept
    as recorded. If the end is not in front of where the shot was taken, the line cannot be carried, so
    the recorded side is kept (D55). The side is how far from the middle of the goal. A point outside the
    goal counts as on its edge: the side is kept between 0 and 4 (a post), the height between 0 and the bar.
    """
    x, y, end_x, end_y, end_z = (np.asarray(values, dtype=float) for values in (x, y, end_x, end_y, end_z))
    if not np.isfinite(np.stack([x, y, end_x, end_y, end_z])).all():
        raise ValueError("A shot on target has no location, no end, or no height")
    in_front = end_x > x
    # How many times the way from the shot to its end fits into the way to the goal line (only used in front).
    times = np.where(in_front, (where_how.GOAL_X - x) / np.where(in_front, end_x - x, 1.0), 0.0)
    at_goal_line = np.where(in_front, y + (end_y - y) * times, end_y)
    side = np.minimum(np.abs(at_goal_line - MIDDLE_Y), POST_SIDE)
    height = np.clip(end_z, 0.0, BAR_HEIGHT)
    return side, height


def post_inputs(my_xg, where: pd.DataFrame) -> pd.DataFrame:
    """The inputs of the post-shot xG for some shots on target.

    First POST_INPUTS: the log-odds of my xG, log(p / (1 - p)); the side and the height; the square of each;
    and side times height (the squares and the product let the chance change in a curve, for example to be
    highest in the corners). Then the other columns of where, as they are (for the check, the goalkeeper's
    position). where has the side and the height of the same shots, in the same order as my_xg.
    """
    p = np.asarray(my_xg, dtype=float)
    if not ((p > 0) & (p < 1)).all():
        raise ValueError("Every my xG must be above 0 and below 1, or it has no log-odds")
    side, height = where["side"].to_numpy(float), where["height"].to_numpy(float)
    inputs = pd.DataFrame(
        {
            LOG_ODDS: np.log(p) - np.log1p(-p),
            "side": side,
            "height": height,
            "side squared": side**2,
            "height squared": height**2,
            "side times height": side * height,
        },
        index=where.index,
    )
    for column in where.columns.drop(["side", "height"]):
        inputs[column] = where[column]
    if not np.isfinite(inputs.to_numpy(float)).all():
        raise ValueError("Some inputs of the post-shot xG are not finite numbers (a shot on target with no side or height?)")
    return inputs


def my_xg_without_each_team(
    inputs: pd.DataFrame, goals: pd.Series, teams: pd.Series
) -> tuple[dict[str, np.ndarray], pd.Series, dict[str, list[str]]]:
    """For each team, my xG of every shot of the league from the model fitted without the shots that team conceded.

    The post-shot model of a team learns from the other teams' shots, so their my xG must come from the same
    fit without the team (D55). Returns these values (team -> one per shot, in the order of inputs); my xG of
    each shot from the fit without its own team, as in own_xg.leave_one_team_out (section 6e); and the inputs
    that a fit left out (team -> inputs), for the fits that left any out.
    """
    if not (teams.index.equals(inputs.index) and goals.index.equals(inputs.index)):
        raise ValueError("inputs, goals and teams must have the same rows")
    by_team, left_out = {}, {}
    own = pd.Series(np.nan, index=inputs.index)
    for team in sorted(teams.unique()):
        theirs = (teams == team).to_numpy()
        model = own_xg.fit(inputs[~theirs], goals[~theirs])
        by_team[team] = own_xg.predict(model, inputs)
        own[theirs] = by_team[team][theirs]
        if model.left_out:
            left_out[team] = model.left_out
    return by_team, own, left_out


def post_shot_without_each_team(
    by_team: dict[str, np.ndarray],
    where: pd.DataFrame,
    goals: pd.Series,
    teams: pd.Series,
    on_target: pd.Series,
    columns: list[str],
) -> tuple[pd.Series, dict[str, list[str]]]:
    """Each team's shots on target get their post-shot xG from a model fitted on the other teams' shots on target.

    by_team is the first result of my_xg_without_each_team. where has the side and the height of every shot
    on target (the other shots are not read) and any more inputs (the goalkeeper's position, for the check).
    columns are the inputs of the post-shot model: some of POST_INPUTS and of the other columns of where.
    Returns the post-shot xG of every shot (0 for a shot that is not on target), and the inputs that a fit
    left out (team -> inputs), for the fits that left any out.
    """
    if not all(values.index.equals(where.index) for values in (goals, teams, on_target)):
        raise ValueError("where, goals, teams and on_target must have the same rows")
    on = on_target.to_numpy(bool)
    post = pd.Series(0.0, index=where.index)
    left_out = {}
    for team in sorted(teams.unique()):
        theirs_all = (teams == team).to_numpy()
        inputs = post_inputs(by_team[team][on], where[on])[columns]
        theirs = theirs_all[on]
        model = own_xg.fit(inputs[~theirs], goals[on][~theirs])
        post[on & theirs_all] = own_xg.predict(model, inputs[theirs])
        if model.left_out:
            left_out[team] = model.left_out
    return post, left_out


def team_table(teams: pd.Series, goals, on_target, my_xg, post_xg) -> pd.DataFrame:
    """For each team: shots and shots on target conceded, goals, my xG, post-shot xG, and the two parts.

    goals minus my xG = the shots part (post-shot xG minus my xG) + the goalkeeper part (goals minus
    post-shot xG). The ranks are those of section 6: 1 = lowest (the most chances lost between the shot
    and the goal line, and the goalkeepers furthest below the post-shot xG), and teams with the same value
    share the best of their ranks.
    """
    goal, on, post = np.asarray(goals), np.asarray(on_target, dtype=bool), np.asarray(post_xg, dtype=float)
    if not np.isin(goal, (0, 1)).all():
        raise ValueError("goals must be 1 (a goal) or 0 (no goal)")
    if (goal[~on] != 0).any():
        raise ValueError("A goal is always on target")
    if (post[~on] != 0).any():
        raise ValueError("A shot that is not on target has a post-shot xG of 0")
    shots = pd.DataFrame(
        {"team": teams.to_numpy(), "on": on, "goal": goal.astype(int), "my": np.asarray(my_xg, dtype=float), "post": post}
    )
    grouped = shots.groupby("team")
    table = pd.DataFrame(
        {
            "shots_conceded": grouped.size(),
            "shots_on_target_conceded": grouped["on"].sum(),
            "goals_conceded_from_shots": grouped["goal"].sum(),
            "my_xg_conceded": grouped["my"].sum(),
            "post_shot_xg_conceded": grouped["post"].sum(),
        }
    ).sort_index()
    table.index.name = "team"
    table["goals_minus_my_xg"] = table["goals_conceded_from_shots"] - table["my_xg_conceded"]
    table["shots_part"] = table["post_shot_xg_conceded"] - table["my_xg_conceded"]
    table["goalkeeper_part"] = table["goals_conceded_from_shots"] - table["post_shot_xg_conceded"]
    for column in ["shots_part", "goalkeeper_part"]:
        table[f"rank_{column}"] = metrics.ranks_lowest_first(table[column])
    return table


def goalkeeper_name(frame: list[dict]) -> str | None:
    """The goalkeeper of the team that conceded the shot, as named in its freeze frame, or None if it shows none.

    The same goalkeeper as own_xg.goalkeeper: the one in the frame who is not a teammate of the shooter.
    """
    keepers = [p for p in frame if not p["teammate"] and p["position"]["name"] == "Goalkeeper"]
    if len(keepers) > 1:
        raise ValueError("A freeze frame shows more than one goalkeeper of the team that conceded the shot")
    return keepers[0]["player"]["name"] if keepers else None


def goalkeeper_table(keepers: pd.Series, goals, post_xg) -> pd.DataFrame:
    """For each goalkeeper: the shots on target faced, the goals and the post-shot xG. The most shots first.

    keepers names the goalkeeper of each shot on target (None where the frame shows none: NOT_SHOWN).
    """
    shots = pd.DataFrame(
        {
            "goalkeeper": keepers.fillna(NOT_SHOWN).to_numpy(),
            "goal": np.asarray(goals).astype(int),
            "post": np.asarray(post_xg, dtype=float),
        }
    )
    grouped = shots.groupby("goalkeeper")
    table = pd.DataFrame(
        {
            "shots_on_target_faced": grouped.size(),
            "goals_conceded": grouped["goal"].sum(),
            "post_shot_xg_faced": grouped["post"].sum(),
        }
    )
    table["goals_minus_post_shot_xg"] = table["goals_conceded"] - table["post_shot_xg_faced"]
    table = table.reset_index().sort_values(["shots_on_target_faced", "goalkeeper"], ascending=[False, True])
    return table.set_index("goalkeeper")


def most_goals_far_fewer(shares_at_or_below, share: float) -> int:
    """The most goals that would still have counted as far fewer (shown, not judged; like D17's limit).

    shares_at_or_below[g] is the share of the replays, or the exact chance, that ends with g goals or fewer, for
    g = 0, 1, 2, ... The answer is the largest g whose share is under `share`. "Under" is strict, as in the rule.
    """
    shares = np.asarray(shares_at_or_below, dtype=float)
    # Each exact chance is added up on its own, so near 1 the last digit can fall by rounding alone.
    if (np.diff(shares) < -ROUNDING).any():
        raise ValueError("A share of goals 'or fewer' cannot fall as the goals rise.")
    under = np.flatnonzero(shares < share)
    if len(under) == 0:
        raise ValueError("Even no goal at all would not have counted as far fewer.")
    return int(under[-1])  # the shares only rise, so the goals that count are 0 to this one
