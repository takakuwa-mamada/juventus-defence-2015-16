"""Tests for the key calculations of the xG check (PLAN.md section 6e, D11).

Each test uses a tiny hand-built example where the right answer is known in advance.
Run from the project root:
    .venv\\Scripts\\python -m pytest
"""
import math

import numpy as np
import pandas as pd
import pytest

import how_kinds
import own_xg

NAN = float("nan")


def player(x: float, y: float, teammate: bool, position: str = "Center Back") -> dict:
    """One player of a freeze frame, with only the fields that the check reads."""
    return {"location": [x, y], "teammate": teammate, "position": {"name": position}}


def test_with_one_yes_or_no_input_each_group_gets_its_share_of_goals():
    # A known property of logistic regression with a constant: with one yes-or-no input, the fitted chance
    # of each group is the share of goals in that group. Scaling the input must not change this.
    inputs = pd.DataFrame({"header": [0, 0, 0, 0, 1, 1, 1, 1, 1]})
    goals = pd.Series([1, 0, 0, 0, 1, 1, 1, 0, 0])
    p = own_xg.predict(own_xg.fit(inputs, goals), inputs)
    assert p[:4] == pytest.approx([0.25] * 4, abs=1e-9)
    assert p[4:] == pytest.approx([0.6] * 5, abs=1e-9)


def test_the_coefficients_are_per_standard_deviation_of_each_input():
    # The table of coefficients gives each input's average and standard deviation (the spread of all the
    # shots, not of a sample), and each coefficient is the change in log(p / (1 - p)) for one standard deviation.
    inputs = pd.DataFrame({"header": [0, 0, 0, 0, 1, 1, 1, 1, 1]})
    goals = pd.Series([1, 0, 0, 0, 1, 1, 1, 0, 0])
    model = own_xg.fit(inputs, goals)
    sd = math.sqrt(5 / 9 * 4 / 9)  # 5 of the 9 shots are headers
    assert model.columns == ["header"] and model.left_out == []
    assert list(model.means) == pytest.approx([5 / 9])
    assert list(model.sds) == pytest.approx([sd])
    # From 1 goal in 4 (log odds log(1/3)) to 3 goals in 5 (log(3/2)), per standard deviation of the input.
    per_sd = (math.log(3 / 2) - math.log(1 / 3)) * sd
    assert model.coefficients[1] == pytest.approx(per_sd)
    # The constant is log(p / (1 - p)) for a shot with every input at its average.
    assert model.coefficients[0] == pytest.approx(math.log(1 / 3) + per_sd * (5 / 9) / sd)


def test_the_fit_matches_the_goals_in_total_and_along_each_input():
    # At the best coefficients, the xG adds up to the goals, and so does each input times the xG
    # (the equations that the fit solves). This fails if a step of Newton's method or the scaling is wrong.
    rng = np.random.default_rng(0)
    inputs = pd.DataFrame({"distance": rng.uniform(5, 35, 400), "header": rng.integers(0, 2, 400).astype(float)})
    chance = 1 / (1 + np.exp(-(1.0 - 0.15 * inputs["distance"] - 0.8 * inputs["header"])))
    goals = pd.Series((rng.random(400) < chance).astype(float))
    p = own_xg.predict(own_xg.fit(inputs, goals), inputs)
    assert p.sum() == pytest.approx(goals.sum(), abs=1e-8)
    for column in inputs:
        assert (inputs[column] * (goals - p)).sum() == pytest.approx(0.0, abs=1e-7)


def test_the_fit_stops_when_an_input_splits_goals_from_misses_perfectly():
    # Then no best coefficient exists (it grows without end), so the fit must not settle on one.
    inputs = pd.DataFrame({"open goal": [0, 0, 0, 1, 1]})
    goals = pd.Series([0, 0, 0, 1, 1])
    with pytest.raises(RuntimeError):
        own_xg.fit(inputs, goals)


