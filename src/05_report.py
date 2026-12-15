"""Step 5: write the README and the one-page summaries, with every number from the results tables (D23).

Run from the project root:
    .venv\\Scripts\\python src\\05_report.py

The text is written by hand in templates/, with a placeholder such as {{juve_goals_total}} wherever a
number goes. This script reads the tables in results/, fills in every placeholder, and writes
README.md, docs/details.md, docs/summary_en.md and docs/summary_ja.md.

It stops, and writes nothing, if:
- a result is no longer the one that the text was written for (the text would then be wrong);
- a template contains a typed number (every number must come from the results tables);
- a template uses a placeholder that has no value.
"""
import re
import sys

import pandas as pd

from config import (
    DOCS_DIR, FAR_FEWER_SHARE, LOGO_URL, MIN_PLAYERS_IN_FRAME, MOST_OF_THE_HOW_PART, MOSTLY_BEFORE_THE_FINAL_THIRD,
    N_ANGLE_GROUPS, N_DISTANCE_GROUPS, N_RANDOM_SETS, RESULTS_DIR, ROOT, SOME_OF_THE_OTHERS, SUPPORTED_SHARE, TEAM,
    TEMPLATES_DIR,
)

# Each template, and the file written from it.
OUTPUTS = {
    "readme.template.md": ROOT / "README.md",
    # The full method and every result, so that the README can stay short (D65).
    "details.template.md": DOCS_DIR / "details.md",
    "summary_en.template.md": DOCS_DIR / "summary_en.md",
    "summary_ja.template.md": DOCS_DIR / "summary_ja.md",
}
PLACEHOLDER = re.compile(r"\{\{(\w+)\}\}")
# Names and units that contain digits but are not results, so they may be typed in a template.
TYPED_TERMS_ALLOWED = ["2015/16", "Ligue 1", "juventus-defence-2015-16", "per 100 ", "100 回あたり"]
# Japanese names for the teams that the Japanese summary may name. Any other team keeps StatsBomb's name.
JAPANESE_NAMES = {"Napoli": "ナポリ"}
# The parts of the second question that are judged (PLAN.md section 6b). The check is not a test of its own.
JUDGED_PARTS = ["where", "how", "defenders in the way"]
# The parts of the third question that are judged (PLAN.md section 6c).
HOW_KINDS_JUDGED_PARTS = ["header", "pressure", "last pass"]
# The kinds of last pass with a coefficient. The sixth, any other pass, is the one they are compared with.
LAST_PASS_KINDS = ["corner", "another set piece", "cross", "through ball", "no pass"]
# The fourth question (PLAN.md section 6d): the three parts of the gap in shots, and the two values that are judged.
# The possession part is shown, not judged (D42).
ENTRIES_PARTS = ["possession part", "entry part", "shots-per-entry part"]
ENTRIES_JUDGED_PARTS = ["entries", "shots per entry"]
# The xG check (PLAN.md section 6e): the name of each xG in its tables (src/03e_own_xg.py).
LEAGUE_SHARE_XG = "the league's share of goals, for every shot"
STATSBOMB_XG = "StatsBomb's xG"
MY_XG = "my xG"
CHECK_XG = "my xG with the goalkeeper's position (check)"
# Its one new test, with my xG (PLAN.md section 8). The rows with StatsBomb's xG are the results of section 6, the
# rows of the check are not tests of their own, and the weakest chances are judged by their rank, not at 5%.
OWN_XG_TESTS = ["goals about what xG predicted"]
# The goalkeeper question (PLAN.md section 6f): the name of each model of the shots on target in its tables
# (src/03f_post_shot.py), and its one test, the goalkeeper part with the post-shot xG (PLAN.md section 8).
ALONE_ON_TARGET = "my xG alone, fitted on the shots on target"
POST_SHOT_XG = "post-shot xG"
POST_SHOT_CHECK = "post-shot xG with the goalkeeper's position (check)"
POST_SHOT_TESTS = ["goalkeeper part"]
# The question on three more leagues (PLAN.md section 6g): the three judged parts, in the order of the split.
LEAGUE_PARTS = ["fewer shots", "weaker chances", "fewer goals than xG"]
NUMBER_WORDS = {0: "none", 1: "one", 2: "two", 3: "three", 4: "four", 5: "five"}


def main() -> int:
    table = read("team_metrics.csv").set_index("team")
    tests = read("hypothesis_tests.csv")
    replays = read("replay_distribution.csv")
    checks = read("data_checks.csv")
    manifest = read("data_manifest.csv")
    where_how_teams = read("where_how_teams.csv").set_index("team")
    where_how_tests = read("where_how_tests.csv")
    where_how_distances = read("where_how_distances.csv")
    how_kinds_teams = read("how_kinds_teams.csv").set_index("team")
    how_kinds_tests = read("how_kinds_tests.csv")
    how_kinds_league = read("how_kinds_league.csv").set_index("kind")
    # The fourth question: the rows with all the possessions (the other rows are the check).
    entries_teams = read("entries_teams.csv")
    entries_teams = entries_teams[entries_teams["possessions_counted"] == "all"].set_index("team")
    entries_tests = read("entries_tests.csv")
    entries_league = read("entries_league.csv").set_index("possessions_counted").loc["all"]
    # The xG check: a row for each xG.
    own_xg_tests = read("own_xg_tests.csv")
    own_xg_teams = read("own_xg_teams.csv")
    own_xg_league = read("own_xg_league.csv").set_index("xg")
    # The goalkeeper question: a row for each model of the shots on target.
    post_shot_tests = read("post_shot_tests.csv")
    post_shot_teams = read("post_shot_teams.csv")
    post_shot_league = read("post_shot_league.csv").set_index("model")
    post_shot_keepers = read("post_shot_goalkeepers.csv")
    # The question on three more leagues.
    leagues_tests = read("leagues_tests.csv")
    leagues_league = read("leagues_league.csv").set_index("league")
    leagues_teams = read("leagues_teams.csv")

    check_results(table, tests, checks)
    check_where_how(where_how_tests)
    check_shot_distance(where_how_tests, where_how_distances)
    check_how_kinds(how_kinds_teams, how_kinds_tests, how_kinds_league)
    check_entries(entries_teams, entries_tests, table)
    check_own_xg(own_xg_tests, own_xg_teams, own_xg_league, table)
    check_post_shot(post_shot_tests, post_shot_teams, post_shot_league, post_shot_keepers, own_xg_teams)
    check_later_tests(where_how_tests, how_kinds_tests, entries_tests, own_xg_tests, post_shot_tests)
    check_leagues(leagues_tests, tests, leagues_league, leagues_teams)
    values = values_for_text(table, tests, replays, checks, manifest)
    values.update(where_how_values(where_how_teams, where_how_tests))
    values.update(shot_distance_values(where_how_tests, where_how_distances))
    values.update(how_kinds_values(how_kinds_teams, how_kinds_tests, how_kinds_league))
    values.update(entries_values(entries_teams, entries_tests, entries_league, table))
    values.update(own_xg_values(own_xg_tests, own_xg_teams, own_xg_league, table))
    values.update(post_shot_values(post_shot_tests, post_shot_teams, post_shot_league, post_shot_keepers))
    values.update(later_tests_values())
    values.update(leagues_values(leagues_tests))

    # Fill every template first, and write the files only if all of them are fine.
    texts = {}
    for name, out in OUTPUTS.items():
        template = (TEMPLATES_DIR / name).read_text(encoding="utf-8")
        typed = typed_numbers(template)
        if typed:
            sys.exit(f"templates/{name} has typed numbers. Use a placeholder instead:\n  " + "\n  ".join(typed))
        texts[out] = header(name) + fill(template, values, name)
    for out, text in texts.items():
        out.parent.mkdir(parents=True, exist_ok=True)
        out.write_text(text, encoding="utf-8", newline="\n")
        print(f"Written: {out.relative_to(ROOT).as_posix()}")
    return 0


