"""Step 4: draw the nine charts from the results tables (PLAN.md sections 4, 6b, 6c, 6d, 6e and 6f, D21, D22, D32,
D38, D44, D49, D53, D57).

Run from the project root:
    .venv\\Scripts\\python src\\04_charts.py

Every number on a chart is read from the tables in results/ (written by 03_metrics.py,
03b_where_how.py, 03c_how_kinds.py, 03d_entries.py, 03e_own_xg.py and 03f_post_shot.py). None is typed in. The charts
are written to results/charts/.
The titles were written for the current results: if a result changes, the
script stops and asks for new titles, so a chart can never say the opposite
of its results table.
"""
import sys
import textwrap

import matplotlib
import matplotlib.image as mpimg
import numpy as np
import pandas as pd
from matplotlib.colors import LinearSegmentedColormap, Normalize, to_rgba
from matplotlib.figure import Figure
from matplotlib.patches import Arc, Rectangle
from matplotlib.ticker import MaxNLocator, MultipleLocator, PercentFormatter

from config import (
    CHARTS_DIR,
    COMPETITION_NAME,
    FAR_FEWER_SHARE,
    LOGO_FILE,
    MOST_OF_THE_HOW_PART,
    N_REPLAYS,
    RESULTS_DIR,
    ROOT,
    SEASON_NAME,
    TEAM,
)
import where_how

# Colours. Juventus orange and the grey of the other teams stay distinct for
# colour-blind readers, and both stand out from the background (checked with a
# palette checker on 2026-11-18). Text is never in a data colour.
TEAM_COLOUR = "#eb6834"
OTHER_COLOUR = "#94928a"
BACKGROUND = "#fcfcfb"
INK = "#0b0b0b"  # titles, and the labels that matter
INK_SECONDARY = "#52514e"  # subtitles, axis labels and tick labels
INK_MUTED = "#898781"  # the data credit
GRID = "#e1e0d9"
AXIS = "#c3c2b7"
# Chart 8 colours a share from blue (fewer than the league) through grey (the same) to Juventus orange (more).
# The blue is about as light as the orange, and the two stay apart for colour-blind readers (checked with a
# palette checker on 2026-12-10). The grey in the middle has no hue, so it reads as "no difference".
FEWER_COLOUR = "#519ced"
NO_DIFFERENCE_COLOUR = "#efefef"

# StatsBomb's pitch, in yards: 80 wide, with the goal line at x = where_how.GOAL_X (chart 8).
PITCH_WIDTH = 80.0
PENALTY_AREA = (18.0, 44.0)  # depth from the goal line, width
SIX_YARD_BOX = (6.0, 20.0)
PENALTY_SPOT = 12.0  # from the goal line
ARC_RADIUS = 10.0  # the arc around the penalty spot
DISTANCE_SHOWN = 40.0  # yards from the goal: almost all shots are taken closer than this

# Sizes. Every chart is 6 inches wide (1,200 pixels). On a phone 375 pixels wide, GitHub shows it
# 309 pixels wide (checked on 2026-11-18, D27). The subtitle (14 points) is then about 10 pixels high
# and the smallest text (the footer, 10 points) about 7: small, but readable without zooming.
WIDTH_IN = 6.0
SIDE_IN = 0.3  # empty margin on the left and right
TITLE_PT, SUBTITLE_PT, LABEL_PT, TICK_PT, FOOTER_PT = 18, 14, 13, 12, 10
TITLE_CHARS, SUBTITLE_CHARS = 34, 51  # characters per line before a line break (fits DejaVu Sans)
FOOTER_IN = 0.6
DPI = 200
CREDIT = f"Data: StatsBomb · {COMPETITION_NAME} {SEASON_NAME} · penalties excluded"
# Chart 10: one colour for each part of the gap (checked with a palette checker on 2026-12-14, also for
# colour-blind readers). The weaker-chances part keeps Juventus orange, as on charts 4 and 5.
PART_COLOURS = {"fewer shots": "#3f86d6", "weaker chances": TEAM_COLOUR, "fewer goals than xG": "#7a5cb8"}


def main() -> int:
    # Ignore any personal matplotlib settings on this computer (for example a Japanese font),
    # so the charts look the same everywhere. DejaVu Sans comes with matplotlib.
    matplotlib.rcdefaults()
    matplotlib.rcParams["font.family"] = "DejaVu Sans"

    table = pd.read_csv(RESULTS_DIR / "team_metrics.csv", encoding="utf-8").set_index("team")
    tests = pd.read_csv(RESULTS_DIR / "hypothesis_tests.csv", encoding="utf-8")
    replays = pd.read_csv(RESULTS_DIR / "replay_distribution.csv", encoding="utf-8")
    where_how_teams = pd.read_csv(RESULTS_DIR / "where_how_teams.csv", encoding="utf-8").set_index("team")
    where_how_tests = pd.read_csv(RESULTS_DIR / "where_how_tests.csv", encoding="utf-8")
    how_kinds_tests = pd.read_csv(RESULTS_DIR / "how_kinds_tests.csv", encoding="utf-8")
    entries_teams = pd.read_csv(RESULTS_DIR / "entries_teams.csv", encoding="utf-8")
    # Chart 6 shows the split with all the possessions, not the check (PLAN.md section 6d).
    entries_teams = entries_teams[entries_teams["possessions_counted"] == "all"].set_index("team")
    entries_tests = pd.read_csv(RESULTS_DIR / "entries_tests.csv", encoding="utf-8")
    own_xg_teams = pd.read_csv(RESULTS_DIR / "own_xg_teams.csv", encoding="utf-8")
    own_xg_tests = pd.read_csv(RESULTS_DIR / "own_xg_tests.csv", encoding="utf-8")
    where_how_distances = pd.read_csv(RESULTS_DIR / "where_how_distances.csv", encoding="utf-8")
    post_shot_teams = pd.read_csv(RESULTS_DIR / "post_shot_teams.csv", encoding="utf-8")
    post_shot_tests = pd.read_csv(RESULTS_DIR / "post_shot_tests.csv", encoding="utf-8")
    leagues_tests = pd.read_csv(RESULTS_DIR / "leagues_tests.csv", encoding="utf-8")
    if not LOGO_FILE.exists():
        sys.exit(f"StatsBomb's logo is missing ({LOGO_FILE}). Run src/01_download.py first.")
    logo = mpimg.imread(LOGO_FILE)

    CHARTS_DIR.mkdir(parents=True, exist_ok=True)
    save(chances_chart(table, tests, logo), "1_chances.png")
    save(goals_vs_xg_chart(table, logo), "2_goals_vs_xg.png")
    save(replays_chart(table, tests, replays, logo), "3_replays.png")
    save(where_how_chart(where_how_teams, where_how_tests, logo), "4_where_how.png")
    save(how_kinds_chart(how_kinds_tests, logo), "5_how_kinds.png")
    save(entries_chart(entries_teams, entries_tests, logo), "6_entries.png")
    save(own_xg_chart(table, own_xg_teams, own_xg_tests, logo), "7_own_xg.png")
    save(distance_chart(where_how_distances, where_how_teams, where_how_tests, logo), "8_distance.png")
    save(goalkeeper_chart(post_shot_teams, post_shot_tests, logo), "9_goalkeepers.png")
    save(leagues_chart(leagues_tests, logo), "10_leagues.png")
    return 0