def test_each_team_is_measured_by_a_model_fitted_without_its_own_shots():
    # One yes-or-no input, so each prediction is a group's share of goals among the OTHER two teams' shots.
    teams = pd.Series(list("AAAABBBBCCCC"))
    inputs = pd.DataFrame({"header": [1, 1, 0, 0] * 3})
    goals = pd.Series([1, 1, 1, 1, 1, 0, 1, 0, 0, 0, 1, 0])
    p, left_out = own_xg.leave_one_team_out(inputs, goals, teams)
    # A: headers of B and C 1 of 4, others 2 of 4. B: headers of A and C 2 of 4, others 3 of 4. C: 3 of 4 and 3 of 4.
    expected = [0.25, 0.25, 0.5, 0.5, 0.5, 0.5, 0.75, 0.75, 0.75, 0.75, 0.75, 0.75]
    assert list(p) == pytest.approx(expected, abs=1e-9)
    assert list(p.index) == list(inputs.index)
    assert left_out == {}


def test_an_input_with_one_value_in_a_fit_is_left_out_of_that_fit_and_reported():
    # Only team A's shots have "no keeper" = 1, so the fit without A cannot use this input.
    teams = pd.Series(list("AAAABBBBCCCC"))
    inputs = pd.DataFrame({"header": [1, 1, 0, 0] * 3, "no keeper": [1, 1, 0, 0] + [0] * 8})
    goals = pd.Series([1, 0, 1, 0, 1, 0, 1, 0, 1, 0, 0, 0])
    p, left_out = own_xg.leave_one_team_out(inputs, goals, teams)
    assert left_out == {"A": ["no keeper"]}
    # Each fit has one group per distinct row of inputs, so each prediction is that group's share of goals.
    # Without A: headers of B and C 2 of 4, others 1 of 4. Without B: A's two "no keeper" headers 1 of 2,
    # C's headers 1 of 2, others (A and C) 1 of 4. Without C: every group 1 of 2.
    expected = [0.5, 0.5, 0.25, 0.25, 0.5, 0.5, 0.25, 0.25, 0.5, 0.5, 0.5, 0.5]
    assert list(p) == pytest.approx(expected, abs=1e-9)


def test_the_inputs_of_each_shot():
    shots = pd.DataFrame(
        {
            "x": [108.0, 100.0, 110.0, 104.0, 112.0],
            "y": [40.0, 30.0, 40.0, 40.0, 40.0],
            "body_part": ["Head", "Other", "Right Foot", "Left Foot", "Right Foot"],
            "shot_type": ["Open Play", "Free Kick", "Open Play", "Corner", "Open Play"],
            "under_pressure": [True, False, False, False, True],
            "last_pass": [how_kinds.CROSS, how_kinds.NO_PASS, how_kinds.OTHER_PASS, how_kinds.CORNER, how_kinds.THROUGH_BALL],
            "in_the_way": [5, 1, 3, 0, 2],
            "nearest_defender": [1.0, 3.0, 0.0, 9.0, 2.5],
            # The goalkeeper 2 yards off the line, 45 (counts as 40), not in the frame, 5, and behind the line (counts as 0).
            "gk_x": [118.0, 75.0, NAN, 115.0, 120.4],
            "gk_in_the_way": [True, False, False, True, False],
        }
    )
    inputs = own_xg.shot_inputs(shots)
    assert list(inputs.columns) == own_xg.INPUTS + own_xg.GK_INPUTS
    first = inputs.iloc[0]
    assert first["distance"] == pytest.approx(12.0)
    assert first["log distance"] == pytest.approx(math.log(12.0))
    assert first["angle"] == pytest.approx(math.degrees(2 * math.atan(4 / 12)))
    assert list(inputs["header"]) == [1, 0, 0, 0, 0]
    assert list(inputs["other body part"]) == [0, 1, 0, 0, 0]
    # Only a free kick is a direct free kick; a shot straight from a corner has no column of its own.
    assert list(inputs["direct free kick"]) == [0, 1, 0, 0, 0]
    assert list(inputs["under pressure"]) == [1, 0, 0, 0, 1]
    assert list(inputs["last pass: cross"]) == [1, 0, 0, 0, 0]
    assert list(inputs["last pass: no pass"]) == [0, 1, 0, 0, 0]
    assert list(inputs["last pass: corner"]) == [0, 0, 0, 1, 0]
    assert list(inputs["last pass: through ball"]) == [0, 0, 0, 0, 1]
    assert "last pass: any other pass" not in inputs  # the reference has no column
    # 3 or more defenders in the way count as 3.
    assert list(inputs["defenders in the way"]) == [3, 1, 3, 0, 2]
    assert list(inputs["log(1 + nearest defender)"]) == pytest.approx([math.log(2.0), math.log(4.0), 0.0, math.log(10.0), math.log(3.5)])
    # Off the line: 2, 40 (at most), the median of the others for the frame without a keeper, 5, 0 (at least).
    # The median of 2, 40, 5 and 0 is 3.5.
    assert list(inputs["goalkeeper off the line"]) == pytest.approx([2.0, 40.0, 3.5, 5.0, 0.0])
    assert list(inputs["no goalkeeper in the frame"]) == [0, 0, 1, 0, 0]
    assert list(inputs["goalkeeper in the way"]) == [1, 0, 0, 1, 0]


