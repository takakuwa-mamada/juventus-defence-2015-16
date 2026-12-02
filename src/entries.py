"""The calculations of the fourth question (PLAN.md section 6d): where did the opponents' attacks stop?

These functions only calculate. They do not read files, so the key ones can be
tested with tiny hand-built examples (tests/test_entries.py).
"""
import math

import pandas as pd

import metrics
from config import FINAL_THIRD_X

# The events that show that the team doing them had the ball at their location (PLAN.md section 6d).
# Defending events, such as duels, clearances and interceptions, are left out: they show where the ball
# was fought for, not where a team had it.
HAD_BALL_TYPES = frozenset(
    {"Pass", "Carry", "Ball Receipt*", "Shot", "Dribble", "Foul Won", "Miscontrol", "Dispossessed", "Shield",
     "Ball Recovery"}
)
# The columns of the table made from possession_summaries: one row per possession.
POSSESSION_COLUMNS = ["match_id", "possession", "team", "first_x", "furthest_x", "shots", "shots_by_other_team"]
# The columns of team_match_counts, after match_id and team. All of them count what the opponent did.
COUNT_COLUMNS = ["possessions", "entries", "shots", "possessions_outside", "entries_outside", "shots_outside"]


def had_ball_xs(event: dict) -> list[float]:
    """The x of each place where the team of this raw event had the ball, or [] if there is none (section 6d).

    StatsBomb turns every event so that the team doing it attacks towards x = 120. The event's own location
    counts, and for a carry or a completed pass, so does its end.
    """
    kind = event["type"]["name"]
    if kind not in HAD_BALL_TYPES or "location" not in event:
        return []
    # StatsBomb adds "ball_receipt" only to a receipt that failed (the pass did not arrive), and
    # "recovery_failure" only to a recovery that failed. In both cases the team did not have the ball there.
    if kind == "Ball Receipt*" and "ball_receipt" in event:
        return []
    if kind == "Ball Recovery" and event.get("ball_recovery", {}).get("recovery_failure"):
        return []
    xs = [event["location"][0]]
    if kind == "Carry":
        xs.append(event["carry"]["end_location"][0])
    # A completed pass is the one without an outcome. The end of a pass that did not arrive shows where the
    # ball was meant to go, not where the team had it.
    if kind == "Pass" and "outcome" not in event["pass"]:
        xs.append(event["pass"]["end_location"][0])
    return xs


def possession_summaries(events: list[dict], match_id: int) -> list[dict]:
    """One row per possession of one match, with the columns of POSSESSION_COLUMNS.

    first_x and furthest_x are the first and the furthest x where the team with the ball had it (NaN if it
    never had it in the sense of had_ball_xs). shots and shots_by_other_team are the non-penalty shots taken
    during the possession by that team and by the other team.
    """
    summaries = {}
    for event in events:
        team = event["possession_team"]["name"]
        summary = summaries.setdefault(
            (event["possession"], team),
            {"match_id": match_id, "possession": event["possession"], "team": team, "first_x": math.nan,
             "furthest_x": math.nan, "shots": 0, "shots_by_other_team": 0},
        )
        by_team_with_ball = event["team"]["name"] == team
        if event["type"]["name"] == "Shot" and event["shot"]["type"]["name"] != "Penalty":
            summary["shots" if by_team_with_ball else "shots_by_other_team"] += 1
        # Only the team with the ball can reach the final third in its own possession.
        xs = had_ball_xs(event) if by_team_with_ball else []
        if not xs:
            continue
        if math.isnan(summary["first_x"]):
            summary["first_x"] = xs[0]
        # max() would keep a NaN that comes first, so the first place where the team had the ball starts it.
        summary["furthest_x"] = max(xs) if math.isnan(summary["furthest_x"]) else max(summary["furthest_x"], *xs)
    return list(summaries.values())


