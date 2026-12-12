"""Tests for the key calculations of the goalkeeper question (PLAN.md section 6f, D11).

Each test uses a tiny hand-built example where the right answer is known in advance.
Run from the project root:
    .venv\\Scripts\\python -m pytest
"""
import math

import numpy as np
import pandas as pd
import pytest

import own_xg
import post_shot

NAN = float("nan")

# Eighteen shots conceded by three teams, six each: (a header?, on target?, a goal?). Used by the two tests of the fits.
TEAMS = pd.Series(list("AAAAAABBBBBBCCCCCC"))
HEADER = [1, 1, 1, 0, 0, 0] * 3
ON_TARGET = [1, 1, 0, 1, 1, 0] + [1, 1, 1, 1, 1, 0] + [1, 0, 0, 1, 1, 1]
GOAL = [1, 0, 0, 1, 0, 0] + [1, 1, 0, 0, 1, 0] + [0, 0, 0, 1, 1, 0]


def test_which_shots_are_on_target():
    outcomes = pd.Series(["Goal", "Saved", "Saved to Post", "Post", "Saved Off Target", "Off T", "Blocked", "Wayward"])
    assert list(post_shot.on_target(outcomes)) == [True, True, True, False, False, False, False, False]
    # An outcome that the rules do not name stops the calculation, rather than counting as either.
    with pytest.raises(ValueError):
        post_shot.on_target(pd.Series(["Goal", "Saved Off T"]))


def test_where_each_shot_on_target_was_going():
    # The goal line is at x = 120 and the middle of the goal at y = 40; the posts are 4 yards from the
    # middle and the bar is 8 feet (8/3 yards) high.
    x = np.array([100.0, 100.0, 100.0, 100.0, 110.0, 110.0, 100.0])
    y = np.array([30.0, 30.0, 40.0, 30.0, 30.0, 30.0, 30.0])
    end_x = np.array([120.0, 110.0, 110.0, 110.0, 110.0, 105.0, 120.0])
    end_y = np.array([38.0, 35.0, 43.0, 33.0, 37.0, 39.0, 41.0])
    end_z = np.array([1.0, 0.5, 2.0, 3.0, 1.0, 0.4, -0.1])
    side, height = post_shot.where_going(x, y, end_x, end_y, end_z)
    # 1: a goal ends on the goal line, 2 yards from the middle.
    # 2: saved halfway: the line from (100, 30) through (110, 35) reaches the goal line at y = 40, the middle.
    # 3: the line reaches y = 46, outside the post, so it counts as on the post.
    # 4: the line reaches y = 36, the post; a height above the bar counts as the bar.
    # 5 and 6: the end is not in front of where the shot was taken, so its recorded side is kept.
    # 7: a height below 0 counts as 0.
    assert list(side) == pytest.approx([2.0, 0.0, 4.0, 4.0, 3.0, 1.0, 1.0])
    assert list(height) == pytest.approx([1.0, 0.5, 2.0, 8 / 3, 1.0, 0.4, 0.0])


def test_a_shot_on_target_without_its_end_or_its_height_stops_the_calculation():
    one = np.array([100.0]), np.array([30.0])
    with pytest.raises(ValueError):
        post_shot.where_going(*one, np.array([120.0]), np.array([38.0]), np.array([NAN]))
    with pytest.raises(ValueError):
        post_shot.where_going(*one, np.array([NAN]), np.array([NAN]), np.array([1.0]))


def test_the_inputs_of_the_post_shot_xg():
    where = pd.DataFrame({"side": [1.0, 2.0], "height": [0.5, 2.0], "goalkeeper in the way": [1.0, 0.0]}, index=[7, 3])
    inputs = post_shot.post_inputs(np.array([0.5, 0.2]), where)
    assert list(inputs.columns) == post_shot.POST_INPUTS + ["goalkeeper in the way"]
    assert list(inputs.index) == [7, 3]
    assert list(inputs[post_shot.LOG_ODDS]) == pytest.approx([0.0, math.log(0.25)])
    assert list(inputs["side"]) == [1.0, 2.0]
    assert list(inputs["height"]) == [0.5, 2.0]
    assert list(inputs["side squared"]) == pytest.approx([1.0, 4.0])
    assert list(inputs["height squared"]) == pytest.approx([0.25, 4.0])
    assert list(inputs["side times height"]) == pytest.approx([0.5, 4.0])
    assert list(inputs["goalkeeper in the way"]) == [1.0, 0.0]
    # An xG of 0 or 1 has no log-odds, and a missing side has no square: stop, do not guess.
    with pytest.raises(ValueError):
        post_shot.post_inputs(np.array([1.0, 0.2]), where)
    with pytest.raises(ValueError):
        post_shot.post_inputs(np.array([0.5, 0.2]), where.assign(side=[NAN, 2.0]))