def test_the_goalkeeper_and_the_defenders_in_a_freeze_frame():
    frame = [
        player(119.0, 40.0, teammate=False, position="Goalkeeper"),  # in the triangle, but a keeper
        player(115.0, 40.0, teammate=False),  # in the way, 5 yards from the ball
        player(110.0, 43.0, teammate=False),  # not in the way, 3 yards from the ball: the nearest
        player(112.0, 40.0, teammate=True),  # in the triangle, but the shooter's teammate
        player(10.0, 40.0, teammate=True, position="Goalkeeper"),  # the shooter's own goalkeeper: not counted
    ]
    measures = own_xg.frame_measures(frame, 110.0, 40.0)
    assert measures["in_the_way"] == 1
    assert measures["nearest_defender"] == pytest.approx(3.0)
    assert measures["gk_x"] == pytest.approx(119.0)
    assert measures["gk_in_the_way"] is True
    # The goalkeeper off to one side of the goal is not in the triangle between the ball and the posts.
    aside = [player(118.0, 30.0, teammate=False, position="Goalkeeper")] + frame[1:]
    assert own_xg.frame_measures(aside, 110.0, 40.0)["gk_in_the_way"] is False
    # Without the goalkeeper of the team that conceded the shot, the frame shows no goalkeeper.
    no_keeper = own_xg.frame_measures(frame[1:], 110.0, 40.0)
    assert math.isnan(no_keeper["gk_x"])
    assert no_keeper["gk_in_the_way"] is False


def test_impossible_inputs_stop_the_calculation():
    # Each of these would otherwise give a number that means nothing, without a word.
    two_keepers = [
        player(119.0, 40.0, teammate=False, position="Goalkeeper"),
        player(117.0, 38.0, teammate=False, position="Goalkeeper"),
        player(115.0, 40.0, teammate=False),
    ]
    with pytest.raises(ValueError):
        own_xg.frame_measures(two_keepers, 110.0, 40.0)
    # A shot from the centre of the goal: a distance of 0 has no logarithm.
    on_the_line = pd.DataFrame(
        {
            "x": [120.0], "y": [40.0], "body_part": ["Right Foot"], "shot_type": ["Open Play"],
            "under_pressure": [False], "last_pass": [how_kinds.NO_PASS], "in_the_way": [0],
            "nearest_defender": [2.0], "gk_x": [119.0], "gk_in_the_way": [False],
        }
    )
    with np.errstate(divide="ignore"), pytest.raises(ValueError):
        own_xg.shot_inputs(on_the_line)
    header = pd.DataFrame({"header": [0, 1, 0, 1]})
    with pytest.raises(ValueError):
        own_xg.fit(header, pd.Series([0, 1, 2, 0]))
    # Teams whose rows are not the rows of the inputs.
    with pytest.raises(ValueError):
        own_xg.leave_one_team_out(header, pd.Series([0, 1, 1, 0]), pd.Series(list("AABB"), index=[1, 2, 3, 4]))
    # A team with shots but no matches, or with matches but no shots: its numbers would be empty.
    # (The message is checked too: pandas would also stop later, when it ranks an empty number.)
    with pytest.raises(ValueError, match="both shots conceded and matches"):
        own_xg.team_table(pd.Series(list("AB")), np.array([0, 1]), np.array([0.5, 0.5]), pd.Series({"A": 2}))
    with pytest.raises(ValueError, match="both shots conceded and matches"):
        own_xg.team_table(pd.Series(list("AA")), np.array([0, 1]), np.array([0.5, 0.5]), pd.Series({"A": 2, "B": 2}))