def check_results(table: pd.DataFrame, tests: pd.DataFrame, checks: pd.DataFrame) -> None:
    """Stop if a result is not the one that the text in templates/ was written for."""
    if not checks["passed"].all():
        sys.exit("A data check failed (results/data_checks.csv). The text is not written about data that failed.")
    expect(tests, "fewest chances", "not supported")
    expect(tests, "weakest chances", "supported")
    expect(tests, "goals about what xG predicted", "not far fewer")
    expect(tests, "goals about what xG predicted (check with penalties)", "not far fewer")
    expect(tests, "possession", "possession explains part")

    # Facts that the text states in words, beyond the results of the tests.
    juve = table.loc[TEAM]
    goals_all = all_goals_conceded(table)
    fewest = table.loc[fewest_shots_team(table)]
    possessions_per_match = table["opponent_possessions"] / table["matches"]
    facts = {
        "Juventus conceded the fewest goals, with no tie": goals_all[TEAM] < goals_all.drop(TEAM).min(),
        "Juventus allowed almost the fewest shots (2nd)": juve["rank_shots_conceded_per_match"] == 2,
        "the team with the fewest shots allowed better chances": fewest["xg_per_shot_conceded"] > juve["xg_per_shot_conceded"],
        "Juventus had the lowest xG conceded per match": juve["rank_xg_conceded_per_match"] == 1,
        "Juventus conceded fewer goals than xG": juve["goals_minus_xg"] < 0,
        # Both summaries also say this in words (D40, D52).
        "the team with the fewest shots faced almost as many as Juventus (under 0.5 a match apart)": (
            abs(fewest["shots_conceded_per_match"] - juve["shots_conceded_per_match"]) < 0.5
        ),
        # The Japanese summary also says these in words (D40).
        "counted per 100 opponent possessions, Juventus drops to a lower place on shots": (
            juve["rank_shots_conceded_per_100_possessions"] > juve["rank_shots_conceded_per_match"]
        ),
        "Juventus had the lowest xG conceded per 100 opponent possessions too": (
            juve["rank_xg_conceded_per_100_possessions"] == 1
        ),
        "Juventus's opponents had the ball fewer times a match than the league average": (
            possessions_per_match[TEAM] < table["opponent_possessions"].sum() / table["matches"].sum()
        ),
    }
    for fact, holds in facts.items():
        if not holds:
            sys.exit(f"The text in templates/ says: {fact}. The results no longer show this. Rewrite the text.")


def check_where_how(tests: pd.DataFrame) -> None:
    """Stop if a result of the second question (PLAN.md section 6b) is not the one that the text was written for."""
    expect(tests, "where", "supported")
    expect(tests, "how", "supported")
    expect(tests, "defenders in the way", "not supported")
    expect(tests, "defenders in the way (check)", "not supported")
    expect(tests, "my expectation", "met")
    part = tests.set_index("part")
    facts = {
        "the shots against Juventus came from worse places than the league's": part.loc["where", "value"] < 0,
        "from the same places, they were less likely to go in": part.loc["how", "value"] < 0,
        "the where part of Juventus was the lowest of the teams": part.loc["where", "rank_of_20"] == 1,
        "the how part of Juventus was the lowest of the teams": part.loc["how", "rank_of_20"] == 1,
        "Juventus did not have more defenders in the way than usual": part.loc["defenders in the way", "value"] <= 0,
        "the check gave the same judgement": "the same judgement" in part.loc["defenders in the way (check)", "result"],
        "the nearest defender was closer than usual": part.loc["nearest defender", "value"] < 0,
        # Both summaries and the README's short answer say "half" each (D40, D52).
        "the where part and the how part are each about half of the gap (40% to 60%)": all(
            0.4 <= part.loc[name, "value"] / part.loc["gap", "value"] <= 0.6 for name in ("where", "how")
        ),
    }
    for fact, holds in facts.items():
        if not holds:
            sys.exit(f"The text in templates/ says: {fact}. The results no longer show this. Rewrite the text.")


def check_shot_distance(tests: pd.DataFrame, distances: pd.DataFrame) -> None:
    """Stop if a fact about how far from the goal the shots were taken (chart 8, D53; shown, not judged) is no
    longer true."""
    part = tests.set_index("part")
    each_share = 1 / len(distances)
    facts = {
        "on average, the shots against Juventus were taken farther from the goal than the league's":
            part.loc["shot distance", "value"] > part.loc["league shot distance", "value"],
        "they were the farthest of the teams": part.loc["shot distance", "rank_of_20"] == 1,
        # Ties at the edge of a group can move a few shots: up to 0.05 percentage points is still the same share.
        "each ring holds the same share of the league's shots": (
            (distances["league_share"] - each_share).abs().max() <= 0.0005
        ),
        "only a small share of them came from the nearest ring (less than the league's)":
            distances["team_share"].iloc[0] < each_share,
        "more of them came from the farthest ring than the league's share":
            distances["team_share"].iloc[-1] > each_share,
    }
    for fact, holds in facts.items():
        if not holds:
            sys.exit(f"The text in templates/ says: {fact}. The results no longer show this. Rewrite the text.")


def check_how_kinds(teams: pd.DataFrame, tests: pd.DataFrame, league: pd.DataFrame) -> None:
    """Stop if a result of the third question (PLAN.md section 6c) is not the one that the text was written for."""
    for name in HOW_KINDS_JUDGED_PARTS:
        expect(tests, name, "not supported")
        expect(tests, f"{name} (check)", "not supported")
    expect(tests, "my expectation", "not met")
    part = tests.set_index("part")
    juve = teams.loc[TEAM]
    how = part.loc["how", "value"]
    coefficient = league["coefficient"]
    passes = {kind: coefficient[f"last pass: {kind}"] for kind in LAST_PASS_KINDS}
    pieces = last_pass_pieces(juve, league)
    facts = {
        "each of the three parts is judged by a rule fixed in advance": all(
            part.loc[name, "rule"].startswith("supported if") for name in HOW_KINDS_JUDGED_PARTS
        ),
        "the check gave the same judgements": all(
            "the same judgement" in part.loc[f"{name} (check)", "result"] for name in HOW_KINDS_JUDGED_PARTS
        ),
        "a header is worth less than another shot from the same zone": coefficient["header"] < 0,
        "a shot under pressure is worth less, but by less than a header": (
            coefficient["header"] < coefficient["under pressure"] < 0
        ),
        "Juventus's opponents had headers less often than the league from the same places": juve["extra_header"] < 0,
        "they were under pressure less often than the league from the same places": juve["extra_under_pressure"] < 0,
        "the header part and the pressure part are close to zero (under a tenth of the how part)": all(
            abs(part.loc[name, "value"]) < abs(how) / 10 for name in ("header", "pressure")
        ),
        "the last-pass part of Juventus was the lowest of the teams": part.loc["last pass", "rank_of_20"] == 1,
        "the through ball is the kind of last pass that is worth the most": (
            max(passes, key=passes.get) == "through ball" and passes["through ball"] > 0
        ),
        "Juventus's opponents had fewer shots after a through ball than the league from the same places": (
            juve["extra_last_pass_through_ball"] < 0
        ),
        "most of the last-pass part comes from the through ball": pieces["through ball"] / sum(pieces.values()) > 0.5,
        "the how part and the rest are below zero, and the rest is the smaller of the two": (
            how < part.loc["rest", "value"] < 0
        ),
        "the rest of Juventus was the lowest of the teams": part.loc["rest", "rank_of_20"] == 1,
        "the three parts explain less than half of the how part, and not less than nothing": (
            0 <= part.loc["my expectation", "value"] < 0.5
        ),
        "league-wide, pressure lowers the xG of headers more than that of other shots": (
            league.loc["header x under pressure", "check_coefficient"] < 0
        ),
    }
    for fact, holds in facts.items():
        if not holds:
            sys.exit(f"The text in templates/ says: {fact}. The results no longer show this. Rewrite the text.")


def last_pass_pieces(juve: pd.Series, league: pd.DataFrame) -> dict[str, float]:
    """Each kind of last pass: its coefficient x how much more often Juventus's opponents had it than the league
    from the same places. Together they make the last-pass part. The tables are rounded to 4 decimals, so the
    pieces are only close; they are used to check the words "most of it", and are not shown."""
    return {
        kind: league.loc[f"last pass: {kind}", "coefficient"] * juve["extra_last_pass_" + kind.replace(" ", "_")]
        for kind in LAST_PASS_KINDS
    }