def chances_chart(table: pd.DataFrame, tests: pd.DataFrame, logo) -> Figure:
    """Chart 1: how many chances each team allowed, and how good they were (measures 1 and 2)."""
    expect_result(tests, "fewest chances", "not supported")
    expect_result(tests, "weakest chances", "supported")
    juve = table.loc[TEAM]
    fewest = table["shots_conceded"].idxmin()
    extra_shots = int(juve["shots_conceded"] - table.loc[fewest, "shots_conceded"])
    title = f"{TEAM} allowed the weakest chances, but not the fewest"
    subtitle = (
        f"Each dot is a team. {TEAM} faced only {extra_shots} shots more than {fewest} all season "
        f"({juve['shots_conceded_per_match']:.1f} and {table.loc[fewest, 'shots_conceded_per_match']:.1f} "
        f"per match), but the average shot had just a {juve['xg_per_shot_conceded']:.1%} chance of "
        f"going in (its xG), the lowest of the {len(table)} teams."
    )
    fig, ax = new_chart(title, subtitle, plot_in=3.9, left_in=1.25, bottom_in=0.7, logo=logo)

    x, y = table["shots_conceded_per_match"], table["xg_per_shot_conceded"]
    others = table.index != TEAM
    # A ring in the background colour keeps dots apart where they touch.
    ax.scatter(x[others], y[others], s=70, color=OTHER_COLOUR, edgecolor=BACKGROUND, linewidth=1.5, zorder=3)
    ax.scatter(x[TEAM], y[TEAM], s=140, color=TEAM_COLOUR, edgecolor=BACKGROUND, linewidth=2, zorder=4)
    # Name only the three teams that allowed the fewest shots: only one of them kept the shots weak.
    for team in table.nsmallest(3, "shots_conceded_per_match").index:
        is_team = team == TEAM
        ax.annotate(
            team, (x[team], y[team]), xytext=(9, 0), textcoords="offset points", va="center",
            fontsize=LABEL_PT, color=INK if is_team else INK_SECONDARY, fontweight="bold" if is_team else "normal",
        )
    ax.grid(color=GRID, linewidth=0.8)
    ax.margins(x=0.08, y=0.1)
    ax.yaxis.set_major_formatter(PercentFormatter(xmax=1, decimals=0))
    ax.set_xlabel("Shots conceded per match  (← fewer)", fontsize=LABEL_PT, color=INK_SECONDARY)
    ax.set_ylabel("Average chance that a shot goes in\n(xG per shot, ← lower)", fontsize=LABEL_PT,
                  color=INK_SECONDARY)
    return fig


def goals_vs_xg_chart(table: pd.DataFrame, logo) -> Figure:
    """Chart 2: goals conceded minus xG conceded for all 20 teams (measure 4, the picture promised in D17)."""
    gap = table["goals_minus_xg"].sort_values()  # the furthest below xG first
    if gap[TEAM] >= 0:
        sys.exit("The title of chart 2 was written for fewer goals than xG. Rewrite it in src/04_charts.py.")
    bigger_gap = int((gap < gap[TEAM]).sum())
    title = f"{TEAM} conceded {-gap[TEAM]:.1f} goals fewer than xG; {bigger_gap} teams had a bigger gap"
    subtitle = (
        "Goals conceded from shots minus xG conceded (what the chances were worth). "
        "Below zero: fewer goals than expected. No penalties or own goals."
    )
    fig, ax = new_chart(title, subtitle, plot_in=5.6, left_in=1.75, bottom_in=0.7, logo=logo)

    rows = range(len(gap))
    colours = [TEAM_COLOUR if team == TEAM else OTHER_COLOUR for team in gap.index]
    ax.barh(rows, gap.values, height=0.55, color=colours, linewidth=0, zorder=3)
    ax.set_yticks(list(rows), gap.index)
    ax.invert_yaxis()  # the team furthest below xG at the top
    ax.axvline(0, color=AXIS, linewidth=1, zorder=2)
    ax.spines["left"].set_visible(False)
    ax.grid(axis="x", color=GRID, linewidth=0.8)
    for label in ax.get_yticklabels():
        if label.get_text() == TEAM:
            label.set_color(INK)
            label.set_fontweight("bold")
    # Only Juventus's bar gets its value, at the end of the bar.
    ax.annotate(
        f"{gap[TEAM]:.1f}".replace("-", "−"), (gap[TEAM], list(gap.index).index(TEAM)), xytext=(-6, 0),
        textcoords="offset points", ha="right", va="center", fontsize=LABEL_PT, color=INK, fontweight="bold",
    )
    ax.set_xlabel("Goals minus xG  (← fewer than expected)", fontsize=LABEL_PT, color=INK_SECONDARY)
    return fig


def replays_chart(table: pd.DataFrame, tests: pd.DataFrame, replays: pd.DataFrame, logo) -> Figure:
    """Chart 3: the goals Juventus conceded in each replay of their season (D17)."""
    part = "goals about what xG predicted"
    expect_result(tests, part, "not far fewer")
    juve = table.loc[TEAM]
    goals, xg = int(juve["goals_conceded_from_shots"]), float(juve["xg_conceded"])
    share = float(tests.loc[tests["part"] == part, "share_of_replays_at_or_below"].item())
    n_replays = int(replays["replays_without_penalties"].sum())
    title = f"{TEAM}'s {goals} goals conceded are within what chance can explain"
    subtitle = (
        f"We replayed the season {n_replays:,} times; each shot faced scored with a probability equal to "
        f"its xG. {share:.1%} of the replays ended with {goals} goals or fewer (orange). Under "
        f"{FAR_FEWER_SHARE:.0%} would have meant far fewer than xG (rule fixed in advance)."
    )
    fig, ax = new_chart(title, subtitle, plot_in=3.7, left_in=1.05, bottom_in=0.7, logo=logo)

    shown = replays[replays["replays_without_penalties"] > 0]
    percent = 100 * shown["replays_without_penalties"] / n_replays
    colours = [TEAM_COLOUR if g <= goals else OTHER_COLOUR for g in shown["goals"]]
    ax.bar(shown["goals"], percent, width=0.8, color=colours, linewidth=0, zorder=3)
    ax.axvline(xg, color=INK_SECONDARY, linewidth=1.2, zorder=4)
    top = percent.max()
    ax.annotate(f"Expected: {xg:.1f} (xG)", (xg, top * 1.06), xytext=(6, 0), textcoords="offset points",
                ha="left", va="center", fontsize=LABEL_PT, color=INK_SECONDARY)
    at_goals = float(percent[shown["goals"] == goals].iloc[0])
    ax.annotate(f"Actual: {goals}", (goals, at_goals), xytext=(-8, 14), textcoords="offset points",
                ha="right", va="bottom", fontsize=LABEL_PT, color=INK, fontweight="bold")
    ax.set_ylim(0, top * 1.15)
    ax.grid(axis="y", color=GRID, linewidth=0.8)
    ax.xaxis.set_major_locator(MaxNLocator(integer=True))
    ax.yaxis.set_major_formatter(PercentFormatter(xmax=100, decimals=0))
    ax.set_xlabel("Goals conceded in one replay", fontsize=LABEL_PT, color=INK_SECONDARY)
    ax.set_ylabel("Share of the replays", fontsize=LABEL_PT, color=INK_SECONDARY)
    return fig


