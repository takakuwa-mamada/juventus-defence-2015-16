"""Tests for the key calculations of the fourth question (PLAN.md section 6d, D11).

Each test uses a tiny hand-built example where the right answer is known in advance.
Run from the project root:
    .venv\\Scripts\\python -m pytest
"""
import math

import pandas as pd
import pytest

import entries

NAN = float("nan")
COUNTS = ["possessions", "entries", "shots", "possessions_outside", "entries_outside", "shots_outside"]


def event(kind: str, team: str, possession: int, possession_team: str, location=None, **parts) -> dict:
    """A raw StatsBomb event with only the fields that the fourth question reads."""
    raw = {
        "type": {"name": kind},
        "team": {"name": team},
        "possession": possession,
        "possession_team": {"name": possession_team},
    }
    if location is not None:
        raw["location"] = location
    raw.update(parts)
    return raw


def test_only_the_places_where_the_team_had_the_ball_count():
    xs = entries.had_ball_xs
    # A completed pass counts at its start and its end; a pass that did not arrive only at its start.
    assert xs(event("Pass", "A", 1, "A", [50, 40], **{"pass": {"end_location": [85, 30]}})) == [50, 85]
    incomplete = {"end_location": [100, 40], "outcome": {"name": "Incomplete"}}
    assert xs(event("Pass", "A", 1, "A", [70, 40], **{"pass": incomplete})) == [70]
    # A carry counts at its start and its end.
    assert xs(event("Carry", "A", 1, "A", [75, 20], carry={"end_location": [82, 25]})) == [75, 82]
    # A ball receipt counts only if the pass arrived. StatsBomb adds "ball_receipt" only when it did not.
    assert xs(event("Ball Receipt*", "A", 1, "A", [81, 10])) == [81]
    assert xs(event("Ball Receipt*", "A", 1, "A", [90, 40], ball_receipt={"outcome": {"name": "Incomplete"}})) == []
    # A ball recovery counts only if it succeeded.
    assert xs(event("Ball Recovery", "A", 1, "A", [60, 40])) == [60]
    assert xs(event("Ball Recovery", "A", 1, "A", [61, 40], ball_recovery={"offensive": True})) == [61]
    assert xs(event("Ball Recovery", "A", 1, "A", [65, 40], ball_recovery={"recovery_failure": True})) == []
    # The other events that show that the team had the ball count at their location.
    for kind in ["Shot", "Dribble", "Foul Won", "Miscontrol", "Dispossessed", "Shield"]:
        assert xs(event(kind, "A", 1, "A", [99, 40])) == [99]
    # Defending events do not count, and neither does an event without a location.
    for kind in ["Duel", "Clearance", "Interception", "Block", "Pressure", "50/50"]:
        assert xs(event(kind, "A", 1, "A", [95, 40])) == []
    assert xs(event("Half End", "A", 1, "A")) == []


def test_each_possession_gets_its_first_and_furthest_place_and_its_shots():
    open_play = {"type": {"name": "Open Play"}}
    events = [
        # Possession 1, A: a pass and a carry up to x = 70. The pass towards x = 95 did not arrive.
        event("Pass", "A", 1, "A", [30, 40], **{"pass": {"end_location": [60, 40]}}),
        event("Pressure", "B", 1, "A", [60, 40]),
        event("Carry", "A", 1, "A", [60, 40], carry={"end_location": [70, 40]}),
        event("Pass", "A", 1, "A", [70, 40], **{"pass": {"end_location": [95, 40], "outcome": {"name": "Incomplete"}}}),
        event("Ball Receipt*", "A", 1, "A", [95, 40], ball_receipt={"outcome": {"name": "Incomplete"}}),
        # B wins the ball and shoots at once, while StatsBomb still counts the possession as A's. The shot is
        # B's place, not A's, so it does not take A into the final third.
        event("Shot", "B", 1, "A", [95, 40], shot=open_play),
        # Possession 2, B: won at x = 20, carried into the final third, and a shot. A's block is not B's place.
        event("Ball Recovery", "B", 2, "B", [20, 40]),
        event("Carry", "B", 2, "B", [20, 40], carry={"end_location": [85, 40]}),
        event("Shot", "B", 2, "B", [100, 40], shot=open_play),
        event("Block", "A", 2, "B", [20, 40]),
        # Possession 3, A: a corner and a shot, and a shot by B while A still had the ball.
        event("Pass", "A", 3, "A", [120, 0], **{"pass": {"end_location": [110, 40], "type": {"name": "Corner"}}}),
        event("Shot", "A", 3, "A", [110, 40], shot=open_play),
        event("Shot", "B", 3, "A", [90, 40], shot=open_play),
        # Possession 4, B: B never had the ball (a duel is a defending event).
        event("Pressure", "A", 4, "B", [50, 40]),
        event("Duel", "B", 4, "B", [90, 40]),
        # Possession 5, B: a penalty, which is not counted as a shot, and a failed ball recovery.
        event("Shot", "B", 5, "B", [108, 40], shot={"type": {"name": "Penalty"}}),
        event("Ball Recovery", "B", 5, "B", [90, 40], ball_recovery={"recovery_failure": True}),
    ]
    rows = pd.DataFrame(entries.possession_summaries(events, match_id=7), columns=entries.POSSESSION_COLUMNS)
    assert rows["match_id"].tolist() == [7] * 5
    assert rows["possession"].tolist() == [1, 2, 3, 4, 5]
    assert rows["team"].tolist() == ["A", "B", "A", "B", "B"]
    # -1 stands for "never had the ball" (NaN in the table), so that the lists can be compared.
    assert rows["first_x"].fillna(-1).tolist() == [30, 20, 120, -1, 108]
    assert rows["furthest_x"].fillna(-1).tolist() == [70, 100, 120, -1, 108]
    assert rows["shots"].tolist() == [0, 1, 1, 0, 0]
    assert rows["shots_by_other_team"].tolist() == [1, 0, 1, 0, 0]