def test_log_loss_and_auc_by_hand():
    p = np.array([0.2, 0.8, 0.5, 0.5])
    goals = np.array([0, 1, 0, 1])
    # Log loss: the average of -log(chance given to what really happened).
    assert own_xg.log_loss(p, goals) == pytest.approx(-(2 * math.log(0.8) + 2 * math.log(0.5)) / 4)
    # AUC: of the 4 pairs (a goal, a miss), the goal has the higher xG in 3, and 1 is a tie, which counts half.
    assert own_xg.auc(p, goals) == pytest.approx(3.5 / 4)
    with pytest.raises(ValueError):
        own_xg.log_loss(np.array([0.0, 0.5]), np.array([0, 1]))


def test_the_exact_chance_of_as_few_goals_or_fewer():
    # Two shots of 0.5: no goal 1/4, one goal 1/2, two goals 1/4.
    assert own_xg.chance_at_or_below(np.array([0.5, 0.5]), 0) == pytest.approx(0.25)
    assert own_xg.chance_at_or_below(np.array([0.5, 0.5]), 1) == pytest.approx(0.75)
    assert own_xg.chance_at_or_below(np.array([0.5, 0.5]), 2) == pytest.approx(1.0)
    # A sure goal: never 0 goals. 1 goal or fewer: the other two both miss. 2 or fewer: not all three.
    sure = np.array([0.2, 0.5, 1.0])
    assert own_xg.chance_at_or_below(sure, 0) == pytest.approx(0.0)
    assert own_xg.chance_at_or_below(sure, 1) == pytest.approx(0.8 * 0.5)
    assert own_xg.chance_at_or_below(sure, 2) == pytest.approx(1 - 0.2 * 0.5)
    # Shots with the same xG: the binomial distribution, worked out term by term.
    by_hand = sum(math.comb(30, k) * 0.1**k * 0.9 ** (30 - k) for k in range(3))
    assert own_xg.chance_at_or_below(np.full(30, 0.1), 2) == pytest.approx(by_hand)


def test_each_team_gets_its_xg_and_goals_conceded_and_the_ranks():
    # Six shots conceded by three teams, not in team order. The xG values are exact in binary,
    # so the ties below are real ties.
    teams = pd.Series(["A", "B", "A", "C", "B", "B"])
    goals = np.array([1, 0, 0, 1, 0, 1])
    xg = np.array([0.5, 0.25, 0.25, 0.375, 0.25, 0.25])
    table = own_xg.team_table(teams, goals, xg, pd.Series({"C": 2, "A": 2, "B": 2}))
    expected = pd.DataFrame(
        {
            "matches": [2, 2, 2],
            "shots_conceded": [2, 3, 1],
            "goals_conceded_from_shots": [1, 1, 1],
            "xg_conceded": [0.75, 0.75, 0.375],
            "xg_per_shot_conceded": [0.375, 0.25, 0.375],
            "xg_conceded_per_match": [0.375, 0.375, 0.1875],
            "goals_minus_xg": [0.25, 0.25, 0.625],
            # 1 = lowest. Teams with the same value share the best of their ranks, so a shared
            # first place is followed by 3rd, as in section 6.
            "rank_xg_per_shot_conceded": [2, 1, 2],
            "rank_xg_conceded_per_match": [2, 2, 1],
            "rank_goals_minus_xg": [1, 1, 3],
        },
        index=pd.Index(["A", "B", "C"], name="team"),
    )
    pd.testing.assert_frame_equal(table, expected, check_dtype=False)