def where_how_chart(teams: pd.DataFrame, tests: pd.DataFrame, logo) -> Figure:
    """Chart 4: from the league's xG per shot to Juventus's, in two steps: where and how (PLAN.md 6b, D32)."""
    for part in ("where", "how"):
        expect_result(tests, part, "supported")
        if tests.loc[tests["part"] == part, "rank_of_20"].item() != 1:
            sys.exit(f"The subtitle of chart 4 says the {part} part was the lowest. Rewrite it in src/04_charts.py.")
    expect_result(tests, "my expectation", "met")  # the title says "about the same size"
    league, where, how = (part_value(tests, part) for part in ("league", "where", "how"))
    juve = teams.loc[TEAM]
    place, actual = float(juve["place_xg_per_shot"]), float(juve["xg_per_shot_conceded"])
    # The two steps must lead from the league's bar to Juventus's. Every number in the tables is
    # rounded to 4 decimals, so a difference of up to 0.00015 is only rounding.
    if abs(league + where - place) > 0.00015 or abs(place + how - actual) > 0.00015:
        sys.exit("In results/where_how_*.csv, the league's value plus the two parts is not Juventus's value.")

    title = f"{TEAM}'s weak chances: two parts of about the same size"
    subtitle = (
        f"From the league's average xG per shot to {TEAM}'s. Where: what shots from about the same "
        "distance and angle are worth on average. How: the rest. Each part was the lowest of the "
        f"{len(teams)} teams, and unlikely to be chance (rule fixed in advance)."
    )
    fig, ax = new_chart(title, subtitle, plot_in=2.4, left_in=1.75, bottom_in=0.95, logo=logo)

    # From the top: the league, the two steps, Juventus. Each step starts where the bar above ended,
    # and a thin dashed line joins them. Grey is the league; orange is Juventus and its two parts.
    names = ["League average", "Where the shots\nwere taken", "How (from the\nsame places)", TEAM]
    starts = [0, place, actual, 0]
    ends = [league, league, place, actual]
    colours = [OTHER_COLOUR, TEAM_COLOUR, TEAM_COLOUR, TEAM_COLOUR]
    rows = list(range(len(names)))
    height = 0.55
    ax.barh(rows, [end - start for start, end in zip(starts, ends)], left=starts, height=height,
            color=colours, linewidth=0, zorder=3)
    for row, x in enumerate([league, place, actual]):
        ax.plot([x, x], [row + height / 2, row + 1 - height / 2], color=INK_MUTED, linewidth=1,
                linestyle=(0, (2, 2)), zorder=2)
    ax.set_yticks(rows, names)
    ax.invert_yaxis()  # the league at the top, Juventus at the bottom
    for label in ax.get_yticklabels():
        if label.get_text() == TEAM:
            label.set_color(INK)
            label.set_fontweight("bold")

    # The values: the two totals at the right end of their bars, each step at the end it moves to.
    def minus(text: str) -> str:
        return text.replace("-", "−")

    ax.annotate(f"{league:.1%}", (league, 0), xytext=(6, 0), textcoords="offset points", ha="left",
                va="center", fontsize=LABEL_PT, color=INK_SECONDARY)
    for row, (step, x) in enumerate([(where, place), (how, actual)], start=1):
        ax.annotate(minus(f"{100 * step:.1f}"), (x, row), xytext=(-6, 0), textcoords="offset points",
                    ha="right", va="center", fontsize=LABEL_PT, color=INK, fontweight="bold")
    ax.annotate(f"{actual:.1%}", (actual, 3), xytext=(6, 0), textcoords="offset points", ha="left",
                va="center", fontsize=LABEL_PT, color=INK, fontweight="bold")

    ax.set_xlim(0, league * 1.2)
    ax.grid(axis="x", color=GRID, linewidth=0.8)
    ax.xaxis.set_major_formatter(PercentFormatter(xmax=1, decimals=0))
    ax.set_xlabel("Average chance that a shot goes in\n(xG per shot, ← lower)", fontsize=LABEL_PT,
                  color=INK_SECONDARY)
    return fig


def how_kinds_chart(tests: pd.DataFrame, logo) -> Figure:
    """Chart 5: Juventus's how part split into headers, pressure, the last pass and the rest (PLAN.md 6c, D38)."""
    for part in ("header", "pressure", "last pass"):
        expect_result(tests, part, "not supported")  # the subtitle says each is within what chance can explain
    expect_result(tests, "my expectation", "not met")  # the title says "only"
    explained = part_value(tests, "my expectation")
    if explained < 0:
        sys.exit("The title of chart 5 was written for a share of 0% or more. Rewrite it in src/04_charts.py.")
    how = part_value(tests, "how")
    steps = [part_value(tests, part) for part in ("header", "pressure", "last pass", "rest")]
    # The four parts must add up to the how part. Each of the five numbers is rounded to 4 decimals in the
    # table, so a difference of up to 0.00025 is only rounding.
    if abs(sum(steps) - how) > 0.00025:
        sys.exit("In results/how_kinds_tests.csv, the four parts do not add up to the how part.")

    title = f"The how part: headers, pressure and the last pass explain only {explained:.0%}"
    subtitle = (
        f"How part: {TEAM}'s xG per shot conceded minus what shots from the same places are worth. "
        f"We expected the three kinds to explain {MOST_OF_THE_HOW_PART:.0%} or more. Each is within "
        "what chance can explain (rule fixed in advance). The rest: what they do not explain."
    )
    fig, ax = new_chart(title, subtitle, plot_in=3.0, left_in=1.75, bottom_in=0.95, logo=logo)

    # In percentage points of xG per shot. From the top: the three kinds and the rest, each starting where the
    # bar above ended (the first one at zero), and a thin dashed line joins them. At the bottom, the how part
    # as a whole, from zero to where the rest ended. All the bars are Juventus's, so all are orange.
    names = ["Headers", "Under pressure", "Kind of the\nlast pass", "The rest", "How (from the\nsame places)"]
    points = [100 * step for step in steps] + [100 * how]
    ends, end = [], 0.0
    for step in points[:-1]:
        end += step
        ends.append(end)
    starts = [0.0] + ends[:-1] + [0.0]
    ends.append(points[-1])
    rows = list(range(len(names)))
    height = 0.55
    ax.barh(rows, points, left=starts, height=height, color=TEAM_COLOUR, linewidth=0, zorder=3)
    for row, x in enumerate(ends[:-1]):
        ax.plot([x, x], [row + height / 2, row + 1 - height / 2], color=INK_MUTED, linewidth=1,
                linestyle=(0, (2, 2)), zorder=2)
    ax.axvline(0, color=AXIS, linewidth=1, zorder=2)
    ax.spines["left"].set_visible(False)  # the left edge means nothing here; zero is the line
    ax.set_yticks(rows, names)
    ax.invert_yaxis()  # the three kinds at the top, the how part as a whole at the bottom
    ax.get_yticklabels()[-1].set_color(INK)
    ax.get_yticklabels()[-1].set_fontweight("bold")

    # Each value at the end its bar moves to, as on chart 4. Two decimals, because with one the header and
    # pressure parts would read 0.0. The rest and the whole how part stand out; the three kinds do not.
    for row, (step, x) in enumerate(zip(points, ends)):
        stands_out = row >= 3
        ax.annotate(f"{step:+.2f}".replace("-", "−"), (x, row), xytext=(6 if step > 0 else -6, 0),
                    textcoords="offset points", ha="left" if step > 0 else "right", va="center",
                    fontsize=LABEL_PT, color=INK if stands_out else INK_SECONDARY,
                    fontweight="bold" if stands_out else "normal")

    # Room on both sides of the bars for the values.
    low, high = min([0.0] + ends), max([0.0] + ends)
    span = high - low
    ax.set_xlim(low - 0.45 * span, high + 0.35 * span)
    ax.xaxis.set_major_locator(MultipleLocator(0.5))
    ax.grid(axis="x", color=GRID, linewidth=0.8)
    ax.set_xlabel("Percentage points of xG per shot\n(← lower)", fontsize=LABEL_PT, color=INK_SECONDARY)
    return fig