def team_match_counts(possessions: pd.DataFrame, matches: pd.DataFrame) -> pd.DataFrame:
    """One row per team per match, in the order of metrics.opponents (760 rows): what the team conceded.

    possessions, entries and shots count the opponent's possessions, those that were entries, and all the
    opponent's non-penalty shots, also those taken while this team had the ball (as in measure 1 of section 6).
    The columns that end in "_outside" count only the opponent's possessions that started outside the final
    third, and the shots that the opponent took in them (the check of section 6d).
    """
    pairs = metrics.opponents(matches)
    played = set(zip(pairs["match_id"], pairs["team"]))
    strangers = sum(pair not in played for pair in zip(possessions["match_id"], possessions["team"]))
    if strangers:
        raise ValueError(f"{strangers} possessions belong to a team that did not play in that match")

    flags = possessions.assign(
        entry=possessions["furthest_x"] >= FINAL_THIRD_X,
        # A possession in which the team never had the ball (NaN) counts as one that started outside.
        outside=~(possessions["first_x"] >= FINAL_THIRD_X),
    )
    flags["entry_outside"] = flags["entry"] & flags["outside"]
    flags["shots_outside"] = flags["shots"].where(flags["outside"], 0)
    counts = flags.groupby(["match_id", "team"]).agg(
        possessions=("possession", "size"),
        entries=("entry", "sum"),
        shots=("shots", "sum"),
        possessions_outside=("outside", "sum"),
        entries_outside=("entry_outside", "sum"),
        shots_outside=("shots_outside", "sum"),
        shots_by_other_team=("shots_by_other_team", "sum"),
    ).reset_index()

    # What the opponent did with the ball goes on the row of the team that defended.
    by_opponent = counts.drop(columns="shots_by_other_team").rename(columns={"team": "opponent"})
    table = pairs.merge(by_opponent, on=["match_id", "opponent"], how="left", validate="one_to_one")
    # The opponent's shots while this team had the ball are shots conceded too.
    while_on_the_ball = counts[["match_id", "team", "shots_by_other_team"]]
    table = table.merge(while_on_the_ball, on=["match_id", "team"], how="left", validate="one_to_one").fillna(0)
    table["shots"] = table["shots"] + table["shots_by_other_team"]
    table = table[["match_id", "team", *COUNT_COLUMNS]].astype({column: int for column in COUNT_COLUMNS})

    if table["possessions"].sum() != len(possessions):
        raise ValueError("Some possessions were not counted in any team-match")
    if table["shots"].sum() != possessions["shots"].sum() + possessions["shots_by_other_team"].sum():
        raise ValueError("Some shots were not counted in any team-match")
    return table


def factors(possessions, entries, shots, team_matches):
    """The three steps of section 6d: possessions per team-match, the share of them that were entries, and the
    shots per entry. Their product is the shots per team-match. Works on single numbers and on numpy arrays."""
    return possessions / team_matches, entries / possessions, shots / entries


def split_gap(team: tuple, league: tuple) -> tuple[float, float, float]:
    """The possession part, the entry part and the shots-per-entry part of the gap in shots per match (section 6d).

    team and league are the three factors of factors(). Each part is the logarithm of its ratio (team / league)
    divided by the logarithm of the ratio of shots per match, times the gap. The logarithms of the three ratios
    add up to the logarithm of the ratio of shots, so the parts add up to the gap exactly, in any order.
    """
    if not all(math.isfinite(factor) and factor > 0 for factor in (*team, *league)):
        raise ValueError("Every factor must be a number above zero, or it has no logarithm")
    shots_team, shots_league = math.prod(team), math.prod(league)
    gap = shots_team - shots_league
    # The gap divided by the logarithm of the ratio of shots. log1p(gap / league) is that logarithm, and it stays
    # exact when the two are almost the same. With no gap at all, the rule's limit is the league's shots per match.
    weight = gap / math.log1p(gap / shots_league) if gap != 0 else shots_league
    return tuple(weight * math.log(t / l) for t, l in zip(team, league))