def check_entries(teams: pd.DataFrame, tests: pd.DataFrame, table: pd.DataFrame) -> None:
    """Stop if a result of the fourth question (PLAN.md section 6d) is not the one that the text was written for."""
    for name in ENTRIES_JUDGED_PARTS:
        expect(tests, name, "supported")
        expect(tests, f"{name} (check)", "supported")
    expect(tests, "my expectation", "not met")
    part = tests.set_index("part")
    juve = teams.loc[TEAM]
    gap = part.loc["gap", "value"]
    parts = [part.loc[name, "value"] for name in ENTRIES_PARTS]
    fewest = teams.loc[fewest_shots_team(table)]
    lower = lower_share_of_entries(teams)

    def shown(value: float) -> float:
        """A number of shots as the text shows it, with one decimal."""
        return float(f"{abs(value):.1f}")

    facts = {
        "the check gave the same judgements": all(
            "the same judgement" in part.loc[f"{name} (check)", "result"] for name in ENTRIES_JUDGED_PARTS
        ),
        "Juventus was lower than the league at each of the three steps": all(value < 0 for value in parts),
        # The tables have 4 decimals, so the sums are only equal up to their rounding.
        "the three parts add up to the gap, and the league's value plus the gap is Juventus's": (
            abs(sum(parts) - gap) <= 0.0002
            and abs(part.loc["league", "value"] + gap - juve["shots_per_team_match"]) <= 0.00015
        ),
        # A reader can add up the numbers that the text shows.
        "with one decimal, the league's value minus Juventus's is the gap, and so is the sum of the three parts": (
            abs(shown(part.loc["league", "value"]) - shown(juve["shots_per_team_match"]) - shown(gap)) < 1e-9
            and abs(sum(shown(value) for value in parts) - shown(gap)) < 1e-9
        ),
        "the shares of the gap, as shown, add up to 100%": sum(int(f"{value / gap:.0%}"[:-1]) for value in parts) == 100,
        "Juventus's opponents had the fewest possessions per match": juve["rank_possessions_per_team_match"] == 1,
        "possession explains only part (under half) of the gap": parts[0] / gap < 0.5,
        "no random set had a share of entries as low as Juventus's": part.loc["entries", "share_of_random_sets"] == 0,
        "the teams named as lower are all the teams ranked above Juventus, and there is at least one": (
            1 <= len(lower) == part.loc["entries", "rank_of_20"] - 1
        ),
        "none of Juventus's three parts is most (two thirds or more) of the gap": all(
            value / gap < MOSTLY_BEFORE_THE_FINAL_THIRD for value in parts
        ),
        "the team with the fewest shots had the lowest share of entries": (
            teams["share_of_entries"].idxmin() == fewest.name
        ),
        "that team's entry part is most (two thirds or more) of its gap": (
            fewest["entry_part"] / fewest["gap"] >= MOSTLY_BEFORE_THE_FINAL_THIRD
        ),
    }
    for fact, holds in facts.items():
        if not holds:
            sys.exit(f"The text in templates/ says: {fact}. The results no longer show this. Rewrite the text.")


def check_own_xg(tests: pd.DataFrame, teams: pd.DataFrame, league: pd.DataFrame, table: pd.DataFrame) -> None:
    """Stop if a result of the xG check (PLAN.md section 6e) is not the one that the text was written for."""
    for xg in [STATSBOMB_XG, MY_XG, CHECK_XG]:
        expect(tests, "weakest chances", "supported", xg)
    expect(tests, "goals about what xG predicted", "not far fewer", STATSBOMB_XG)
    expect(tests, "goals about what xG predicted", "far fewer", MY_XG)
    expect(tests, "goals about what xG predicted", "not far fewer", CHECK_XG)
    expect(tests, "my expectation", "not met")
    replay = tests[tests["part"] == "goals about what xG predicted"].set_index("xg")
    share = replay["share_of_replays_at_or_below"]
    exact = replay["exact_chance_at_or_below"]
    expectation = tests[tests["part"] == "my expectation"].iloc[0]
    log_loss = league["log_loss"]
    xg_sum = league["xg_sum"]
    goals = league.loc[MY_XG, "goals"]
    juve = teams[teams["team"] == TEAM].set_index("xg")
    further = further_below_own_xg(teams)

    def shown(value: float) -> float:
        """A share as the text shows it: a percent with one decimal."""
        return float(f"{100 * value:.1f}")

    facts = {
        # "Far fewer, but only just".
        "the replays with my xG are under the line, but by less than a tenth of it": (
            0.9 * FAR_FEWER_SHARE <= share[MY_XG] < FAR_FEWER_SHARE
        ),
        "the exact chance that these replays estimate is on or over the line": exact[MY_XG] >= FAR_FEWER_SHARE,
        "as the text shows them, the replays are under the line and the exact chance is on or over it": (
            shown(share[MY_XG]) < 100 * FAR_FEWER_SHARE <= shown(exact[MY_XG])
        ),
        "in the check, the exact chance is also on or over the line": exact[CHECK_XG] >= FAR_FEWER_SHARE,
        "with the exact chances, my expectation would have been met (shown, not judged)": (
            ": met (shown, not judged)" in expectation["note"]
        ),
        # How well my xG predicts the league's goals, and what it adds up to.
        "my xG predicts a little less well than StatsBomb's: a higher log loss, but by under a tenth of the way "
        "from StatsBomb's to that of the league's share for every shot": (
            log_loss[STATSBOMB_XG] < log_loss[MY_XG]
            and log_loss[MY_XG] - log_loss[STATSBOMB_XG] < (log_loss[LEAGUE_SHARE_XG] - log_loss[STATSBOMB_XG]) / 10
        ),
        "and a lower AUC": league.loc[MY_XG, "auc"] < league.loc[STATSBOMB_XG, "auc"],
        "every xG is for the same shots and goals": league["shots"].nunique() == 1 and league["goals"].nunique() == 1,
        "my xG adds up to about the goals (within 1% of them)": abs(xg_sum[MY_XG] - goals) < 0.01 * goals,
        "for the same shots, my xG is a little higher than StatsBomb's (by under a tenth), which adds up to fewer "
        "than the goals": xg_sum[STATSBOMB_XG] < goals and xg_sum[STATSBOMB_XG] < xg_sum[MY_XG] < 1.1 * xg_sum[STATSBOMB_XG],
        # Juventus.
        "for Juventus, the goalkeeper's position lowers my xG, and StatsBomb's xG is lower still": (
            table.loc[TEAM, "xg_conceded"] < juve.loc[CHECK_XG, "xg_conceded"] < juve.loc[MY_XG, "xg_conceded"]
        ),
        "Juventus conceded fewer goals than my xG": juve.loc[MY_XG, "goals_minus_xg"] < 0,
        "the teams named as further below my xG are all the teams ranked above Juventus, and there is at least one": (
            1 <= len(further) == juve.loc[MY_XG, "rank_goals_minus_xg"] - 1
        ),
    }
    for fact, holds in facts.items():
        if not holds:
            sys.exit(f"The text in templates/ says: {fact}. The results no longer show this. Rewrite the text.")