def entries_chart(teams: pd.DataFrame, tests: pd.DataFrame, logo) -> Figure:
    """Chart 6: from the league's shots conceded per match to Juventus's, in three steps (PLAN.md 6d, D44)."""
    for part in ("entries", "shots per entry"):
        expect_result(tests, part, "supported")  # the subtitle says both are lower than chance can explain
    league, gap = part_value(tests, "league"), part_value(tests, "gap")
    steps = [part_value(tests, part) for part in ("possession part", "entry part", "shots-per-entry part")]
    if max(steps) >= 0:
        sys.exit("The title of chart 6 says Juventus was lower at each step. Rewrite it in src/04_charts.py.")
    actual = float(teams.loc[TEAM, "shots_per_team_match"])
    # The three parts must add up to the gap, and the league plus the gap must be Juventus's value. Every number
    # in the tables is rounded to 4 decimals, so a difference of up to 0.0002 (four numbers) or 0.00015 (three)
    # is only rounding.
    if abs(sum(steps) - gap) > 0.0002 or abs(league + gap - actual) > 0.00015:
        sys.exit("In results/entries_*.csv, the three parts do not lead from the league's value to Juventus's.")
    # The chart shows each value with one decimal. Those must add up too, or a reader who adds them up
    # finds another total.
    shown = [float(f"{value:.1f}") for value in (league, *steps, actual)]
    if abs(shown[0] + sum(shown[1:4]) - shown[4]) > 1e-9:
        sys.exit("With one decimal, the values on chart 6 do not add up. Show more decimals in src/04_charts.py.")
    ranks = [int(tests.loc[tests["part"] == part, "rank_of_20"].item()) for part in ("entries", "shots per entry")]

    title = f"Fewer shots against {TEAM}: lower at each of the three steps"
    subtitle = (
        "Shots per match = the opponents' possessions × the share reaching the final third × the shots per "
        f"possession that got there. {TEAM} was {ordinal(ranks[0])} and {ordinal(ranks[1])} lowest of the "
        f"{len(teams)} teams in the last two, both lower than chance can explain (rule fixed in advance)."
    )
    fig, ax = new_chart(title, subtitle, plot_in=3.0, left_in=2.1, bottom_in=0.7, logo=logo)

    # From the top: the league, the three steps, Juventus. Each step starts where the bar above ended,
    # and a thin dashed line joins them. Grey is the league; orange is Juventus and its three parts.
    names = ["League average", "Possessions", "Share reaching\nthe final third", "Shots per possession\nthat got there",
             TEAM]
    levels = [league]  # where each step leaves the value: the league, then after each of the three steps
    for step in steps:
        levels.append(levels[-1] + step)
    starts = [0.0] + levels[1:] + [0.0]
    ends = [league] + levels[:3] + [actual]
    colours = [OTHER_COLOUR] + [TEAM_COLOUR] * 4
    rows = list(range(len(names)))
    height = 0.55
    ax.barh(rows, [end - start for start, end in zip(starts, ends)], left=starts, height=height,
            color=colours, linewidth=0, zorder=3)
    for row, x in enumerate(levels):
        ax.plot([x, x], [row + height / 2, row + 1 - height / 2], color=INK_MUTED, linewidth=1,
                linestyle=(0, (2, 2)), zorder=2)
    ax.set_yticks(rows, names)
    ax.invert_yaxis()  # the league at the top, Juventus at the bottom
    for label in ax.get_yticklabels():
        if label.get_text() == TEAM:
            label.set_color(INK)
            label.set_fontweight("bold")

    # The values, as on chart 4: the two totals at the right end of their bars, each step at the end it moves to.
    ax.annotate(f"{league:.1f}", (league, 0), xytext=(6, 0), textcoords="offset points", ha="left",
                va="center", fontsize=LABEL_PT, color=INK_SECONDARY)
    for row, step in enumerate(steps, start=1):
        ax.annotate(f"{step:.1f}".replace("-", "−"), (levels[row], row), xytext=(-6, 0), textcoords="offset points",
                    ha="right", va="center", fontsize=LABEL_PT, color=INK, fontweight="bold")
    ax.annotate(f"{actual:.1f}", (actual, len(names) - 1), xytext=(6, 0), textcoords="offset points", ha="left",
                va="center", fontsize=LABEL_PT, color=INK, fontweight="bold")

    ax.set_xlim(0, league * 1.2)
    ax.xaxis.set_major_locator(MultipleLocator(2))  # whole shots, without a decimal point
    ax.grid(axis="x", color=GRID, linewidth=0.8)
    ax.set_xlabel("Shots conceded per match  (← fewer)", fontsize=LABEL_PT, color=INK_SECONDARY)
    return fig