def test_both_models_of_each_team_are_fitted_without_its_shots():
    # With one yes-or-no input, my xG of a shot is the share of goals among the other two teams' shots of
    # its group (headers or not). With the log-odds of my xG as the only input of the post-shot model,
    # each fit has two groups again, so the post-shot xG of a shot on target is the share of goals among
    # the other two teams' shots on target of its group.
    inputs = pd.DataFrame({"header": HEADER})
    goals = pd.Series(GOAL)
    on_target = pd.Series(ON_TARGET).astype(bool)
    by_team, my_xg, left_out = post_shot.my_xg_without_each_team(inputs, goals, TEAMS)
    # Goals: A headers 1 of 3, others 1 of 3; B 2 of 3 and 1 of 3; C 0 of 3 and 2 of 3.
    # Without A: headers 2 of 6, others 3 of 6. Without B: 1 of 6 and 3 of 6. Without C: 3 of 6 and 2 of 6.
    third, half, sixth = 1 / 3, 1 / 2, 1 / 6
    assert list(my_xg) == pytest.approx([third] * 3 + [half] * 3 + [sixth] * 3 + [half] * 3 + [half] * 3 + [third] * 3)
    # The same as in the xG check (section 6e), which fits one model per team in the same way.
    assert list(my_xg) == pytest.approx(list(own_xg.leave_one_team_out(inputs, goals, TEAMS)[0]))
    assert list(my_xg.index) == list(inputs.index)
    # The fit without A gives every shot of the league its xG, B's and C's too.
    assert list(by_team["A"]) == pytest.approx(([third] * 3 + [half] * 3) * 3)
    assert left_out == {}
    # A second input that is 1 only for two of A's shots (a goal and a miss): the fit without A cannot use it.
    with_keeper = inputs.assign(**{"no keeper": [0, 0, 0, 1, 1, 0] + [0] * 12})
    assert post_shot.my_xg_without_each_team(with_keeper, goals, TEAMS)[2] == {"A": ["no keeper"]}
    where = pd.DataFrame({"side": 0.0, "height": 1.0}, index=inputs.index).where(on_target)  # nothing off target
    post, post_left_out = post_shot.post_shot_without_each_team(by_team, where, goals, TEAMS, on_target, [post_shot.LOG_ODDS])
    # Shots on target, goals: A headers 1 of 2, others 1 of 2; B 2 of 3 and 1 of 2; C 0 of 1 and 2 of 3.
    # Without A: headers 2 of 4, others 3 of 5. Without B: 1 of 3 and 3 of 5. Without C: 3 of 5 and 2 of 4.
    # A shot that is not on target gets 0.
    expected = [0.5, 0.5, 0, 0.6, 0.6, 0] + [third] * 3 + [0.6, 0.6, 0] + [0.6, 0, 0, 0.5, 0.5, 0.5]
    assert list(post) == pytest.approx(expected, abs=1e-9)
    assert list(post.index) == list(inputs.index)
    assert post_left_out == {}


def test_the_post_shot_xg_reads_where_each_shot_was_going_and_reports_inputs_left_out():
    # The same shots, with rows not numbered from 0. The post-shot model now reads only the side, which is
    # 0 (the middle) or 4 (a post), so each prediction is the share of goals among the other two teams'
    # shots on target with the same side. Goals on target: A side 0 2 of 2, side 4 0 of 2; B 2 of 3 and
    # 1 of 2; C 1 of 2 and 1 of 2.
    index = pd.RangeIndex(100, 118)
    teams, goals = TEAMS.set_axis(index), pd.Series(GOAL, index=index)
    on_target = pd.Series(ON_TARGET, index=index).astype(bool)
    by_team, _, _ = post_shot.my_xg_without_each_team(pd.DataFrame({"header": HEADER}, index=index), goals, teams)
    side = [0, 4, NAN, 0, 4, NAN] + [4, 0, 0, 4, 0, NAN] + [0, NAN, NAN, 4, 0, 4]
    where = pd.DataFrame({"side": side, "height": 1.0}, index=index).where(on_target)
    post, left_out = post_shot.post_shot_without_each_team(by_team, where, goals, teams, on_target, ["side"])
    # Without A: side 0 3 of 5, side 4 2 of 4. Without B: 3 of 4 and 1 of 4. Without C: 4 of 5 and 1 of 4.
    expected = [0.6, 0.5, 0, 0.6, 0.5, 0] + [0.25, 0.75, 0.75, 0.25, 0.75, 0] + [0.8, 0, 0, 0.25, 0.8, 0.25]
    assert list(post) == pytest.approx(expected, abs=1e-9)
    assert list(post.index) == list(index)
    assert left_out == {}
    # "no keeper" is 1 only for two of B's shots on target (a goal and a save), so the fit without B
    # cannot use it: it is left out, and B's shots on target get the share of goals among A's and C's,
    # 4 of 8. The other fits have two groups: A gets C's and B's other shots on target, 4 of 7, and C
    # gets A's and B's other shots on target, 4 of 7.
    where["no keeper"] = [0.0] * 6 + [1.0, 0.0, 0.0, 1.0, 0.0, 0.0] + [0.0] * 6
    post, left_out = post_shot.post_shot_without_each_team(by_team, where, goals, teams, on_target, ["no keeper"])
    seventh = 4 / 7
    expected = [seventh, seventh, 0, seventh, seventh, 0] + [0.5] * 5 + [0] + [seventh, 0, 0, seventh, seventh, seventh]
    assert list(post) == pytest.approx(expected, abs=1e-9)
    assert left_out == {"B": ["no keeper"]}