def check_post_shot(tests: pd.DataFrame, teams: pd.DataFrame, league: pd.DataFrame, keepers: pd.DataFrame,
                    own_teams: pd.DataFrame) -> None:
    """Stop if a result of the goalkeeper question (PLAN.md section 6f) is not the one that the text was written for."""
    judged = tests[tests["part"] == "goalkeeper part"].set_index("model")
    for model in (POST_SHOT_XG, POST_SHOT_CHECK):
        result = judged.loc[model, "result"]
        if not result.startswith("not supported"):
            sys.exit(f"The text in templates/ was written for a goalkeeper part that is not supported with {model}, "
                     f"but the result is now '{result}'. Rewrite the text.")
    expectation = tests.loc[tests["part"] == "my expectation", "result"].item()
    if not expectation.startswith("not met"):
        sys.exit(f"The text in templates/ was written for my expectation of the goalkeeper question not being met, "
                 f"but the result is now '{expectation}'. Rewrite the text.")
    juve = teams[teams["team"] == TEAM].set_index("model")
    main, check = juve.loc[POST_SHOT_XG], juve.loc[POST_SHOT_CHECK]
    mine = own_teams[(own_teams["team"] == TEAM) & (own_teams["xg"] == MY_XG)].iloc[0]
    faced = keepers[keepers["model"] == POST_SHOT_XG].reset_index(drop=True)
    gap = main["goals_minus_my_xg"]

    def two_decimals(value: float) -> float:
        return float(f"{value:.2f}")

    facts = {
        # The parts, as the section and chart 9 show them.
        "both parts of Juventus are below zero, with the post-shot xG and in the check": (
            max(main["shots_part"], main["goalkeeper_part"], check["shots_part"], check["goalkeeper_part"]) < 0
        ),
        "my xG and the goals are those of the xG check, with the post-shot xG and in the check": all(
            abs(row["my_xg_conceded"] - mine["xg_conceded"]) < 0.00015
            and row["goals_conceded_from_shots"] == mine["goals_conceded_from_shots"]
            for row in (main, check)
        ),
        "the two parts add up to the goals minus my xG": abs(main["shots_part"] + main["goalkeeper_part"] - gap) < 0.00025,
        "with two decimals, as the text shows them, my xG and the two parts lead to the goals": abs(
            two_decimals(main["my_xg_conceded"]) + two_decimals(main["shots_part"]) + two_decimals(main["goalkeeper_part"])
            - main["goals_conceded_from_shots"]
        ) < 1e-9,
        "the two parts are of about the same size (each 40% to 60% of the gap)": (
            0.4 <= main["shots_part"] / gap <= 0.6 and 0.4 <= main["goalkeeper_part"] / gap <= 0.6
        ),
        "as the text shows them, the two shares of the gap add up to 100%": (
            int(f"{main['shots_part'] / gap:.0%}".rstrip("%")) + int(f"{main['goalkeeper_part'] / gap:.0%}".rstrip("%"))
            == 100
        ),
        "the ranks in the tests are those of the teams": (
            judged.loc[POST_SHOT_XG, "rank_of_20"] == main["rank_goalkeeper_part"]
            and judged.loc[POST_SHOT_CHECK, "rank_of_20"] == check["rank_goalkeeper_part"]
        ),
        # How well the post-shot xG predicts the league's shots on target.
        "the post-shot xG predicts the shots on target better than my xG alone fitted on them: a lower log loss and "
        "a higher AUC": (
            league.loc[POST_SHOT_XG, "log_loss"] < league.loc[ALONE_ON_TARGET, "log_loss"]
            and league.loc[POST_SHOT_XG, "auc"] > league.loc[ALONE_ON_TARGET, "auc"]
        ),
        "every model is for the same shots on target and goals": (
            league["shots_on_target"].nunique() == 1 and league["goals"].nunique() == 1
        ),
        # The judgement: not under the line, by the replays and by the exact chance, so no "only just".
        "the replays and the exact chance are on or over the line, with the post-shot xG and in the check": all(
            judged.loc[model, column] >= FAR_FEWER_SHARE
            for model in (POST_SHOT_XG, POST_SHOT_CHECK)
            for column in ("share_of_replays_at_or_below", "exact_chance_at_or_below")
        ),
        "with the post-shot xG, the replays and the exact chance give the same most goals still far fewer, and it is "
        "below the goals conceded": (
            judged.loc[POST_SHOT_XG, "most_goals_far_fewer"] == judged.loc[POST_SHOT_XG, "most_goals_far_fewer_exact"]
            < main["goals_conceded_from_shots"]
        ),
        # The goalkeepers: the first faced the most shots on target, and the other faced the rest.
        "two goalkeepers named in the frames faced all of Juventus's shots on target, let in all its goals and add up "
        "to its post-shot xG": (
            len(faced) == 2
            and faced.loc[0, "shots_on_target_faced"] > faced.loc[1, "shots_on_target_faced"]
            and "no goalkeeper in the frame" not in set(faced["goalkeeper"])
            and faced["shots_on_target_faced"].sum() == main["shots_on_target_conceded"]
            and faced["goals_conceded"].sum() == main["goals_conceded_from_shots"]
            and abs(faced["post_shot_xg_faced"].sum() - main["post_shot_xg_conceded"]) < 0.00015
        ),
    }
    for fact, holds in facts.items():
        if not holds:
            sys.exit(f"The text in templates/ says: {fact}. The results no longer show this. Rewrite the text.")


def check_later_tests(where_how_tests: pd.DataFrame, how_kinds_tests: pd.DataFrame, entries_tests: pd.DataFrame,
                      own_xg_tests: pd.DataFrame, post_shot_tests: pd.DataFrame) -> None:
    """Stop if the limitation on the later tests (PLAN.md section 8) no longer describes the results. They are the
    tests of the second to fourth questions, the replay with my xG and the goalkeeper part; the positive results are
    where, how, the share of entries, the shots per entry and the far fewer goals than my xG; and only the first
    three would pass a stricter rule that allows for all these tests."""
    judged = pd.concat([
        where_how_tests[where_how_tests["part"].isin(JUDGED_PARTS)],
        how_kinds_tests[how_kinds_tests["part"].isin(HOW_KINDS_JUDGED_PARTS)],
        entries_tests[entries_tests["part"].isin(ENTRIES_JUDGED_PARTS)],
    ])
    replays = own_xg_tests[own_xg_tests["part"].isin(OWN_XG_TESTS) & (own_xg_tests["xg"] == MY_XG)]
    keepers = post_shot_tests[post_shot_tests["part"].isin(POST_SHOT_TESTS) & (post_shot_tests["model"] == POST_SHOT_XG)]
    # The share that each test is judged on: of the random sets, or of the replays.
    judged = pd.concat([
        judged.assign(share=judged["share_of_random_sets"]),
        replays.assign(share=replays["share_of_replays_at_or_below"]),
        keepers.assign(share=keepers["share_of_replays_at_or_below"]),
    ])
    positive = judged[judged["result"].str.startswith(("supported", "far fewer"))]
    passes_stricter_rule = positive["share"] < SUPPORTED_SHARE / n_later_tests()
    facts = {
        "each judged part is one test, and so are the replay with my xG and the goalkeeper part": (
            len(judged) == n_later_tests()
        ),
        "the replay is judged at the same share as the other tests": FAR_FEWER_SHARE == SUPPORTED_SHARE,
        "the positive results are where, how, the share of entries, the shots per entry and the far fewer goals "
        "than my xG": (
            set(positive["part"]) == {"where", "how", "entries", "shots per entry", "goals about what xG predicted"}
        ),
        "only where, how and the share of entries would pass the stricter rule": (
            set(positive.loc[passes_stricter_rule, "part"]) == {"where", "how", "entries"}
        ),
    }
    for fact, holds in facts.items():
        if not holds:
            sys.exit(f"The text in templates/ says: {fact}. The results no longer show this. Rewrite the text.")


def league_judgements(tests: pd.DataFrame) -> pd.DataFrame:
    """One row for each best defence: its league, its gap, and for each judged part its value, the share it is
    judged on and whether it is supported; its label; and the label with the stricter line of section 6g."""
    line = float(tests.loc[tests["part"] == "5% / 15", "value"].item())
    rows = []
    for (league, team), own in tests.dropna(subset=["team"]).groupby(["league", "team"], sort=False):
        own = own.set_index("part")
        row = {"league": league, "team": team, "gap": float(own.loc["gap", "part_of_gap"]),
               "same_way": own.loc["the same way as Juventus", "result"].startswith("yes")}
        for part in LEAGUE_PARTS:
            share = own.loc[part, "share_of_random_sets"]
            share = own.loc[part, "share_of_replays_at_or_below"] if pd.isna(share) else share
            row.update({f"{part} value": float(own.loc[part, "part_of_gap"]), f"{part} share": float(share),
                        f"{part} supported": own.loc[part, "result"] == "supported",
                        f"{part} strict": float(share) < line})
        row["same_way_strict"] = (row["fewer shots strict"] and row["weaker chances strict"]
                                  and not row["fewer goals than xG strict"])
        rows.append(row)
    return pd.DataFrame(rows)