def own_xg_chart(table: pd.DataFrame, own_teams: pd.DataFrame, own_tests: pd.DataFrame, logo) -> Figure:
    """Chart 7: Juventus's goals against the goals expected by three xG models (PLAN.md 6e, D48, D49)."""
    replay = "goals about what xG predicted"
    statsbomb, check, mine = "StatsBomb's xG", "my xG with the goalkeeper's position (check)", "my xG"
    replays = own_tests[own_tests["part"] == replay].set_index("xg")
    # The title says "only with my xG": far fewer goals than xG with my xG, and not with the other two.
    for model in (statsbomb, check, mine):
        start, result = "far fewer" if model == mine else "not far fewer", replays.loc[model, "result"]
        if not result.startswith(start):
            sys.exit(f"The title of chart 7 was written for a result that starts with '{start}' with {model}, "
                     f"but the result is now '{result}'. Rewrite the title in src/04_charts.py.")
    goals = int(table.loc[TEAM, "goals_conceded_from_shots"])
    juve = own_teams[own_teams["team"] == TEAM].set_index("xg")
    expected = {statsbomb: float(table.loc[TEAM, "xg_conceded"])}
    for model in (check, mine):
        if int(juve.loc[model, "goals_conceded_from_shots"]) != goals:
            sys.exit(f"In results/own_xg_teams.csv, {TEAM}'s goals are not those in results/team_metrics.csv.")
        expected[model] = float(juve.loc[model, "xg_conceded"])
    # Goals minus xG in the tests table must be the goals minus the xG conceded. Both xG numbers are rounded
    # to 4 decimals, so a difference of up to 0.00015 is only rounding.
    for model, xg in expected.items():
        if abs(goals - xg - float(replays.loc[model, "value"])) > 0.00015:
            sys.exit(f"In results/own_xg_tests.csv, goals minus xG with {model} does not match the goals and the "
                     "xG conceded in results/team_metrics.csv and results/own_xg_teams.csv.")
    share = replays["share_of_replays_at_or_below"].astype(float)
    exact = replays["exact_chance_at_or_below"].astype(float)

    # The title says "only just": with my xG, the replays are under the line and the exact chance is not
    # (D48). The chart shows both with one decimal, so with one decimal they must still be on these sides.
    def shown(value: float) -> float:  # 0.0487 -> 4.9, as the chart shows it
        return float(f"{value:.1%}".rstrip("%"))

    if not (share[mine] < FAR_FEWER_SHARE <= exact[mine]
            and shown(share[mine]) < 100 * FAR_FEWER_SHARE <= shown(exact[mine])):
        sys.exit("The title of chart 7 says 'only just': with my xG, the share of the replays is under the line "
                 "and the exact chance is on or over it, also with one decimal. That is no longer so. "
                 "Rewrite the title in src/04_charts.py.")

    title = "Far fewer goals than expected? Only with my xG, and only just"
    subtitle = (
        f"Bars: the goals three xG models expected from the shots {TEAM} faced. Line: the {goals} they "
        f"conceded. Far fewer: under {FAR_FEWER_SHARE:.0%} of {N_REPLAYS:,} replays of the season end with "
        f"{goals} or fewer (rule fixed in advance)."
    )
    fig, ax = new_chart(title, subtitle, plot_in=3.55, left_in=SIDE_IN + 0.05, bottom_in=0.7, logo=logo)

    # From the top, the model that expected the fewest goals. Each bar has its name above it and, below it,
    # how often the replays ended with as few goals as Juventus conceded. The names and these lines use the
    # whole width, so they stay readable on a phone. All the bars are Juventus's, so all are orange; my xG,
    # the one the title is about, stands out in the text.
    names = {statsbomb: "StatsBomb's xG", check: "My xG with the keeper's position", mine: "My xG"}
    order = sorted(expected, key=expected.get)
    rows = list(range(len(order)))
    height = 0.34
    ax.barh(rows, [expected[model] for model in order], height=height, color=TEAM_COLOUR, linewidth=0, zorder=3)
    ax.axvline(goals, color=INK_SECONDARY, linewidth=1.2, zorder=4)
    # A box in the background colour behind each text keeps the line from running through it.
    behind = {"boxstyle": "square,pad=0.15", "facecolor": BACKGROUND, "edgecolor": "none"}
    for row, model in enumerate(order):
        colour, weight = (INK, "bold") if model == mine else (INK_SECONDARY, "normal")
        ax.annotate(names[model], (0, row - height / 2), xytext=(0, 5), textcoords="offset points", ha="left",
                    va="bottom", fontsize=LABEL_PT, color=colour, fontweight=weight, bbox=behind, zorder=5)
        ax.annotate(f"{expected[model]:.1f}", (expected[model], row), xytext=(6, 0), textcoords="offset points",
                    ha="left", va="center", fontsize=LABEL_PT, color=colour, fontweight=weight, zorder=5)
        ax.annotate(f"{goals} or fewer in {share[model]:.1%} of the replays (exact chance {exact[model]:.1%})",
                    (0, row + height / 2), xytext=(0, -5), textcoords="offset points", ha="left", va="top",
                    fontsize=TICK_PT, color=colour, fontweight=weight, bbox=behind, zorder=5)
    top = -0.8  # room above the first name for the line's label
    ax.annotate(f"Actual: {goals}", (goals, top), xytext=(5, -2), textcoords="offset points", ha="left", va="top",
                fontsize=LABEL_PT, color=INK, fontweight="bold", zorder=5)
    ax.set_ylim(len(rows) - 0.4, top)  # the first model at the top
    ax.set_yticks([])
    ax.spines["left"].set_visible(False)  # the bars start at zero; the names stand where the axis would be
    ax.set_xlim(0, max(expected.values()) * 1.15)
    ax.xaxis.set_major_locator(MultipleLocator(5))
    ax.grid(axis="x", color=GRID, linewidth=0.8)
    ax.set_xlabel("Goals conceded in the season", fontsize=LABEL_PT, color=INK_SECONDARY)
    return fig


