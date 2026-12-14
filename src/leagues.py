"""The calculations of the question on three more leagues (PLAN.md section 6g): was it only Juventus?

These functions only calculate. They do not read files, so the key ones can be tested with tiny
hand-built examples (tests/test_leagues.py).
"""
from fractions import Fraction

import pandas as pd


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