def check_leagues(tests: pd.DataFrame, first_tests: pd.DataFrame, league: pd.DataFrame, teams: pd.DataFrame) -> None:
    """Stop if a result of the question on three more leagues (PLAN.md section 6g) is not the one that the text
    was written for."""
    five = league_judgements(tests)
    juve = five.iloc[0]
    checks = tests[tests["part"] == "fewer goals than xG (check)"]
    expectation = tests.loc[tests["part"] == "my expectation", "result"].item()
    n_ligue_1 = int((teams["league"] == "Ligue 1").sum())
    facts = {
        "Juventus comes first, and conceded few goals in the same way as itself": (
            juve["team"] == TEAM and bool(juve["same_way"])
        ),
        # The first question asked for the fewest shots and said "not supported"; this one asks whether the shots
        # were fewer than chance can explain. The README explains the difference.
        "Juventus's fewer-shots part is supported here, although the fewest shots were not supported in the first "
        "question": bool(juve["fewer shots supported"]) and first_tests.loc[
            first_tests["part"].str.startswith("fewest"), "result"].item().startswith("not supported"),
        "my expectation is met": expectation.startswith("met"),
        "the check gives the same judgement for every team": bool(checks["note"].str.startswith("the same").all()),
        "the exact chances change no judgement": not tests["note"].fillna("").str.contains("if the exact").any(),
        "every part of every team is below its league": bool(
            (five[[f"{part} value" for part in LEAGUE_PARTS]] < 0).all().all()),
        "some label changes with the stricter line": bool((five["same_way"] != five["same_way_strict"]).any()),
        "the other teams that conceded few goals in the same way are each from a different league": (
            five.iloc[1:].loc[lambda f: f["same_way"], "league"].is_unique),
        # The limitations give these as examples.
        "La Liga had fewer shots per match than Serie A, but a higher xG per shot": (
            league.loc["La Liga", "shots_per_team_match"] < league.loc["Serie A", "shots_per_team_match"]
            and league.loc["La Liga", "xg_per_shot"] > league.loc["Serie A", "xg_per_shot"]),
        "Ligue 1 has matches missing, one of them Paris Saint-Germain's": (
            # Each of the n teams plays the n - 1 others at home and away.
            league.loc["Ligue 1", "matches"] < n_ligue_1 * (n_ligue_1 - 1)
            and teams.loc[teams["team"] == "Paris Saint-Germain", "matches"].item() < 2 * (n_ligue_1 - 1)),
    }
    for fact, holds in facts.items():
        if not holds:
            sys.exit(f"The text in templates/ says: {fact}. The results no longer show this. Rewrite the text.")


def leagues_values(tests: pd.DataFrame) -> dict[str, str]:
    """The values of the question on three more leagues (PLAN.md section 6g), already written as text."""
    five = league_judgements(tests)
    others = five.iloc[1:]
    same = others.loc[others["same_way"], "team"].tolist()
    line = float(tests.loc[tests["part"] == "5% / 15", "value"].item())

    # Why each other team is not the same way, one sentence for each part that differs.
    why_not = []
    for _, row in others[~others["same_way"]].iterrows():
        if not row["fewer shots supported"]:
            why_not.append(f"{row['team']} did not face fewer shots than chance can explain.")
        if not row["weaker chances supported"]:
            why_not.append(f"{row['team']}'s chances were not weaker than chance can explain.")
        if row["fewer goals than xG supported"]:
            too = "faced fewer shots and weaker chances too, but " if (
                row["fewer shots supported"] and row["weaker chances supported"]) else ""
            why_not.append(f"{row['team']} {too}also conceded far fewer goals than its xG.")
    # A league where two teams conceded the fewest goals.
    tied = [names for _, names in five.groupby("league", sort=False)["team"] if len(names) > 1]
    tied_text = " ".join(
        f"In the {five.loc[five['team'] == names.iloc[0], 'league'].item()}, {and_list(names.tolist())} conceded "
        "the same number of goals, so both are judged." for names in tied)
    flips = five[five["same_way"] != five["same_way_strict"]]
    n_strict = int(five.iloc[1:]["same_way_strict"].sum())

    def cell(row: pd.Series, part: str) -> str:
        value = f"{row[f'{part} value']:.2f}".replace("-", "−")
        said = "supported" if row[f"{part} supported"] else "within chance"
        return f"{value} · {said} ({row[f'{part} share']:.2%})"

    lines = ["| Best defence | League | Gap | Fewer shots | Weaker chances | Fewer goals than xG | Same way? |",
             "|---|---|--:|---|---|---|---|"]
    for _, row in five.iterrows():
        gap = f"{row['gap']:.2f}".replace("-", "−")
        lines.append(f"| {row['team']} | {row['league']} | {gap} | "
                     + " | ".join(cell(row, part) for part in LEAGUE_PARTS)
                     + f" | {'yes' if row['same_way'] else 'no'} |")
    return {
        "n_other_best": NUMBER_WORDS[len(others)],
        "n_same_way": NUMBER_WORDS[len(same)],
        "same_way_teams": and_list(same),
        "not_same_way_text": " ".join(why_not),
        "tied_best_text": tied_text,
        "leagues_table": "\n".join(lines),
        "n_league_tests": str(len(five) * len(LEAGUE_PARTS)),
        "league_strict_pct": f"{line:.2%}",
        "league_flips_text": and_list([f"{row['team']} would become {'yes' if row['same_way_strict'] else 'no'}"
                                       for _, row in flips.iterrows()]),
        "n_same_way_strict": NUMBER_WORDS[n_strict],
        "n_same_way_cap": NUMBER_WORDS[len(same)].capitalize(),
        "n_label_flips": NUMBER_WORDS[len(flips)],
        "some_low": NUMBER_WORDS[SOME_OF_THE_OTHERS[0]],
        "some_high": NUMBER_WORDS[SOME_OF_THE_OTHERS[1]],
    }


def expect(tests: pd.DataFrame, part: str, start: str, xg: str | None = None) -> None:
    """Stop if the result of a part of the hypothesis does not start as the text expects. The tables of the xG
    check have a row for each xG: xg says which one."""
    rows = tests[tests["part"] == part]
    if xg is not None:
        rows = rows[rows["xg"] == xg]
        part = f"{part}' with '{xg}"
    results = rows["result"].unique()
    if len(results) != 1 or not results[0].startswith(start):
        sys.exit(
            f"The text in templates/ was written for a result that starts with '{start}' in '{part}', "
            f"but the result is now {list(results)}. Rewrite the text."
        )