def test_each_team_match_counts_what_the_opponent_did():
    matches = pd.DataFrame({"match_id": [7], "home_team": ["A"], "away_team": ["B"]})
    possessions = pd.DataFrame(
        [
            (7, 1, "A", 30.0, 70.0, 0, 0),
            (7, 2, "B", 20.0, 100.0, 2, 0),
            (7, 3, "A", 120.0, 120.0, 1, 1),  # B took 1 shot while A had the ball
            (7, 4, "B", NAN, NAN, 0, 0),  # B never had the ball: started outside, not an entry
            (7, 5, "B", 85.0, 90.0, 0, 0),  # started in the final third
            (7, 6, "B", 79.9, 80.0, 0, 0),  # started just outside, and x = 80 is in the final third
            (7, 7, "A", 80.0, 80.0, 0, 0),  # started at x = 80, so in the final third
        ],
        columns=entries.POSSESSION_COLUMNS,
    )
    table = entries.team_match_counts(possessions, matches)
    assert table[["match_id", "team"]].values.tolist() == [[7, "A"], [7, "B"]]
    # A conceded: B's 4 possessions, 3 of them entries (x = 100, 90 and 80), and 3 shots (B's 2, and the one
    # taken while A had the ball). 3 of B's possessions started outside, with 2 entries and B's 2 shots.
    assert table.loc[0, COUNTS].tolist() == [4, 3, 3, 3, 2, 2]
    # B conceded: A's 3 possessions, 2 entries (x = 120 and 80) and 1 shot. Only 1 started outside, and it did
    # not get in.
    assert table.loc[1, COUNTS].tolist() == [3, 2, 1, 1, 0, 0]
    # A possession of a team that did not play in the match stops the count, instead of being left out.
    stranger = pd.DataFrame([(7, 8, "C", 50.0, 50.0, 0, 0)], columns=entries.POSSESSION_COLUMNS)
    with pytest.raises(ValueError):
        entries.team_match_counts(pd.concat([possessions, stranger], ignore_index=True), matches)


def test_the_three_factors_multiply_back_to_the_shots_per_match():
    per_match, share, per_entry = entries.factors(possessions=30, entries=10, shots=6, team_matches=2)
    assert (per_match, share, per_entry) == pytest.approx((15, 1 / 3, 0.6))
    assert per_match * share * per_entry == pytest.approx(6 / 2)


def test_the_gap_is_split_in_the_shares_of_the_logarithms_of_the_three_ratios():
    league = (100, 0.4, 0.25)  # 100 possessions x 0.4 x 0.25 = 10 shots per match
    # Only the share of entries differs (7.5 shots), so the whole gap is the entry part.
    assert entries.split_gap((100, 0.3, 0.25), league) == pytest.approx((0, -2.5, 0))
    # All three differ. The ratios are 0.8, 1.25 and 0.8, so their logarithms are -a, +a and -a, and the ratio of
    # shots, 8 / 10 = 0.8, has the logarithm -a too. Each part is its logarithm / -a x the gap of -2 shots.
    assert entries.split_gap((80, 0.5, 0.2), league) == pytest.approx((-2, 2, -2))
    # The same shots per match as the league (100 x 0.32 x 0.3125 = 10): no gap, but two parts of the same size
    # with opposite signs. Here the rule takes its limit: the league's shots per match x the logarithm of each ratio.
    assert entries.split_gap((100, 0.32, 0.3125), league) == pytest.approx((0, 10 * math.log(0.8), 10 * math.log(1.25)))
    # A factor of zero has no logarithm, and dividing by zero counts can give "not a number" or infinity:
    # stop instead of returning a part that is not a number.
    for bad in (0.0, math.nan, math.inf):
        with pytest.raises(ValueError):
            entries.split_gap((100, bad, 0.25), league)