def distance_chart(distances: pd.DataFrame, teams: pd.DataFrame, tests: pd.DataFrame, logo) -> Figure:
    """Chart 8: on a pitch, the share of the shots against Juventus from each distance group of the zones, drawn as
    rings around the goal (PLAN.md 6b, D53). Shown, not judged: the where part of chart 4 is the judged result.
    """
    part = tests.set_index("part")
    team_distance = float(part.loc["shot distance", "value"])
    league_distance = float(part.loc["league shot distance", "value"])
    # The title says "farther from the goal", and the subtitle "the farthest of the teams".
    if not team_distance > league_distance or part.loc["shot distance", "rank_of_20"] != 1:
        sys.exit(f"The title of chart 8 says that the shots against {TEAM} were taken the farthest from the goal. "
                 "Rewrite it in src/04_charts.py.")
    if distances["team_shots"].sum() != teams.loc[TEAM, "shots_conceded"]:
        sys.exit(f"results/where_how_distances.csv does not have all the shots against {TEAM}.")
    # The middle of the colour scale is the league's share, the same for every ring. Ties at the edge of a group
    # can move a few shots, so up to 0.05 percentage points from it is fine.
    each_share = 1 / len(distances)
    if (distances["league_share"] - each_share).abs().max() > 0.0005:
        sys.exit("In results/where_how_distances.csv, the distance groups do not hold the same share of the league's "
                 "shots, as chart 8 says. Rewrite it in src/04_charts.py.")
    shares = distances["team_share"].to_numpy()
    cuts = distances["distance_to"].to_numpy()
    farthest_from = float(distances["distance_from"].iloc[-1])
    # The two labels: the nearest ring's inside the six-yard box, the farthest ring's inside what is shown of it.
    if cuts[0] <= SIX_YARD_BOX[0] or DISTANCE_SHOWN - farthest_from < 4:
        sys.exit("A label of chart 8 would not be inside its ring. Move it in src/04_charts.py.")

    # Every pixel of the pitch gets the colour of its ring: one cell per pixel of the picture, x towards the goal
    # in the rows, y across in the columns. Ring g holds the distances above cuts[g - 1], up to cuts[g].
    plot_w_in = WIDTH_IN - 2 * SIDE_IN
    per_yard = plot_w_in * DPI / PITCH_WIDTH
    goal_x, centre = where_how.GOAL_X, where_how.GOAL_CENTRE_Y
    xs = goal_x - DISTANCE_SHOWN + (np.arange(round(DISTANCE_SHOWN * per_yard)) + 0.5) / per_yard
    ys = (np.arange(round(PITCH_WIDTH * per_yard)) + 0.5) / per_yard
    x, y = np.meshgrid(xs, ys, indexing="ij")
    distance = where_how.goal_distance(x, y)
    ring = np.searchsorted(cuts[:-1], distance, side="left")
    limit = np.ceil(np.abs(shares - each_share).max() / 0.005) * 0.005  # up to the next half percentage point
    cmap = LinearSegmentedColormap.from_list("fewer_more", [FEWER_COLOUR, NO_DIFFERENCE_COLOUR, TEAM_COLOUR])
    norm = Normalize(each_share - limit, each_share + limit)
    image = cmap(norm(shares[ring]))
    # A gap of two pixels in the background colour between two rings. Nothing beyond the distance shown: the
    # farthest ring has no outer edge, and in the corners of the pitch it would look far bigger than it is.
    edge = np.zeros(ring.shape, dtype=bool)
    edge[1:, :] |= ring[1:, :] != ring[:-1, :]
    edge[:, 1:] |= ring[:, 1:] != ring[:, :-1]
    edge[:-1, :] |= edge[1:, :].copy()
    edge[:, :-1] |= edge[:, 1:].copy()
    image[edge | (distance > DISTANCE_SHOWN)] = to_rgba(BACKGROUND)

    title = f"The shots against {TEAM} were taken farther from the goal"
    subtitle = (
        f"Each ring holds {each_share:.0%} of the league's non-penalty shots, by distance to the goal. On average, "
        f"the shots against {TEAM} were taken {team_distance:.1f} yards out, the farthest of the "
        f"{len(teams)} teams (league: {league_distance:.1f})."
    )
    plot_in = plot_w_in * DISTANCE_SHOWN / PITCH_WIDTH
    fig, ax = new_chart(title, subtitle, plot_in=plot_in, left_in=SIDE_IN, bottom_in=1.25, logo=logo)
    ax.imshow(image, extent=(0, PITCH_WIDTH, goal_x - DISTANCE_SHOWN, goal_x), origin="lower",
              interpolation="nearest", zorder=1)
    ax.set_xlim(0, PITCH_WIDTH)
    ax.set_ylim(goal_x - DISTANCE_SHOWN, goal_x)
    ax.set_aspect("equal")
    ax.axis("off")

    # The pitch: the goal line, the touchlines (the pitch goes on below), the two boxes, the arc and the spot.
    line = dict(color=INK_SECONDARY, linewidth=1.0, zorder=3, clip_on=False)
    ax.plot([0, PITCH_WIDTH], [goal_x, goal_x], **line)
    for side in (0, PITCH_WIDTH):
        ax.plot([side, side], [goal_x - DISTANCE_SHOWN, goal_x], **line)
    for depth, width in (PENALTY_AREA, SIX_YARD_BOX):
        ax.add_patch(Rectangle((centre - width / 2, goal_x - depth), width, depth, fill=False, **line))
    spot = goal_x - PENALTY_SPOT
    half = np.degrees(np.arcsin((PENALTY_AREA[0] - PENALTY_SPOT) / ARC_RADIUS))  # only the arc outside the area
    ax.add_patch(Arc((centre, spot), 2 * ARC_RADIUS, 2 * ARC_RADIUS, theta1=180 + half, theta2=360 - half, **line))
    ax.plot([centre], [spot], marker="o", markersize=2.5, color=INK_SECONDARY, zorder=3)
    ax.plot(list(where_how.POST_YS), [goal_x, goal_x], color=INK, linewidth=4, solid_capstyle="butt", zorder=4)
    nearest_at = goal_x - SIX_YARD_BOX[0] / 2
    farthest_at = goal_x - (farthest_from + DISTANCE_SHOWN) / 2
    for share, at in ((shares[0], nearest_at), (shares[-1], farthest_at)):
        ax.annotate(f"{share:.1%}", (centre, at), ha="center", va="center", fontsize=LABEL_PT, color=INK,
                    fontweight="bold", zorder=5)

    # The colour scale, under the pitch, with a mark every 3 percentage points from the league's share.
    height_in = fig.get_size_inches()[1]
    bar_side = SIDE_IN / WIDTH_IN + 0.17
    bar_ax = fig.add_axes((bar_side, (FOOTER_IN + 0.95) / height_in, 1 - 2 * bar_side, 0.13 / height_in))
    low, high = each_share - limit, each_share + limit
    bar_ax.imshow(np.linspace(low, high, 256)[None, :], aspect="auto", cmap=cmap, norm=norm, extent=(low, high, 0, 1))
    steps = int(limit // 0.03)
    marks = [each_share + 0.03 * k for k in range(-steps, steps + 1)]
    bar_ax.set_xticks(marks, [f"{mark:.0%}" for mark in marks])
    bar_ax.set_yticks([])
    bar_ax.tick_params(length=0, pad=4, labelsize=TICK_PT, labelcolor=INK_SECONDARY)
    for spine in bar_ax.spines.values():
        spine.set_visible(False)
    bar_ax.set_xlabel(f"Share of the shots against {TEAM}\n(the league: {each_share:.0%} in each ring)",
                      fontsize=LABEL_PT, color=INK_SECONDARY)
    return fig


def goalkeeper_chart(teams: pd.DataFrame, tests: pd.DataFrame, logo) -> Figure:
    """Chart 9: from the goals that my xG expected to the goals that Juventus conceded, in two steps: where the shots
    went and the goalkeepers (PLAN.md 6f, D56, D57)."""
    main, check = "post-shot xG", "post-shot xG with the goalkeeper's position (check)"
    judged = tests[tests["part"] == "goalkeeper part"].set_index("model")
    # The title says that chance can explain the goalkeepers' part; the check gives the same answer.
    for model in (main, check):
        result = judged.loc[model, "result"]
        if not result.startswith("not supported"):
            sys.exit(f"The title of chart 9 was written for a goalkeeper part that is not supported with {model}, "
                     f"but the result is now '{result}'. Rewrite the title in src/04_charts.py.")
    juve = teams[(teams["model"] == main) & (teams["team"] == TEAM)].iloc[0]
    expected, goals = float(juve["my_xg_conceded"]), int(juve["goals_conceded_from_shots"])
    steps = [float(juve["shots_part"]), float(juve["goalkeeper_part"])]
    # "Partly": both parts are below zero, so each is only a part of the gap.
    if max(steps) >= 0:
        sys.exit("The title of chart 9 says 'partly': both parts are below zero. That is no longer so. "
                 "Rewrite the title in src/04_charts.py.")
    if abs(steps[1] - float(judged.loc[main, "value"])) > 1e-9:
        sys.exit("In results/post_shot_*.csv, Juventus's goalkeeper part is not the same in the teams and the tests.")
    # My xG and the two parts must lead to the goals. Each is rounded to 4 decimals, so a difference of up to
    # 0.00015 (three numbers) is only rounding.
    if abs(expected + sum(steps) - goals) > 0.00015:
        sys.exit("In results/post_shot_teams.csv, the two parts do not lead from my xG to the goals conceded.")
    # The chart shows the values with two decimals (one is not enough here). Those must add up too, or a reader
    # who adds them up finds another total.
    if abs(sum(float(f"{value:.2f}") for value in (expected, *steps)) - goals) > 1e-9:
        sys.exit("With two decimals, the values on chart 9 do not add up. Show more decimals in src/04_charts.py.")
    share = float(judged.loc[main, "share_of_replays_at_or_below"])

    title = "Was it the goalkeepers? Partly, but chance can explain their part"
    subtitle = (
        "Post-shot xG: the chance of a goal from my xG and where each shot on target was going. "
        f"In {N_REPLAYS:,} replays of the shots on target, {share:.1%} end with {goals} goals or fewer; "
        f"far fewer would need under {FAR_FEWER_SHARE:.0%} (rule fixed in advance)."
    )
    fig, ax = new_chart(title, subtitle, plot_in=2.5, left_in=2.2, bottom_in=0.7, logo=logo)

    # From the top: what my xG expected (grey, as the league on charts 4 and 6: my xG is fitted on the other
    # teams' shots), the two steps, and the goals conceded. Each step starts where the bar above ended, and a thin
    # dashed line joins them.
    names = ["Expected by my xG", "Where the shots went", "The goalkeepers", "Goals conceded"]
    levels = [expected, expected + steps[0], goals]  # where each bar leaves the value
    starts = [0.0, levels[1], levels[2], 0.0]
    ends = [expected, levels[0], levels[1], goals]
    colours = [OTHER_COLOUR] + [TEAM_COLOUR] * 3
    rows = list(range(len(names)))
    height = 0.55
    ax.barh(rows, [end - start for start, end in zip(starts, ends)], left=starts, height=height,
            color=colours, linewidth=0, zorder=3)
    for row, x in enumerate(levels):
        ax.plot([x, x], [row + height / 2, row + 1 - height / 2], color=INK_MUTED, linewidth=1,
                linestyle=(0, (2, 2)), zorder=2)
    ax.set_yticks(rows, names)
    ax.invert_yaxis()  # my xG at the top, the goals at the bottom
    for label in ax.get_yticklabels():
        if label.get_text() == names[-1]:
            label.set_color(INK)
            label.set_fontweight("bold")

    # The values, as on chart 6: the two totals at the right end of their bars, each step at the end it moves to.
    ax.annotate(f"{expected:.2f}", (expected, 0), xytext=(6, 0), textcoords="offset points", ha="left",
                va="center", fontsize=LABEL_PT, color=INK_SECONDARY)
    for row, step in enumerate(steps, start=1):
        ax.annotate(f"{step:.2f}".replace("-", "−"), (levels[row], row), xytext=(-6, 0), textcoords="offset points",
                    ha="right", va="center", fontsize=LABEL_PT, color=INK, fontweight="bold")
    ax.annotate(f"{goals}", (goals, len(names) - 1), xytext=(6, 0), textcoords="offset points", ha="left",
                va="center", fontsize=LABEL_PT, color=INK, fontweight="bold")

    ax.set_xlim(0, expected * 1.2)
    ax.xaxis.set_major_locator(MultipleLocator(5))
    ax.grid(axis="x", color=GRID, linewidth=0.8)
    ax.set_xlabel("Goals conceded in the season  (← fewer)", fontsize=LABEL_PT, color=INK_SECONDARY)
    return fig


def leagues_chart(tests: pd.DataFrame, logo) -> Figure:
    """Chart 10: the best defence of each league, its gap to its own league split into three parts, and whether
    it conceded few goals in the same way as Juventus (PLAN.md 6g, D59, D61, D62)."""
    parts = list(PART_COLOURS)
    teams = tests.loc[tests["part"] == "gap", ["league", "team"]].values.tolist()
    if teams[0][1] != TEAM:
        sys.exit("Chart 10 shows Juventus first, but results/leagues_tests.csv does not start with Juventus.")
    rows = []
    for league, team in teams:
        own = tests[(tests["league"] == league) & (tests["team"] == team)].set_index("part")
        values = [float(own.loc[part, "part_of_gap"]) for part in parts]
        gap = float(own.loc["gap", "part_of_gap"])
        # The bar is drawn from 0 to the left, one part after the other: that needs every part below zero.
        if max(values) >= 0:
            sys.exit(f"Chart 10 draws every part below zero, but one of {team}'s parts is not. "
                     "Change the chart in src/04_charts.py.")
        # Each part is rounded to 4 decimals, so a difference of up to 0.0002 (four numbers) is only rounding.
        if abs(sum(values) - gap) > 0.0002:
            sys.exit(f"In results/leagues_tests.csv, {team}'s three parts do not add up to its gap.")
        supported = [own.loc[part, "result"] == "supported" for part in parts]
        same_way = own.loc["the same way as Juventus", "result"]
        # The label on the right must say what the three judgements on the bar say.
        if same_way.startswith("yes") != (supported[0] and supported[1] and not supported[2]):
            sys.exit(f"In results/leagues_tests.csv, {team}'s label does not follow from its three judgements.")
        rows.append((team, league, values, gap, supported, same_way.startswith("yes")))
    n_same = sum(row[5] for row in rows[1:])
    expected = tests.loc[tests["part"] == "my expectation"].iloc[0]
    if int(round(float(expected["value"]))) != n_same:
        sys.exit("In results/leagues_tests.csv, my expectation does not count the teams that the labels count.")
    words = {0: "none", 1: "one", 2: "two", 3: "three", 4: "four"}
    n_others = len(rows) - 1

    title = f"{words[n_same].capitalize()} of the {words[n_others]} other best defences conceded few goals the same way"
    subtitle = (
        "Goals per match from non-penalty shots, against the team's own league. Solid: lower than chance can "
        "explain (under 5%, rule fixed in advance); hatched: within chance. Same way as Juventus: shots and "
        "chances solid, goals vs xG hatched."
    )
    fig, ax = new_chart(title, subtitle, plot_in=3.2, left_in=1.75, bottom_in=1.45, logo=logo,
                        credit="Data: StatsBomb · 4 leagues 2015/16 · penalties excluded")

    height = 0.55
    for row, (team, league, values, gap, supported, _) in enumerate(rows):
        right = 0.0
        for part, value, is_supported in zip(parts, values, supported):
            colour = PART_COLOURS[part]
            # Within chance: a light fill with hatching in the part's colour, so it is not told by colour alone.
            ax.barh(row, value, left=right, height=height, color=to_rgba(colour, 1.0 if is_supported else 0.25),
                    linewidth=0, zorder=3)
            if not is_supported:
                ax.barh(row, value, left=right, height=height, fill=False, hatch="////", edgecolor=colour,
                        linewidth=0, zorder=4)
            right += value
            # A thin gap of background colour between two parts.
            ax.plot([right, right], [row - height / 2, row + height / 2], color=BACKGROUND, linewidth=1.5, zorder=5)
        ax.annotate(f"{gap:.2f}".replace("-", "−"), (gap, row), xytext=(-5, 0), textcoords="offset points",
                    ha="right", va="center", fontsize=LABEL_PT, color=INK_SECONDARY)
    ax.set_yticks(range(len(rows)), [f"{team}\n{league}" for team, league, *_ in rows])
    ax.invert_yaxis()  # Juventus at the top
    for label in ax.get_yticklabels():
        label.set_fontsize(TICK_PT - 1)
        if label.get_text().startswith(TEAM):
            label.set_color(INK)
            label.set_fontweight("bold")

    # On the right of 0: the answer for each team.
    low = min(row[3] for row in rows)
    ax.set_xlim(low * 1.4, -low * 0.42)
    ax.text(0.02 * -low, -0.75, "Same way?", ha="left", va="center", fontsize=LABEL_PT, color=INK_SECONDARY)
    for row, (*_, is_same) in enumerate(rows):
        ax.text(0.06 * -low, row, "yes" if is_same else "no", ha="left", va="center", fontsize=LABEL_PT,
                color=INK, fontweight="bold" if is_same else "normal")
    ax.set_ylim(len(rows) - 0.5, -1.1)
    ax.axvline(0, color=AXIS, linewidth=1, zorder=2)
    ax.spines["left"].set_visible(False)
    # Ticks only on the left of 0: the right is for the answers.
    ax.set_xticks(np.arange(0, low * 1.4, -0.2), [f"{x:.1f}".replace("-", "−") for x in np.arange(0, low * 1.4, -0.2)])
    ax.grid(axis="x", color=GRID, linewidth=0.8)
    ax.set_xlabel("Goals per match vs its league  (← fewer)", fontsize=LABEL_PT, color=INK_SECONDARY)

    handles = [Rectangle((0, 0), 1, 1, color=PART_COLOURS[part]) for part in parts]
    handles.append(Rectangle((0, 0), 1, 1, facecolor=to_rgba(INK_MUTED, 0.25), hatch="////", edgecolor=INK_MUTED,
                             linewidth=0))
    names = ["Fewer shots", "Weaker chances", "Fewer goals than xG", "Hatched: within chance"]
    ax.legend(handles, names, loc="upper left", bbox_to_anchor=(-0.42, -0.2), ncol=2, frameon=False,
              fontsize=TICK_PT, handlelength=1.4, columnspacing=1.2)
    return fig


def ordinal(n: int) -> str:
    """3 -> '3rd', 5 -> '5th'. 11, 12 and 13 take 'th'."""
    suffix = "th" if n % 100 in (11, 12, 13) else {1: "st", 2: "nd", 3: "rd"}.get(n % 10, "th")
    return f"{n}{suffix}"


def new_chart(title: str, subtitle: str, plot_in: float, left_in: float, bottom_in: float, logo, credit=CREDIT):
    """A chart with a title, a subtitle, one plot, and a footer with the data credit and StatsBomb's logo.

    Sizes are set in inches, so the text has the same size on all the charts.
    plot_in: height of the plot; left_in and bottom_in: room for the tick labels and axis labels.
    """
    title_lines = textwrap.wrap(title, TITLE_CHARS)
    subtitle_lines = textwrap.wrap(subtitle, SUBTITLE_CHARS)
    title_in = len(title_lines) * TITLE_PT * 1.2 / 72  # 72 points in an inch
    subtitle_in = len(subtitle_lines) * SUBTITLE_PT * 1.35 / 72
    top_in = 0.25 + title_in + 0.12 + subtitle_in + 0.3
    height_in = top_in + plot_in + bottom_in + FOOTER_IN
    fig = Figure(figsize=(WIDTH_IN, height_in), facecolor=BACKGROUND)

    def fx(inches: float) -> float:  # inches from the left -> share of the width
        return inches / WIDTH_IN

    def fy(inches: float) -> float:  # inches from the bottom -> share of the height
        return inches / height_in

    y = height_in - 0.25
    fig.text(fx(SIDE_IN), fy(y), "\n".join(title_lines), ha="left", va="top", fontsize=TITLE_PT,
             fontweight="bold", color=INK, linespacing=1.2)
    y -= title_in + 0.12
    fig.text(fx(SIDE_IN), fy(y), "\n".join(subtitle_lines), ha="left", va="top", fontsize=SUBTITLE_PT,
             color=INK_SECONDARY, linespacing=1.35)

    ax = fig.add_axes((fx(left_in), fy(FOOTER_IN + bottom_in), fx(WIDTH_IN - left_in - SIDE_IN), fy(plot_in)))
    ax.set_facecolor(BACKGROUND)
    for side in ("top", "right"):
        ax.spines[side].set_visible(False)
    for side in ("left", "bottom"):
        ax.spines[side].set_color(AXIS)
    ax.tick_params(length=0, pad=5, labelsize=TICK_PT, labelcolor=INK_SECONDARY)
    ax.set_axisbelow(True)

    # Footer: the data credit on the left and StatsBomb's logo on the right (D22).
    fig.text(fx(SIDE_IN), fy(FOOTER_IN / 2), credit, ha="left", va="center", fontsize=FOOTER_PT, color=INK_MUTED)
    logo_w = 1.1
    logo_h = logo_w * logo.shape[0] / logo.shape[1]
    logo_ax = fig.add_axes((fx(WIDTH_IN - SIDE_IN - logo_w), fy(FOOTER_IN / 2 - logo_h / 2), fx(logo_w), fy(logo_h)))
    logo_ax.imshow(logo)
    logo_ax.axis("off")
    return fig, ax


def expect_result(tests: pd.DataFrame, part: str, start: str) -> None:
    """Stop if a result is not the one that the chart's title was written for."""
    result = tests.loc[tests["part"] == part, "result"].item()
    if not result.startswith(start):
        sys.exit(
            f"The chart titles were written for a result that starts with '{start}' in '{part}', "
            f"but the result is now '{result}'. Rewrite the titles in src/04_charts.py."
        )


def part_value(tests: pd.DataFrame, part: str) -> float:
    """The value of one part (one row) of a tests table."""
    return float(tests.loc[tests["part"] == part, "value"].item())


def save(fig: Figure, name: str) -> None:
    out = CHARTS_DIR / name
    # No software version in the file, so a rerun with the same libraries gives the same file.
    fig.savefig(out, dpi=DPI, facecolor=BACKGROUND, metadata={"Software": None})
    print(f"Written: {out.relative_to(ROOT).as_posix()}")


if __name__ == "__main__":
    sys.exit(main())