def values_for_text(table, tests, replays, checks, manifest) -> dict[str, str]:
    """Every value that a template can use, already written as text."""
    juve = table.loc[TEAM]
    goals_all = all_goals_conceded(table)
    second = goals_all.drop(TEAM).idxmin()
    fewest = fewest_shots_team(table)
    shots_gap = int(juve["shots_conceded"] - table.loc[fewest, "shots_conceded"])
    replay_share = tests.drop_duplicates("part").set_index("part")["share_of_replays_at_or_below"]
    n_replays = int(replays["replays_without_penalties"].sum())
    shots_per_100_rank = int(juve["rank_shots_conceded_per_100_possessions"])
    xg_per_100_rank = int(juve["rank_xg_conceded_per_100_possessions"])
    return {
        # The league and the season.
        "n_teams": str(len(table)),
        "n_matches": str(int(table["matches"].sum()) // 2),  # every match is counted once for each team
        "matches_per_team": str(int(juve["matches"])),
        # All goals conceded.
        "juve_goals_total": str(int(goals_all[TEAM])),
        "second_goals_team": second,
        "second_goals_team_ja": JAPANESE_NAMES.get(second, second),
        "second_goals_total": str(int(goals_all[second])),
        # How many chances (measure 1).
        "juve_shots_per_match": f"{juve['shots_conceded_per_match']:.1f}",
        "juve_shots_rank": ordinal(int(juve["rank_shots_conceded_per_match"])),
        "juve_shots_rank_n": str(int(juve["rank_shots_conceded_per_match"])),
        "fewest_shots_team": fewest,
        "fewest_shots_team_ja": JAPANESE_NAMES.get(fewest, fewest),
        "fewest_shots_per_match": f"{table.loc[fewest, 'shots_conceded_per_match']:.1f}",
        "shots_gap": str(shots_gap),
        "shots_gap_text": count(shots_gap, "shot"),
        # How good the chances were (measures 2 and 3).
        "juve_xg_per_shot_pct": f"{juve['xg_per_shot_conceded']:.1%}",
        "fewest_shots_xg_per_shot_pct": f"{table.loc[fewest, 'xg_per_shot_conceded']:.1%}",
        "juve_xg_per_match": f"{juve['xg_conceded_per_match']:.2f}",
        # Goals vs. xG, and the replay of the season (measure 4, D17).
        "juve_goals_from_shots": str(int(juve["goals_conceded_from_shots"])),
        "juve_xg": f"{juve['xg_conceded']:.1f}",
        "goals_below_xg": f"{-juve['goals_minus_xg']:.1f}",
        "bigger_gap_count": count(int((table["goals_minus_xg"] < juve["goals_minus_xg"]).sum()), "team"),
        "n_replays": f"{n_replays:,}",
        "n_replays_ja": japanese_count(n_replays),
        "replay_share": f"{replay_share['goals about what xG predicted']:.1%}",
        "replay_one_in_text": one_in_text(replay_share["goals about what xG predicted"]),
        "replay_share_with_penalties": f"{replay_share['goals about what xG predicted (check with penalties)']:.1%}",
        "far_fewer_pct": f"{FAR_FEWER_SHARE:.0%}",
        "far_fewer_max_goals": str(far_fewer_limit(replays)),
        # Possession (measure 5, D19).
        "juve_shots_per_100_rank": ordinal(shots_per_100_rank),
        "juve_shots_per_100_rank_n": str(shots_per_100_rank),
        "juve_xg_per_100_rank": ordinal(xg_per_100_rank),
        "juve_xg_per_100_rank_n": str(xg_per_100_rank),
        # The data checks and the download.
        "n_checks": str(len(checks)),
        "data_checks_table": checks_table(checks),
        "n_files": str(len(manifest)),
        "download_gb": f"{manifest['bytes'].sum() / 1e9:.1f} GB",
        "logo_url": LOGO_URL,
    }


def where_how_values(teams: pd.DataFrame, tests: pd.DataFrame) -> dict[str, str]:
    """The values of the second question (PLAN.md section 6b), already written as text."""
    part = tests.set_index("part")
    juve = teams.loc[TEAM]
    where_part_of_gap = float(part.loc["my expectation", "value"])
    return {
        # From the league's xG per shot to Juventus's, in two steps.
        "league_xg_per_shot_pct": f"{part.loc['league', 'value']:.1%}",
        "juve_place_xg_per_shot_pct": f"{juve['place_xg_per_shot']:.1%}",
        "gap_points": points(part.loc["gap", "value"]),
        "where_points": points(part.loc["where", "value"]),
        "how_points": points(part.loc["how", "value"]),
        "where_part_of_gap": f"{where_part_of_gap:.0%}",
        "how_part_of_gap": f"{1 - where_part_of_gap:.0%}",
        "where_share": f"{part.loc['where', 'share_of_random_sets']:.2%}",
        "how_share": f"{part.loc['how', 'share_of_random_sets']:.2%}",
        "where_how_chance_text": per_1000_text(
            part.loc["where", "share_of_random_sets"], part.loc["how", "share_of_random_sets"]
        ),
        # The defenders in the way, and the nearest defender (shown, not judged).
        "defenders_rank": ordinal(int(part.loc["defenders in the way", "rank_of_20"])),
        "defenders_rank_n": str(int(part.loc["defenders in the way", "rank_of_20"])),
        "defenders_share": f"{part.loc['defenders in the way', 'share_of_random_sets']:.0%}",
        "check_defenders_rank": ordinal(int(part.loc["defenders in the way (check)", "rank_of_20"])),
        "nearest_defender_text": f"{-part.loc['nearest defender', 'value']:.2f} yards closer",
        "nearest_defender_rank": ordinal(int(part.loc["nearest defender", "rank_of_20"])),
        # The rules (config.py).
        "n_zones": str(N_DISTANCE_GROUPS * N_ANGLE_GROUPS),
        "n_distance_groups": str(N_DISTANCE_GROUPS),
        "n_angle_groups": str(N_ANGLE_GROUPS),
        "n_random_sets": f"{N_RANDOM_SETS:,}",
        "n_random_sets_ja": japanese_count(N_RANDOM_SETS),
        "supported_pct": f"{SUPPORTED_SHARE:.0%}",
        "min_players_in_frame": str(MIN_PLAYERS_IN_FRAME),
    }


def shot_distance_values(tests: pd.DataFrame, distances: pd.DataFrame) -> dict[str, str]:
    """How far from the goal the shots were taken (chart 8, D53; shown, not judged), already written as text."""
    part = tests.set_index("part")
    return {
        "juve_shot_distance": f"{part.loc['shot distance', 'value']:.1f}",
        "league_shot_distance": f"{part.loc['league shot distance', 'value']:.1f}",
        "ring_league_share": f"{1 / len(distances):.0%}",
        # The rings, from the nearest to the farthest. The edges are said with "about", so they are rounded.
        "nearest_ring_share": f"{distances['team_share'].iloc[0]:.1%}",
        "nearest_ring_to": f"{distances['distance_to'].iloc[0]:.0f}",
        "farthest_ring_share": f"{distances['team_share'].iloc[-1]:.1%}",
        "farthest_ring_from": f"{distances['distance_from'].iloc[-1]:.0f}",
    }


def how_kinds_values(teams: pd.DataFrame, tests: pd.DataFrame, league: pd.DataFrame) -> dict[str, str]:
    """The values of the third question (PLAN.md section 6c), already written as text."""
    part = tests.set_index("part")
    juve = teams.loc[TEAM]
    return {
        # League-wide: how much a header, or pressure, changes the xG of a shot from the same zone.
        "header_effect_points": points(league.loc["header", "coefficient"]),
        "pressure_effect_points": points(league.loc["under pressure", "coefficient"]),
        # How much less often Juventus's opponents had each kind than the league from the same places.
        "extra_header_points": points(juve["extra_header"]),
        "extra_pressure_points": points(juve["extra_under_pressure"]),
        # The three parts of Juventus, with their sign, as on chart 5, and how they compare.
        "header_part_points": signed_points(part.loc["header", "value"]),
        "pressure_part_points": signed_points(part.loc["pressure", "value"]),
        "last_pass_part_points": signed_points(part.loc["last pass", "value"]),
        "header_rank": ordinal(int(part.loc["header", "rank_of_20"])),
        "pressure_rank": ordinal(int(part.loc["pressure", "rank_of_20"])),
        "header_share": f"{part.loc['header', 'share_of_random_sets']:.0%}",
        "pressure_share": f"{part.loc['pressure', 'share_of_random_sets']:.0%}",
        "last_pass_share": f"{part.loc['last pass', 'share_of_random_sets']:.0%}",
        # The rest, the whole how part, and my expectation (D36).
        "rest_points": f"{abs(100 * part.loc['rest', 'value']):.2f}",
        "how_part_points": f"{abs(100 * part.loc['how', 'value']):.2f}",
        "kinds_share": f"{part.loc['my expectation', 'value']:.0%}",
        "kinds_expected_pct": f"{MOST_OF_THE_HOW_PART:.0%}",
    }


def entries_values(teams: pd.DataFrame, tests: pd.DataFrame, league: pd.Series, table: pd.DataFrame) -> dict[str, str]:
    """The values of the fourth question (PLAN.md section 6d), already written as text."""
    part = tests.set_index("part")
    juve = teams.loc[TEAM]
    gap = part.loc["gap", "value"]
    fewest = teams.loc[fewest_shots_team(table)]

    def shots_fewer(name: str) -> str:
        """A part: how many shots per match fewer than the league it makes (all three are below zero)."""
        return f"{-part.loc[name, 'value']:.1f}"

    def share_of_gap(name: str) -> str:
        return f"{part.loc[name, 'value'] / gap:.0%}"

    def share_of_random_sets(name: str) -> str:
        return f"{part.loc[name, 'share_of_random_sets']:.2%}"

    def rank(name: str) -> str:
        return ordinal(int(part.loc[name, "rank_of_20"]))

    return {
        # From the league's shots per match to Juventus's, in three steps.
        "entries_league_shots": f"{part.loc['league', 'value']:.1f}",
        "entries_juve_shots": f"{juve['shots_per_team_match']:.1f}",
        "entries_gap": f"{-gap:.1f}",
        # The possessions (shown, not judged).
        "juve_possessions_per_match": f"{juve['possessions_per_team_match']:.1f}",
        "league_possessions_per_match": f"{league['possessions_per_team_match']:.1f}",
        "possession_part": shots_fewer("possession part"),
        "possession_part_share": share_of_gap("possession part"),
        # The share of the possessions that reached the final third (the entries).
        "juve_entry_share": f"{juve['share_of_entries']:.1%}",
        "league_entry_share": f"{league['share_of_entries']:.1%}",
        "entries_rank": rank("entries"),
        "lower_entry_teams": and_list(lower_share_of_entries(teams)),
        "entries_share": share_of_random_sets("entries"),
        "entry_part": shots_fewer("entry part"),
        "entry_part_share": share_of_gap("entry part"),
        # The shots per entry.
        "juve_shots_per_entry": f"{juve['shots_per_entry']:.2f}",
        "league_shots_per_entry": f"{league['shots_per_entry']:.2f}",
        "shots_per_entry_rank": rank("shots per entry"),
        "shots_per_entry_share": share_of_random_sets("shots per entry"),
        "shots_per_entry_part": shots_fewer("shots-per-entry part"),
        "shots_per_entry_part_share": share_of_gap("shots-per-entry part"),
        # My expectation (D42).
        "entries_expected_pct": f"{MOSTLY_BEFORE_THE_FINAL_THIRD:.0%}",
        "entries_expectation_share": f"{part.loc['my expectation', 'value']:.0%}",
        # The team with the fewest shots (shown, not judged).
        "fewest_shots_entry_share": f"{fewest['share_of_entries']:.1%}",
        "fewest_shots_entry_part_share": f"{fewest['entry_part'] / fewest['gap']:.0%}",
        # The check: only the possessions that started outside the final third.
        "entries_check_rank": rank("entries (check)"),
        "shots_per_entry_check_rank": rank("shots per entry (check)"),
        "entries_check_share": share_of_random_sets("entries (check)"),
        "shots_per_entry_check_share": share_of_random_sets("shots per entry (check)"),
    }


def own_xg_values(tests: pd.DataFrame, teams: pd.DataFrame, league: pd.DataFrame, table: pd.DataFrame) -> dict[str, str]:
    """The values of the xG check (PLAN.md section 6e), already written as text."""
    weakest = tests[tests["part"] == "weakest chances"].set_index("xg")
    replay = tests[tests["part"] == "goals about what xG predicted"].set_index("xg")
    juve = teams[teams["team"] == TEAM].set_index("xg")
    return {
        # Each team's shots conceded get my xG from a model fitted on the other teams' shots.
        "n_other_teams": str(len(table) - 1),
        # How well each xG predicts the league's goals, and what it adds up to.
        "own_auc_pct": f"{league.loc[MY_XG, 'auc']:.1%}",
        "sb_auc_pct": f"{league.loc[STATSBOMB_XG, 'auc']:.1%}",
        "own_log_loss": f"{league.loc[MY_XG, 'log_loss']:.4f}",
        "sb_log_loss": f"{league.loc[STATSBOMB_XG, 'log_loss']:.4f}",
        "base_log_loss": f"{league.loc[LEAGUE_SHARE_XG, 'log_loss']:.4f}",
        "own_xg_sum": f"{league.loc[MY_XG, 'xg_sum']:.1f}",
        "sb_xg_sum": f"{league.loc[STATSBOMB_XG, 'xg_sum']:.1f}",
        "league_goals": str(int(league.loc[MY_XG, "goals"])),
        # The weakest chances, with my xG and in the check.
        "own_juve_xg_per_shot_pct": f"{weakest.loc[MY_XG, 'value']:.1%}",
        "check_juve_xg_per_shot_pct": f"{weakest.loc[CHECK_XG, 'value']:.1%}",
        # Goals about what xG predicted: the replays, and the exact chance that they estimate (shown, not judged).
        "own_juve_xg": f"{juve.loc[MY_XG, 'xg_conceded']:.1f}",
        "own_replay_share": f"{replay.loc[MY_XG, 'share_of_replays_at_or_below']:.1%}",
        "own_exact_chance": f"{replay.loc[MY_XG, 'exact_chance_at_or_below']:.1%}",
        "check_replay_share": f"{replay.loc[CHECK_XG, 'share_of_replays_at_or_below']:.1%}",
        "check_exact_chance": f"{replay.loc[CHECK_XG, 'exact_chance_at_or_below']:.1%}",
        # Goals minus my xG (shown, not judged).
        "own_goals_below_xg": f"{-juve.loc[MY_XG, 'goals_minus_xg']:.1f}",
        "own_gap_rank": ordinal(int(juve.loc[MY_XG, "rank_goals_minus_xg"])),
        "further_below_own_xg_teams": and_list(further_below_own_xg(teams)),
    }


def post_shot_values(tests: pd.DataFrame, teams: pd.DataFrame, league: pd.DataFrame,
                     keepers: pd.DataFrame) -> dict[str, str]:
    """The values of the goalkeeper question (PLAN.md section 6f), already written as text."""
    judged = tests[tests["part"] == "goalkeeper part"].set_index("model")
    juve = teams[teams["team"] == TEAM].set_index("model")
    main, check = juve.loc[POST_SHOT_XG], juve.loc[POST_SHOT_CHECK]
    gap = main["goals_minus_my_xg"]
    # The goalkeepers, the one who faced the most shots on target first (check_post_shot checks that there are two).
    faced = keepers[keepers["model"] == POST_SHOT_XG].reset_index(drop=True)
    values = {
        # How well the post-shot xG predicts the league's shots on target.
        "n_on_target_league": f"{int(league.loc[POST_SHOT_XG, 'shots_on_target']):,}",
        "post_auc_pct": f"{league.loc[POST_SHOT_XG, 'auc']:.1%}",
        "alone_auc_pct": f"{league.loc[ALONE_ON_TARGET, 'auc']:.1%}",
        "post_log_loss": f"{league.loc[POST_SHOT_XG, 'log_loss']:.4f}",
        "alone_log_loss": f"{league.loc[ALONE_ON_TARGET, 'log_loss']:.4f}",
        # Juventus, with two decimals, as on chart 9.
        "juve_on_target": str(int(main["shots_on_target_conceded"])),
        "post_own_juve_xg": f"{main['my_xg_conceded']:.2f}",
        "juve_post_xg": f"{main['post_shot_xg_conceded']:.2f}",
        # The goalkeeper part: the test, and the most goals that it would still have called far fewer.
        "gk_goals_below": f"{-main['goalkeeper_part']:.2f}",
        "gk_part_share": f"{main['goalkeeper_part'] / gap:.0%}",
        "gk_rank": ordinal(int(main["rank_goalkeeper_part"])),
        "gk_replay_share": f"{judged.loc[POST_SHOT_XG, 'share_of_replays_at_or_below']:.1%}",
        "gk_exact_chance": f"{judged.loc[POST_SHOT_XG, 'exact_chance_at_or_below']:.1%}",
        "gk_far_fewer_max_goals": str(int(judged.loc[POST_SHOT_XG, "most_goals_far_fewer"])),
        "check_gk_goals_below": f"{-check['goalkeeper_part']:.2f}",
        "check_gk_replay_share": f"{judged.loc[POST_SHOT_CHECK, 'share_of_replays_at_or_below']:.1%}",
        "check_gk_exact_chance": f"{judged.loc[POST_SHOT_CHECK, 'exact_chance_at_or_below']:.1%}",
        # The shots part (shown, not judged).
        "shots_part_goals_below": f"{-main['shots_part']:.2f}",
        "shots_part_share": f"{main['shots_part'] / gap:.0%}",
        "shots_part_rank": ordinal(int(main["rank_shots_part"])),
    }
    for key, row in (("keeper_main", faced.loc[0]), ("keeper_other", faced.loc[1])):
        values.update({
            key: row["goalkeeper"],
            f"{key}_on_target": str(int(row["shots_on_target_faced"])),
            f"{key}_goals": str(int(row["goals_conceded"])),
            f"{key}_post_xg": f"{row['post_shot_xg_faced']:.2f}",
        })
    return values


def later_tests_values() -> dict[str, str]:
    """The tests that the second, third and fourth questions, the replay with my xG and the goalkeeper part added
    (PLAN.md section 8); the most that the chance of at least one of them being positive by luck alone can be,
    without assuming that they are independent; and a stricter rule that allows for all of them: the share for one
    test, divided by the number of tests."""
    n_later = n_later_tests()
    return {
        "n_tests_second": str(len(JUDGED_PARTS)),
        "n_tests_third": str(len(HOW_KINDS_JUDGED_PARTS)),
        "n_tests_fourth": str(len(ENTRIES_JUDGED_PARTS)),
        "n_later_tests": str(n_later),
        "any_later_test_pct": f"{n_later * SUPPORTED_SHARE:.0%}",
        "strict_pct": f"{SUPPORTED_SHARE / n_later:.1%}",
    }


def n_later_tests() -> int:
    """One test for each judged part of the second, third and fourth questions, the replay with my xG and the
    goalkeeper part."""
    return (len(JUDGED_PARTS) + len(HOW_KINDS_JUDGED_PARTS) + len(ENTRIES_JUDGED_PARTS) + len(OWN_XG_TESTS)
            + len(POST_SHOT_TESTS))


def lower_share_of_entries(teams: pd.DataFrame) -> list[str]:
    """The teams whose opponents reached the final third in a lower share of their possessions than Juventus's,
    lowest first."""
    lower = teams[teams["share_of_entries"] < teams.loc[TEAM, "share_of_entries"]]
    return lower.sort_values("share_of_entries", kind="stable").index.tolist()


def further_below_own_xg(teams: pd.DataFrame) -> list[str]:
    """The teams whose goals conceded were further below my xG than Juventus's, furthest first."""
    mine = teams[teams["xg"] == MY_XG].set_index("team")
    further = mine[mine["goals_minus_xg"] < mine.loc[TEAM, "goals_minus_xg"]]
    return further.sort_values("goals_minus_xg", kind="stable").index.tolist()


def and_list(names: list[str]) -> str:
    """["Napoli"] -> "Napoli"; ["Napoli", "Fiorentina"] -> "Napoli and Fiorentina"; three names -> "A, B and C"."""
    return names[0] if len(names) == 1 else ", ".join(names[:-1]) + " and " + names[-1]


def points(share: float) -> str:
    """-0.0136 -> "1.4": a difference of two shares, in percentage points (the text says whether it is less)."""
    return f"{abs(100 * share):.1f}"


def signed_points(share: float) -> str:
    """0.0002 -> "+0.02", -0.0016 -> "−0.16": a part in percentage points, with its sign, as on chart 5."""
    return f"{100 * share:+.2f}".replace("-", "−")


def all_goals_conceded(table: pd.DataFrame) -> pd.Series:
    """Every goal conceded: from shots (penalties included) and own goals.
    03_metrics.py checks that this equals the official table for every team."""
    return table["goals_conceded_with_penalties"] + table["own_goals_conceded"]


def fewest_shots_team(table: pd.DataFrame) -> str:
    return table["shots_conceded"].idxmin()


def far_fewer_limit(replays: pd.DataFrame) -> int:
    """The most goals that the replay would still have called "far fewer than xG" (a limit of the test, D17).

    A number of goals counts as "far fewer" if fewer than FAR_FEWER_SHARE of the replays end with
    that many goals or fewer.
    """
    counts = replays["replays_without_penalties"]
    share_at_or_below = counts.cumsum() / counts.sum()
    return int(replays.loc[share_at_or_below < FAR_FEWER_SHARE, "goals"].max())


def checks_table(checks: pd.DataFrame) -> str:
    """The data checks as a Markdown table, written from results/data_checks.csv."""
    lines = ["| Check | What is checked | Result |", "|---|---|---|"]
    for check in checks.itertuples():
        result = "passed" if check.passed else "failed"
        lines.append(f"| {check.check} | {check.description} | {result}: {check.detail} |")
    return "\n".join(lines)


def typed_numbers(template: str) -> list[str]:
    """The lines of a template that contain a typed digit.

    Placeholders, comments, code, web addresses and HTML tags are not text for the reader,
    so they are removed before looking for digits.
    """
    text = re.sub(r"<!--.*?-->", "", template, flags=re.DOTALL)  # comments
    text = re.sub(r"```.*?```", "", text, flags=re.DOTALL)  # blocks of code
    text = re.sub(r"`[^`\n]*`", "", text)  # code inside a line
    text = re.sub(r"<[^>\n]+>", "", text)  # HTML tags, such as <img src="...">
    text = re.sub(r"\]\([^)\s]*\)", "]", text)  # the address of a link: [text](address)
    text = PLACEHOLDER.sub("", text)
    for term in TYPED_TERMS_ALLOWED:
        text = text.replace(term, "")
    return [line.strip() for line in text.splitlines() if re.search(r"\d", line)]


def fill(template: str, values: dict[str, str], name: str) -> str:
    missing = sorted(set(PLACEHOLDER.findall(template)) - set(values))
    if missing:
        sys.exit(f"templates/{name} uses placeholders with no value: {', '.join(missing)}")
    return PLACEHOLDER.sub(lambda match: values[match.group(1)], template)


def header(template_name: str) -> str:
    return (
        f"<!-- Written by src/05_report.py from templates/{template_name}. "
        "Do not edit this file: edit the template, then run run_all.py. -->\n"
    )


def ordinal(n: int) -> str:
    """1 -> 1st, 2 -> 2nd, 3 -> 3rd, 4 -> 4th, 11 -> 11th (the same as in 03_metrics.py)."""
    suffix = "th" if 10 <= n % 100 <= 20 else {1: "st", 2: "nd", 3: "rd"}.get(n % 10, "th")
    return f"{n}{suffix}"


def count(n: int, word: str) -> str:
    """2, "shot" -> "2 shots"; 1, "team" -> "1 team"."""
    return f"{n} {word}" if n == 1 else f"{n} {word}s"


def japanese_count(n: int) -> str:
    """10000 -> "1 万" (Japanese counts large numbers in units of 10,000)."""
    return f"{n // 10_000} 万" if n % 10_000 == 0 else f"{n:,}"


def one_in_text(share: float) -> str:
    """0.246 -> "4 回に 1 回" ("once in 4 times"): a share in plain Japanese, as the Japanese summary says it.
    Stops if it would be "once in 1 time", where the words no longer fit."""
    n = round(1 / share)
    if n < 2:
        sys.exit(f"The Japanese summary says 'once in N times' for a share of {share:.1%}, but N is {n}. Rewrite the text.")
    return f"{n} 回に 1 回"


def per_1000_text(*shares: float) -> str:
    """0.0011 and 0.0010 -> "1000 回に 1 回" ("once in 1000 times"): shares said once for all of them, in plain
    Japanese. Stops if they no longer round to the same number, or it is not 1 to 9 (the words would not fit)."""
    n = {round(1000 * share) for share in shares}
    if len(n) != 1 or not 1 <= min(n) <= 9:
        sys.exit(f"The Japanese summary says 'N times in 1000' for the shares {', '.join(f'{s:.2%}' for s in shares)}, "
                 f"but they round to {sorted(n)}. Rewrite the text.")
    return f"1000 回に {n.pop()} 回"


def read(name: str) -> pd.DataFrame:
    return pd.read_csv(RESULTS_DIR / name, encoding="utf-8")


if __name__ == "__main__":
    sys.exit(main())
