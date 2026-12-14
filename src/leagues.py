"""The calculations of the question on three more leagues (PLAN.md section 6g): was it only Juventus?

These functions only calculate. They do not read files, so the key ones can be tested with tiny
hand-built examples (tests/test_leagues.py).
"""
from fractions import Fraction

import numpy as np
import pandas as pd

import metrics
import where_how
from entries import split_gap

# The three parts of a team's gap to its league, in goals per match (PLAN.md section 6g).
PARTS = ["shots_part", "chances_part", "goals_part"]
# The columns ranked in each league, lowest first: 1 is the team furthest below the others.
RANKED = ["shots_per_match", "xg_per_shot", "goals_per_xg", "goals_per_match", *PARTS, "opponent_possessions_per_match"]


def fewest_conceded(table: pd.DataFrame) -> list[str]:
    """The teams that conceded the fewest goals per match, all of them if tied (PLAN.md section 6g).

    `table` is a league table from the final scores (checks.league_table), so all goals count, as in a
    league table. Fractions keep "exactly the same per match" exact: 19 in 38 and 18 in 36 are a tie.
    """
    per_match = {
        team: Fraction(int(conceded), int(played))
        for team, conceded, played in zip(table.index, table["goals_against"], table["played"])
    }
    fewest = min(per_match.values())
    return sorted(team for team, value in per_match.items() if value == fewest)


def team_table(conceded: pd.DataFrame, opponent_possessions: pd.Series) -> pd.DataFrame:
    """Every team of one league: the measures of section 6g, the three parts of its gap, and the ranks.

    `conceded` is metrics.conceded_table without penalties. The league is all its team-matches together.
    Goals per match = shots per match x xG per shot x goals per xG, for the team and for the league, so
    the three parts (split_gap, as in section 6d) add up to the gap in goals per match exactly.
    """
    league = conceded[["matches", "shots", "xg", "goals"]].sum()
    league_factors = (league["shots"] / league["matches"], league["xg"] / league["shots"], league["goals"] / league["xg"])
    table = conceded.copy()
    table["opponent_possessions"] = opponent_possessions.reindex(table.index)
    table["opponent_possessions_per_match"] = table["opponent_possessions"] / table["matches"]
    table["shots_per_match"] = table["shots"] / table["matches"]
    table["xg_per_shot"] = table["xg"] / table["shots"]
    table["goals_per_xg"] = table["goals"] / table["xg"]
    table["goals_per_match"] = table["goals"] / table["matches"]
    table["gap"] = table["goals_per_match"] - league["goals"] / league["matches"]
    factors = table[["shots_per_match", "xg_per_shot", "goals_per_xg"]].itertuples(index=False)
    table[PARTS] = [split_gap(tuple(team), league_factors) for team in factors]
    for column in RANKED:
        table[f"rank_{column}"] = metrics.ranks_lowest_first(table[column])
    return table


def random_sets(shots_per_team_match: np.ndarray, n_played: int, target: int, n_sets: int, seed: int):
    """The random sets of "fewer shots" and of "weaker chances" (PLAN.md section 6g), with the same random orders.

    "Fewer shots" takes the first team-matches of each order, as many as the team played; "weaker chances"
    takes them until the set has at least `target` shots, as in section 6b. With the same seed,
    where_how.random_sets draws the same orders, since they depend only on the number of team-matches.
    """
    first = where_how.random_sets(np.ones(len(shots_per_team_match), dtype=int), n_played, n_sets, seed)
    until = where_how.random_sets(shots_per_team_match, target, n_sets, seed)
    return first, until


def matched_xg(xg, goals_per_xg: float) -> np.ndarray:
    """The check of section 6g: each shot's xG x its league's goals per xG; a result above 1 is set to 1."""
    return np.minimum(np.asarray(xg, dtype=float) * goals_per_xg, 1.0)


def same_way_as_juventus(fewer_shots: bool, weaker_chances: bool, fewer_goals: bool) -> bool:
    """Few goals conceded in the same way as Juventus: fewer shots and weaker chances, but not fewer goals than xG."""
    return fewer_shots and weaker_chances and not fewer_goals
