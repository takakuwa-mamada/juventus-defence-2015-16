# Reference tables

The final Serie A 2015/16 table from two public sources outside StatsBomb. Data checks 5 and 7 compare StatsBomb's data with them (PLAN.md section 5, DECISIONS.md D14).

| File | Source | How to reach the table | Read on |
|---|---|---|---|
| `final_table_legaseriea.csv` | Lega Serie A, the official league website: https://www.legaseriea.it/serie-a/classifica | Choose "2015/2016" in the season menu above the table. The web address does not change when you do this. | 2026-11-18 |
| `final_table_rsssf.csv` | RSSSF (Rec.Sport.Soccer Statistics Foundation), an archive of football results: https://rsssf.org/tablesi/ital2016.html | "Final Table" at the top of the page | 2026-11-18 |

**Columns:** `team` (StatsBomb's spelling, so that the tables can be compared), `name_on_source` (the name as written on the source), `played`, `won`, `drawn`, `lost`, `goals_for`, `goals_against`, `points`. The rows are in the order of the source (final position). Notes on the sources, such as RSSSF's head-to-head notes in brackets, are not copied.

**How the tables were made and checked**

- The numbers were copied from the text of each page by the AI assistant (not from memory), on the date above.
- `src/02_checks.py` checks them every time it runs: the totals of each table must add up (check 5a), and the two tables must agree on every number (check 5b).

## The three more leagues of M13

`best_defences_rsssf.csv`: the official final record of the team with the fewest goals conceded per match in La Liga, the Premier League and Ligue 1 of 2015/16 (two teams in the Premier League, which conceded the same number). One public source per league, as the rules say (PLAN.md section 6g, DECISIONS.md D59 and D60). Data checks 5 and 7 of these leagues compare StatsBomb's data with it.

| League | Source | Where on the page | Read on |
|---|---|---|---|
| La Liga | RSSSF: https://www.rsssf.org/tabless/span2016.html | "Primera División (Liga BBVA)", "Final Table" | 2026-12-14 |
| Premier League | RSSSF: https://www.rsssf.org/tablese/eng2016.html | "Premier League", "Final Table" | 2026-12-14 |
| Ligue 1 | RSSSF: https://www.rsssf.org/tablesf/fran2016.html | "Ligue 1", "Final Table", and "Round 23" for the missing match | 2026-12-14 |

**Columns:** `league`, `team` (StatsBomb's spelling), `name_on_source`, `played` and `goals_against` (from the final table), and `matches_not_in_data` and `goals_against_not_in_data`: the team's matches that the open data does not have, and the goals it conceded in them. Paris Saint-Germain's match at Saint-Étienne is not in the open data. RSSSF gives it as "Saint-Etienne 0-2 Paris-SG" (Round 23, 31 January 2016), so Paris Saint-Germain conceded 0 goals in it. The rows are in the order of the source.

**How the table was made and checked**

- The numbers were copied from the text of each page by the AI assistant (not from memory), on the date above.
- With one source, the typed-in numbers are checked against StatsBomb's data instead. `src/03g_leagues.py` stops if the teams typed in are not the ones with the fewest goals conceded per match in StatsBomb's final scores (check 5), or if their matches and goals conceded, with the ones not in the open data added, differ from this table, counted from the final scores (check 5) or from the events (check 7).