def test_each_team_gets_the_two_parts_and_their_ranks():
    # Seven shots conceded by three teams, not in team order. Off target, the post-shot xG is 0. The values
    # are exact in binary, so the ties below are real ties.
    teams = pd.Series(["A", "B", "A", "C", "B", "B", "C"])
    goals = np.array([1, 0, 0, 1, 0, 1, 0])
    on_target = np.array([True, True, False, True, False, True, True])
    my_xg = np.array([0.5, 0.25, 0.125, 0.375, 0.25, 0.25, 0.125])
    post = np.array([0.75, 0.5, 0.0, 0.5, 0.0, 0.5, 0.25])
    table = post_shot.team_table(teams, goals, on_target, my_xg, post)
    expected = pd.DataFrame(
        {
            "shots_conceded": [2, 3, 2],
            "shots_on_target_conceded": [1, 2, 2],
            "goals_conceded_from_shots": [1, 1, 1],
            "my_xg_conceded": [0.625, 0.75, 0.5],
            "post_shot_xg_conceded": [0.75, 1.0, 0.75],
            "goals_minus_my_xg": [0.375, 0.25, 0.5],
            # The two parts add up to goals minus my xG.
            "shots_part": [0.125, 0.25, 0.25],
            "goalkeeper_part": [0.25, 0.0, 0.25],
            # 1 = lowest. Teams with the same value share the best of their ranks, as in section 6.
            "rank_shots_part": [1, 2, 2],
            "rank_goalkeeper_part": [2, 1, 2],
        },
        index=pd.Index(["A", "B", "C"], name="team"),
    )
    pd.testing.assert_frame_equal(table, expected, check_dtype=False)
    # A post-shot xG off target, or a goal off target, cannot be: stop.
    with pytest.raises(ValueError):
        post_shot.team_table(teams, goals, on_target, my_xg, np.where(on_target, post, 0.1))
    with pytest.raises(ValueError):
        post_shot.team_table(teams, goals, np.array([False] + list(on_target[1:])), my_xg, np.where([False] + list(on_target[1:]), post, 0.0))


def test_the_goalkeeper_named_in_a_freeze_frame():
    def keeper(name: str, teammate: bool) -> dict:
        return {"location": [118.0, 40.0], "teammate": teammate, "position": {"name": "Goalkeeper"}, "player": {"name": name}}

    back = {"location": [110.0, 38.0], "teammate": False, "position": {"name": "Center Back"}, "player": {"name": "D"}}
    # The shooter's own goalkeeper (a teammate) did not face the shot.
    assert post_shot.goalkeeper_name([keeper("Own", True), back, keeper("Faced", False)]) == "Faced"
    assert post_shot.goalkeeper_name([back]) is None
    with pytest.raises(ValueError):
        post_shot.goalkeeper_name([keeper("One", False), keeper("Two", False)])


def test_each_goalkeeper_gets_the_shots_on_target_faced_the_goals_and_the_post_shot_xg():
    keepers = pd.Series(["K1", "K2", "K1", None, "K1"])
    goals = np.array([1, 0, 0, 1, 0])
    post = np.array([0.5, 0.25, 0.25, 0.75, 0.125])
    table = post_shot.goalkeeper_table(keepers, goals, post)
    # The most shots first; a frame that shows no goalkeeper is named so.
    expected = pd.DataFrame(
        {
            "shots_on_target_faced": [3, 1, 1],
            "goals_conceded": [1, 0, 1],
            "post_shot_xg_faced": [0.875, 0.25, 0.75],
            "goals_minus_post_shot_xg": [0.125, -0.25, 0.25],
        },
        index=pd.Index(["K1", "K2", post_shot.NOT_SHOWN], name="goalkeeper"),
    )
    pd.testing.assert_frame_equal(table, expected, check_dtype=False)


def test_the_most_goals_that_would_still_count_as_far_fewer():
    # The share of the replays, or the exact chance, that ends with 0, 1, 2 or 3 goals or fewer.
    shares = [0.01, 0.04, 0.05, 0.30]
    # "Under" is strict, as in the rule: a share equal to the line does not count.
    assert post_shot.most_goals_far_fewer(shares, 0.05) == 1
    assert post_shot.most_goals_far_fewer(shares, 0.051) == 2
    assert post_shot.most_goals_far_fewer(shares, 0.5) == 3
    # If even no goal at all would not count, there is no such number, and the calculation stops.
    with pytest.raises(ValueError):
        post_shot.most_goals_far_fewer(shares, 0.01)
    # A share of goals "or fewer" can only rise with the goals: anything else is a mistake upstream.
    with pytest.raises(ValueError):
        post_shot.most_goals_far_fewer([0.02, 0.01, 0.3], 0.05)
    # But each exact chance is added up on its own, so near 1 the last digit can fall by rounding alone.
    assert post_shot.most_goals_far_fewer([0.01, 0.04, 1.0, 1.0 - 1e-16], 0.05) == 1
