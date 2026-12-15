# Plan: Why did Juventus concede so few goals? (Serie A 2015/16)

**Status:** approved on 2026-11-18 (D9) · **Last updated:** 2026-12-15
Decisions and their reasons are logged in [DECISIONS.md](DECISIONS.md).

## 1. Goal

Answer **one** football question with data, on **one page**:
Question → Hypothesis → Verification with data → Implication.

- Each chart has one message that anyone can understand in 10 seconds.
- The repo can be explained in 1 minute (non-technical) and in 5 minutes (technical).
- Main readers: non-technical people (for example HR and business consultants). Technical detail stays in the repo.

## 2. The one-page story (draft)

- **Question:** Why did Juventus concede so few goals in Serie A 2015/16?
- **Hypothesis:** Juventus allowed the fewest and weakest chances in the league, and their goals conceded were about what xG predicted. So the main reason was how they defended, not their goalkeeper (Buffon) or luck.
- **Verification:**
  0. Data checks (section 5), including: goals counted from the events match the final scores.
  1. How many chances: shots conceded per match, for all 20 teams.
  2. How good the chances were: xG per shot conceded, and xG conceded per match, for all 20 teams.
  3. Goals conceded vs. xG conceded, with a replay of the season to see whether the gap could be chance.
  All the rules for judging the results are fixed **before** we look at the results (section 6).
- **Implication** (written after the results, D24): Judge a defence by the quality of the chances it allows, not only by how many shots or goals it concedes. Before explaining a headline number, break it into its drivers: Juventus's record came from very few shots and the weakest chances in the league, and luck is not needed to explain it.
- **One level deeper (M7, D29):** Juventus allowed the weakest chances. Why? Either the opponents shot from places where shots rarely go in (**where**), or, from the same places, their shots were harder to score, for example because more defenders were in the way (**how**). The rules are in section 6b.
- **Two levels deeper (M8, D35):** What is the how part made of? How much of it comes from the kinds of shots that Juventus allowed: headers, shots under pressure, and the kind of pass before the shot? The rules are in section 6c.
- **Why so few shots? (M9, D41):** Juventus also conceded few shots, and possession explains only part of this (D19). Where did the opponents' attacks stop: before the final third, or inside it, before a shot? The rules are in section 6d.
- **Checking the xG (M10, D46):** Two answers above rest on StatsBomb's xG model. Do they still hold with an xG model of my own, which leaves out the goalkeeper's position? The rules are in section 6e.
- **Was it the goalkeeper? (M12, D54):** The hypothesis keeps the goalkeeper apart from the defence, but so far the goalkeeper has only been tested together with luck. How much of the gap between Juventus's goals and my xG came from what happened between the shot and the goal line, and how much from its goalkeepers? The rules are in section 6f.
- **Was it only Juventus? (M13, D58):** Juventus conceded few goals because it faced few shots and weak chances; with StatsBomb's xG, its goals were within what chance can explain (section 6). Did the best defences of La Liga, the Premier League and Ligue 1 in the same season concede few goals in the same way? The rules are in section 6g.

> **xG (expected goals):** for each shot, the probability that it becomes a goal, from StatsBomb's model (based on many similar past shots). A team's **xG conceded** is the sum over all the shots it faced.

## 3. Scope

- **In:** Serie A 2015/16 (all 20 teams, for comparison); since M13, also La Liga, the Premier League and Ligue 1 of the same season, from the same data (section 6g); StatsBomb open event data, including the positions of the players at the moment of each shot ("freeze frame", M7), the kind of each shot (M8), how far each possession went (M9), and where each shot on target was going (M12); Python (pandas, numpy, matplotlib, pytest for a few tests, and Python-Markdown for the PDF summaries).
- **Out, for now:** other seasons; the Bundesliga, which the open data has only for Bayer Leverkusen's matches in 2015/16; player-position ("360") data, which this season does not have; machine learning (the straight-line model of section 6c and the logistic regressions of sections 6e and 6f are ordinary statistics, fitted with numpy); a web app (maybe in January, only if there is time and I agree).

## 4. Deliverables

- Numbered scripts in `src/` (`01_download`, `02_checks`, `03_metrics`, `04_charts`, `05_report`, `06_pdf`), all run by **one command** (`run_all.py`).
- `results/`: a results table written by the scripts. **Every number in the README and in the one-page summary comes from this table.** No number is typed by hand.
- 3 charts: one message each, the title states the finding, labelled axes with units, readable on a phone. Chart text is in English; the Japanese summary uses the same charts (proposal). Chosen in D21: (1) how many chances each team allowed and how good they were, (2) goals minus xG for all 20 teams, (3) the replays of Juventus's season. Each chart carries the StatsBomb logo (D22). Written to `results/charts/`.
- `README.md` (English): the story, the charts, data checks, limitations, how to rerun, how this was built (AI note, see D7), and data credit to StatsBomb with their logo. Written by `src/05_report.py` from a template in `templates/`, with every number filled in from `results/` (D23).
- `docs/details.md` (English, since D65): the full method and every result of each question, the data checks and all the limitations. Written in the same way, from `templates/details.template.md`. The README keeps the answer, one short section per question with its chart, the main limitations and a link to this page.
- One-page summary in English and Japanese (`docs/summary_en.md`, `docs/summary_ja.md`; Markdown, also exported as PDF). Written the same way as the README (D23), and printed to one A4 page each by `src/06_pdf.py` (D25). Since D40, the Japanese summary puts the answer first and is no longer a translation of the English one. Since D52, the English summary and the short answer at the top of the README also put the answer first.
- Reproducible: `requirements.txt` with the exact version of every library, also of those that the others need (D51), a fixed random seed, the original data files cached locally (**not** committed to git) with a fingerprint of each file, so anyone can check that they have the same data (D12).
- A few small automatic tests for the key calculations (D11).
- M7 (D29): the results of section 6b in `results/`, at least one more chart (chosen after the results, as in D21), and the README and the one-page summaries updated. Each summary must still fit on one page.
- M8 (D35): the results of section 6c in `results/`, at least one more chart (chosen after the results, as in D21), and the README updated. Whether the one-page summaries show the new result is decided after the results, as in D33, because each summary must still fit on one page.
- M9 (D41): the results of section 6d in `results/`, at least one more chart (chosen after the results, as in D21), and the README updated. Whether the one-page summaries show the new result is decided after the results, as for M8.
- M10 (D46): the results of section 6e in `results/`, at least one more chart (chosen after the results, as in D21), and the README updated. Whether the one-page summaries show the new result is decided after the results, as for M8 and M9.
- M11 (D51): a rerun from a clean start, from a fresh clone of the public repository, with every file that `run_all.py` writes compared with the repository, byte for byte. Any gap that it finds is fixed, and the check is written into the README.
- Chart 8 (D53): where the shots against Juventus were taken, as rings on a pitch. Shown, not judged, and only in the README.
- M12 (D54): the results of section 6f in `results/`, at least one more chart (chosen after the results, as in D21), and the README updated. Whether the one-page summaries show the new result is decided after the results, as for M8 to M10.
- M13 (D58): the data of three more leagues of 2015/16, downloaded from the same commit and checked; the results of section 6g in `results/`, at least one more chart (chosen after the results, as in D21), and the README updated. Whether the one-page summaries show the new result is decided after the results, as for M8 to M12.

## 5. Data checks (confirmed on 2026-11-18, D13)

1. Find "Serie A 2015/2016" in `competitions.json` by name. Do not hard-code the ids.
2. 380 matches, 20 teams, 38 matches per team.
3. Every match has an events file, and no match appears twice.
4. Goals counted from the events (shots with outcome "Goal", plus own goals) = the final score, in every match.
5. The league table rebuilt from the match scores = the official final table from the Lega Serie A website. The official table is typed in by hand, so it is checked in two ways: its own totals must add up (for example, total goals scored = total goals conceded), and it must agree with a second copy typed in from RSSSF (D14). The sources and the date they were read are saved with the tables.
6. Every shot has an xG value between 0 and 1.
7. Juventus's goals conceded from the events = the official figure from check 5.

If a check fails, we stop, find the reason and write it down in DECISIONS.md before moving on. No silent fixes.

The three more leagues of M13 get the same checks, with the changes listed in section 6g (D59). They are made by `src/03g_leagues.py` and written to `results/leagues_checks.csv` (D60).

## 6. Analysis rules (fixed on 2026-11-18, before any result was calculated)

These rules were fixed before any shot, xG or goal number was calculated for the analysis, so the results cannot change them (D17–D20). If a rule turns out to be wrong after we see the results, we keep the planned version, show the new version next to it, and log the reason in DECISIONS.md.

**What is compared.** All 20 teams, 38 matches each. "Conceded" means the shots, xG and goals of a team's opponents.
- Penalties are left out of all the main numbers (shots, xG and goals): a penalty is a rare, very high-xG chance, so a few kicks could decide the result. The same numbers with penalties are shown as a check (D18).
- Own goals are not shots and have no xG, so they are left out of the goals compared with xG and counted separately (D18).

**Measures**, for every team:
1. Shots conceded per match.
2. xG per shot conceded: how good the average chance allowed was.
3. xG conceded per match: the number and the quality of the chances together.
4. Goals conceded vs. xG conceded, and goals minus xG.
5. Shots and xG conceded per 100 opponent possessions. A possession is StatsBomb's sequence of play controlled by one team, and every possession counts once, however short (D19).

**How each part of the hypothesis is judged.** Only Juventus is tested; the other 19 teams are the comparison.
- "The fewest chances": Juventus is 1st (lowest) of the 20 teams in measure 1.
- "The weakest chances": Juventus is 1st (lowest) of the 20 teams in measure 2.
- If Juventus is not 1st, we give its rank as it is and say that this part of the hypothesis is not supported. We do not reword the hypothesis afterwards. A tie for first place counts as first, and we say that it is shared.
- "Goals about what xG predicted" (D17): replay the season 10,000 times with a fixed random seed. In each replay, every non-penalty shot that Juventus conceded becomes a goal with a probability equal to its xG. If fewer than 5% of the replays end with as few goals as Juventus really conceded (or fewer), the goals were "far fewer than xG": the keeper or luck also mattered. Otherwise the gap is within what chance can explain, which does not prove that there was no luck (section 8).
- Possession (D19): if Juventus is also 1st on both measures in 5, possession does not explain the low numbers. If not, we give the ranks and say that possession explains part of them.

## 6b. Rules of the second question (fixed on 2026-11-19, before any result was calculated)

These rules were fixed before any number of this section was calculated for any team (D30). Before that, only league-wide counts were looked at: how many shots have a freeze frame, and how many players the frames show (used for the check at the end). The promise of section 6 holds here too: if a rule turns out to be wrong after we see the results, we keep the planned version, show the new version next to it, and log the reason in DECISIONS.md.

**Shots.** All non-penalty shots of the season, as in section 6. The code checks that every one of them has a location and a freeze frame, and stops if one does not.

**Where the shot was taken.** StatsBomb's pitch is 120 × 80 yards, and every team shoots at the goal at x = 120, between the posts at y = 36 and y = 44.
- *Distance:* from the shot's location to the centre of the goal (x = 120, y = 40).
- *Angle:* the angle between the lines from the shot's location to the two posts. The wider the angle, the wider the goal looks from there.
- *Zones:* the shots of all 20 teams are split into 10 groups of the same size by distance, and each group into 3 groups of the same size by angle: 30 zones with about the same number of shots each.
- *Expected xG of the place:* for each shot, the average xG of all the league's shots in its zone.

**The split**, for every team, over the shots it conceded:
- *Gap* = xG per shot conceded (measure 2 of section 6) − the league's xG per shot.
- *Where part* = the average expected xG of the place − the league's xG per shot. Below zero: the opponents shot from worse places than average.
- *How part* = xG per shot conceded − the average expected xG of the place. Below zero: from the same places, the shots were less likely to go in than average.
- Where part + how part = gap. The share of each part in Juventus's gap is shown, but it does not decide anything.

**Defenders in the way**, from the freeze frame:
- For each shot, the number of players of the conceding team, not counting the goalkeeper, who stand inside the triangle between the ball and the two posts. A player on the edge of the triangle counts.
- *Expected number for the place:* the league's average in the same zone.
- *Extra defenders* = the average, over the shots conceded, of (number − expected number). Above zero: more defenders in the way than usual for shots from the same places.
- Direct free kicks are left out of this measure and of its expected numbers, because the wall would count as defenders in the way.
- Also shown, but not judged: the distance from the ball to the nearest defender (not the goalkeeper), compared in the same way with the league's average for the zone.

**How each part is judged.** Only Juventus is tested, as in section 6.
- Juventus's value is compared with 10,000 random sets of team-matches (fixed random seed). A team-match is the shots that one team conceded in one match, so 380 matches give 760 team-matches. Each random set takes whole team-matches from all 760, in a random order and each at most once, until it has at least as many shots as Juventus conceded. So a random set has about as many shots as Juventus, and the shots of one match stay together. Its value is calculated in the same way as Juventus's. The same random sets are used for all three parts and for the check below. (The number of shots matters: an average over more shots varies less, so random sets with more shots than Juventus would make Juventus's value look less like chance than it is.)
- "Where": supported if fewer than 5% of the random sets have a where part as low as Juventus's, or lower.
- "How": supported if fewer than 5% of the random sets have a how part as low as Juventus's, or lower.
- "Defenders in the way": supported if fewer than 5% of the random sets have as many extra defenders as Juventus, or more.
- Otherwise the part is not supported, and we say so. Juventus's rank among the 20 teams is shown for each part, but it does not decide the result.

**Check: frames with few players.** A freeze frame shows only the players in the video, so a defender may be missing. But a frame with few players may also show a fast counter-attack, with few defenders back. So all frames are used, and "defenders in the way" is calculated again, in the same way, without the frames that show fewer than 8 players. The zones stay the same, and the expected numbers are calculated again from the league's shots that are left. If the judgement changes (from supported to not supported, or the other way), both results are shown, and we say that the result depends on these frames.

## 6c. Rules of the third question (fixed on 2026-11-25, before any result was calculated)

These rules were fixed before any number of this section was calculated for any team (D36). Before that, only league-wide numbers were looked at, with no team split out: how often shots were headers, under pressure or after each kind of pass, the average how part of each kind, and how the goalkeeper's position goes with the how part. The promise of section 6 holds here too: if a rule turns out to be wrong after we see the results, we keep the planned version, show the new version next to it, and log the reason in DECISIONS.md.

**The question.** Section 6b split the weak chances against Juventus into a where part and a how part. What is the how part made of? How much of it comes from the kinds of shots that Juventus allowed: headers, shots under pressure, and the kind of pass before the shot?

**Shots and zones.** As in section 6b: all non-penalty shots of the season, the same 30 zones, and for each shot the same how part (its xG − the average xG of the league's shots in its zone).

**The kinds of each shot**, from StatsBomb's event data:
- *Header:* the body part of the shot is the head.
- *Under pressure:* StatsBomb marks the shot as taken under pressure from an opponent.
- *Kind of the last pass:* the pass that StatsBomb links to the shot (its "key pass"), sorted in this order: a corner; another set piece (a free kick, a throw-in, a goal kick or a kick-off); a cross; a through ball; any other pass; or no pass (for example a shot after a dribble or a rebound, or a direct free kick).

**The model.** One straight-line model (a linear regression, fitted by least squares) explains the how part of each shot by its kinds, using the shots of all 20 teams. Its columns are: header (yes or no), under pressure (yes or no), and one yes-or-no column for each kind of last pass except "any other pass", which is the reference. Each column is compared inside the zones: before the fit, the league's average of the column in the shot's zone is subtracted. So a coefficient is the difference in xG that a kind makes between shots from the same zone, when the other kinds are the same.

**The split**, for every team, over the shots it conceded:
- *Header part* = the average, over the shots conceded, of: the header coefficient × (1 if the shot was a header, else 0, minus the league's share of headers in the shot's zone). Below zero: the number of headers the team faced, compared with the league's shots from the same zones, made its shots less likely to go in.
- *Pressure part* and *last-pass part*: the same, with the coefficients of their own columns. The last-pass part adds up its five columns.
- *Rest* = how part − header part − pressure part − last-pass part: everything that these three kinds do not explain, for example the goalkeeper's position (D36).
- The four parts add up to the how part exactly. The share of the how part that the three kinds explain together, (header part + pressure part + last-pass part) / how part, is shown and compared with my expectation (D36), but it does not decide anything.

**How each part is judged.** Only Juventus is tested, with the same 10,000 random sets of team-matches as in section 6b. The model is fitted once, on all the league's shots, so the coefficients are the same for Juventus and for every random set.
- Header part, pressure part, last-pass part: each is supported if fewer than 5% of the random sets have a part as low as Juventus's, or lower.
- Otherwise the part is not supported, and we say so. Juventus's rank among the 20 teams is shown for each part, but it does not decide the result. The rest is shown, but not judged.

**Check: a joint effect of header and pressure.** League-wide, pressure lowers the xG of headers more than the xG of other shots, and the straight-line model leaves this out. So the model is fitted again with one more column, header × under pressure (also compared inside the zones). The part of this column is split half and half between the header part and the pressure part, and the three parts are judged again with the same random sets. If a judgement changes (from supported to not supported, or the other way), both results are shown, and we say that the result depends on this joint effect.

## 6d. Rules of the fourth question (fixed on 2026-12-02, before any result was calculated)

These rules were fixed before any number of this section was calculated for any team (D42). Before that, only league-wide numbers were looked at, with no team split out: how far the possessions went, how many of them started in the final third, and how much the share that reached the final third depends on how "reached" is counted. The only team numbers used were the ones already published in `results/team_metrics.csv`. The promise of section 6 holds here too: if a rule turns out to be wrong after we see the results, we keep the planned version, show the new version next to it, and log the reason in DECISIONS.md.

**The question.** Juventus conceded few shots per match (measure 1 of section 6), and possession explains only part of this (D19). Where did the opponents' attacks stop: before the final third, or inside it, before a shot?

**Possessions and shots.** For every team: the possessions of its opponents, counted as in measure 5 of section 6 (D19), and its non-penalty shots conceded, as in measure 1. Every non-penalty shot of the opponents counts, also the few taken while the other team had the ball.

**Entries.** StatsBomb turns every event so that the team doing it attacks towards x = 120 (pitch 120 × 80 yards). The final third is x ≥ 80, the last 40 yards before the goal line. A possession is an *entry* if the team with the ball had the ball in the final third at least once, that is, if one of these is at x ≥ 80:
- the location of one of the team's own events that show it had the ball: a pass, a carry, a ball receipt that was completed, a shot, a dribble, a foul won, a miscontrol, a dispossession, a shield, or a ball recovery that succeeded;
- the end of one of its carries or completed passes.

A ball receipt that was not completed (the pass did not arrive) and defending events, such as duels and clearances, do not count. A possession counts once, however often it went in and out of the final third. A possession in which the team never had the ball in this sense is not an entry.

**The split**, for every team, per match:
- Shots conceded = possessions × share of entries × shots per entry, where share of entries = entries ÷ possessions, and shots per entry = shots conceded ÷ entries. This holds exactly.
- So, compared with the league (all 760 team-matches together), the logarithm of the ratio of shots is the sum of the logarithms of the three ratios.
- *Possession part*, *entry part* and *shots-per-entry part*: the logarithm of each ratio ÷ the logarithm of the ratio of shots × (the team's shots per match − the league's). They are in shots per match, and they add up to the gap exactly, in any order. Below zero: fewer possessions, a lower share of entries, or fewer shots per entry than the league.
- The possession part is shown, but not judged: it comes from measure 5 of section 6, which was already judged as possession (D19).
- The share of each part in Juventus's gap is shown. The share of the entry part in the entry part + the shots-per-entry part is compared with my expectation (D42), but it does not decide anything.

**How each part is judged.** Only Juventus is tested, as in section 6.
- Juventus's share of entries and its shots per entry are each compared with 10,000 random sets of team-matches, with the fixed random seed of section 6b. Here a team-match is what one team conceded in one match: its opponent's possessions, entries and non-penalty shots. As in section 6b, each random set takes whole team-matches from all 760, in a random order and each at most once. For the share of entries, a set is filled until it has at least as many possessions as Juventus's opponents had; for the shots per entry, until it has at least as many entries as Juventus conceded. The random order is the same for both; only the length differs. (A value calculated over more possessions, or more entries, varies less. So each set is filled up to the count that its value is calculated over, for the reason given in D30.)
- "Entries": supported if fewer than 5% of the random sets have a share of entries as low as Juventus's, or lower.
- "Shots per entry": supported if fewer than 5% of the random sets have as few shots per entry as Juventus, or fewer.
- Otherwise the part is not supported, and we say so. Juventus's rank among the 20 teams is shown for each, but it does not decide the result.

**Check: possessions that started in the final third.** A possession that starts in the final third, for example a corner, a throw-in or a free kick near the goal, or a ball won high up the pitch, is always an entry. So the share of entries also depends on how many such possessions a team allows. Everything above is calculated again, in the same way, with only the possessions whose first event with the ball (as defined above) was outside the final third, and the shots taken in them by the team with the ball. A possession in which the team never had the ball counts as one that started outside. The two judgements are made again in the same way, with the same random orders, filled up to Juventus's numbers in this check. If a judgement changes (from supported to not supported, or the other way), both results are shown, and we say that the result depends on the possessions that started in the final third.

## 6e. Rules of the xG check (fixed on 2026-12-04, before any result was calculated)

These rules were fixed before any number of this section was calculated for any team (D47). Before that, only league-wide numbers were looked at, with no team split out: how well logistic regressions with different inputs predict the league's goals, and how much of StatsBomb's own xG each set of inputs describes. The promise of section 6 holds here too: if a rule turns out to be wrong after we see the results, we keep the planned version, show the new version next to it, and log the reason in DECISIONS.md.

**The question.** Two answers of section 6 rest on StatsBomb's xG: "the weakest chances" (measure 2) and "goals about what xG predicted" (the replay, D17). Do they still hold with an xG model of my own, whose inputs I can name? League-wide, StatsBomb's xG also changes with the goalkeeper's position at the moment of the shot, but the hypothesis keeps the goalkeeper apart from how the team defended (section 2, D30). So my model leaves the goalkeeper's position out. It measures the chances apart from the goalkeeper, and the replay then asks whether the goalkeeper or luck mattered.

**Shots.** All non-penalty shots of the season, as in section 6. A shot is a goal if its outcome is "Goal".

**The model.** A logistic regression: for each shot, log(p ÷ (1 − p)) is a constant plus each input times its coefficient, where p is the chance that the shot becomes a goal. The coefficients are the ones that make the goals and misses that really happened the most likely (fitted with numpy by Newton's method). The inputs:
- *Place*, as in section 6b: the distance to the centre of the goal, its logarithm, and the angle between the lines to the two posts.
- *Kind:* header; a body part that is neither a foot nor the head; a direct free kick; under pressure (each yes or no); and the kind of the last pass, as in section 6c (a yes-or-no column for each kind except "any other pass", the reference).
- *Defenders at the moment of the shot*, from the freeze frame: the defenders in the way, as in section 6b (not the goalkeeper; 3 or more count as 3), and log(1 + the distance in yards from the ball to the nearest defender, not the goalkeeper).
- *Not used:* the goalkeeper's position.

**My xG.** For each of the 20 teams, the model is fitted on the shots conceded by the other 19 teams, and it gives the xG of each shot that this team conceded. So a team's own goals conceded play no part in the xG that measures it.

**How each part is judged**, with the rules of section 6 and my xG instead of StatsBomb's. Only Juventus is tested.
- "The weakest chances, with my xG": supported if Juventus is 1st (lowest) of the 20 teams in my xG per shot conceded. A tie for first counts as first, and we say that it is shared. Otherwise we give Juventus's rank, and this part is not supported.
- "Goals about what my xG predicted": the replay of section 6 (10,000 replays, the same random seed), with my xG. If fewer than 5% of the replays end with as few goals as Juventus really conceded, or fewer, the goals were far fewer than my xG: the goalkeeper or luck also mattered. Otherwise the gap is within what chance can explain.
- The results of section 6 are not replaced. If a judgement with my xG differs from the one with StatsBomb's xG, both are shown side by side, and we say that this answer depends on the xG model.

**Also shown, not judged:** how well my xG predicts the league's goals, compared with StatsBomb's xG on the same shots (the log loss, where lower is better; the AUC, how often a goal has a higher xG than a shot that missed, 0.5 for guessing and 1 for perfect; and the sum of my xG against the number of goals); the coefficients of the model fitted on all the league's shots; and, for every team, my xG per shot conceded, my xG conceded per match, goals minus my xG, and their ranks.

**Check: with the goalkeeper's position.** Everything above is done again with three more inputs from the freeze frame: how far in front of the goal line the goalkeeper stood, whether the goalkeeper stood inside the triangle between the ball and the two posts, and whether the frame shows no goalkeeper. This model is closer to StatsBomb's. If a judgement changes (from supported to not supported, or the other way), both results are shown, and we say that the result depends on the goalkeeper's position.

## 6f. Rules of the goalkeeper question (fixed on 2026-12-10, before any result was calculated)

These rules were fixed before any number of this section was calculated for any team (D55). Before that, only league-wide numbers were looked at, with no team split out: where StatsBomb records the end of each shot on target, and how well logistic regressions with different inputs predict which shots on target became goals. The promise of section 6 holds here too: if a rule turns out to be wrong after we see the results, we keep the planned version, show the new version next to it, and log the reason in DECISIONS.md.

**The question.** The hypothesis says that the main reason was how Juventus defended, not its goalkeeper (section 2). So far the goalkeeper has only been tested together with luck: with StatsBomb's xG, Juventus's goals were within what chance can explain, and with my xG they were far fewer than expected, only just (sections 6 and 6e, D48). This section splits the gap between the goals that a team conceded and my xG (section 6e) into two parts:
- *the shots part*, from the shot to the goal line: the chances that were lost before the goalkeeper had to act, because shots were blocked, missed the target, or went on target where a goalkeeper can reach them;
- *the goalkeeper part*: the goals that the team's goalkeepers let in, minus the goals that an average goalkeeper would have let in from the same shots on target.

The two parts add up to goals minus my xG.

**Shots.** All non-penalty shots, as in section 6. A shot is *on target* if its outcome is "Goal", "Saved" or "Saved to Post"; every goal is on target.

**Where a shot on target was going.** StatsBomb records where each shot ended, with its height: for a goal, where it crossed the goal line; for a saved shot, where the goalkeeper stopped it. For a saved shot, the straight line from where the shot was taken through that point is carried on to the goal line, and the height is kept as recorded. Two numbers come from this point:
- *side:* how far from the middle of the goal, in yards (the posts are 4 yards from the middle);
- *height:* how high, in yards (the bar is 8 feet high, about 2.67 yards).

A point outside the goal counts as on its edge.

**The model: post-shot xG.** A logistic regression, fitted as in section 6e but on the shots on target only: for each shot on target, the chance that it becomes a goal. The inputs: the log-odds of my xG of the shot, log(p ÷ (1 − p)); side; height; the square of each; and side × height (the squares and the product let the chance change in a curve, for example to be highest in the corners). *Not used:* the goalkeeper's position. So everything that the goalkeepers did, where they stood and how they saved, ends up in the goalkeeper part. A shot that is not on target has a post-shot xG of 0.

**For each team.** Both models are fitted on the shots conceded by the other 19 teams: my xG, exactly as in section 6e, and then the post-shot xG, on their shots on target. They give the post-shot xG of each shot on target that this team conceded. So a team's own goals conceded play no part in the numbers that measure it. Then:
- the shots part = the post-shot xG of the team's shots on target, minus my xG of all its non-penalty shots;
- the goalkeeper part = the goals conceded from these shots, minus the post-shot xG of its shots on target.

**How it is judged.** Only Juventus, and only the goalkeeper part.
- "Juventus's goalkeepers let in far fewer goals than an average goalkeeper would have": replay Juventus's shots on target 10,000 times, with the random seed of section 6. In each replay, each shot on target becomes a goal with a probability equal to its post-shot xG. If fewer than 5% of the replays end with as few goals as Juventus really conceded from these shots, or fewer, this part is supported: the goalkeepers mattered, beyond what chance can explain. Otherwise it is not supported: the goalkeeper part is within what chance can explain, which does not prove that the goalkeepers were only average.
- As in D48, the exact chance that the replays estimate is shown next to their share (shown, not judged).

**Also shown, not judged:** the shots part of Juventus; for every team, its shots on target conceded, their post-shot xG, the goals, both parts and their ranks (1 = furthest below); how well the post-shot xG predicts the league's shots on target, compared with my xG alone on the same shots (the log loss and the AUC of section 6e); the coefficients of the model fitted on all the league's shots on target; and, for Juventus, the shots on target, goals and post-shot xG faced by each of its goalkeepers (the goalkeeper shown in the freeze frame of each shot).

**Check: with the goalkeeper's position.** Everything above is done again with the goalkeeper's position of section 6e also in the post-shot model (how far in front of the goal line the goalkeeper stood, whether the goalkeeper stood inside the triangle between the ball and the two posts, and whether the frame shows no goalkeeper); my xG stays as it is. The goalkeeper part then measures only how the goalkeepers stopped shots from where they stood, and their positioning moves to the shots part. If the judgement changes, both results are shown, and we say that the result depends on whether the goalkeepers' positioning is counted as theirs.

## 6g. Rules of the question on three more leagues (fixed on 2026-12-14, before any result was calculated)

These rules were fixed before any shot, xG or goal number of this section was calculated for any team of the three more leagues (D59). Before that, only league-wide numbers were looked at, with no team split out, and the goals conceded in the final scores, which pick the teams. The promise of section 6 holds here too: if a rule turns out to be wrong after we see the results, we keep the planned version, show the new version next to it, and log the reason in DECISIONS.md.

**The question.** Juventus conceded few goals because it faced few shots and weak chances, and with StatsBomb's xG its goals were within what chance can explain (section 6). Was this Juventus's own way, or also that of the best defences of other leagues? In La Liga, the Premier League and Ligue 1 of the same season, did the best defence concede few goals in the same way?

**Data.** The three seasons are found by name in `competitions.json` ("La Liga", "Premier League" and "Ligue 1", each "2015/2016") and downloaded from the same commit as Serie A. The data checks of section 5 are made for each league, with three changes:
- The open data has 377 of Ligue 1's 380 matches. The three missing matches (Bastia v Gazélec Ajaccio, Saint-Étienne v Paris Saint-Germain, Troyes v Bordeaux) are listed, and check 2 passes for Ligue 1 if exactly these are missing. Every measure is per match.
- In some Ligue 1 matches, the events call a team by a shorter name than the match file, with the same team id. So, in every league, each event's team is named as in the match file, matched by team id, and the code stops if an event's team id is not one of the two teams of its match.
- Checks 5 and 7 (the official table) are made only for the chosen teams: their goals conceded in the final scores must match the official final table of their league; for Paris Saint-Germain, with the goals of its missing match added.

**The teams.** In each of the three leagues, the team that conceded the fewest goals per match in the final scores, with all goals counted, as in a league table. If more than one team has the fewest, all of them. These are Atlético Madrid, Paris Saint-Germain, and Manchester United and Tottenham Hotspur, who conceded the same number. Juventus is measured again with the same rules: five teams in all.

**Measures**, for every team of the four leagues, as in section 6: penalties are left out, and own goals are not counted as goals from shots.
- Shots conceded per match (measure 1), xG per shot conceded (measure 2), and goals per xG: the goals conceded from non-penalty shots ÷ their xG.
- Goals conceded from non-penalty shots per match = shots per match × xG per shot × goals per xG. This holds exactly.

**The split**, for every team, compared with its own league (all the league's team-matches together):
- *Fewer-shots part*, *weaker-chances part* and *goals-vs-xG part*: the logarithm of each ratio (team ÷ league) ÷ the logarithm of the ratio of goals per match × (the team's goals per match − the league's), as in section 6d. They are in goals per match, and they add up to the gap exactly. Below zero: fewer shots, weaker chances, or fewer goals per xG than its league.
- The share of each part in the gap of each of the five teams is shown, but it does not decide anything.

**How it is judged.** Each of the five teams is judged on three parts, each at 5%, with the random seed of section 6. As in section 6b, a team-match is what one team conceded in one match.
- "Fewer shots": 10,000 random sets of whole team-matches of the team's own league. Each set takes as many team-matches as the team played, in a random order and each at most once. Supported if fewer than 5% of the sets have as few non-penalty shots per match as the team, or fewer.
- "Weaker chances": 10,000 random sets as in section 6b, from the team's own league: whole team-matches until a set has at least as many non-penalty shots as the team conceded. The random orders are the same as for "fewer shots"; only the length differs. Supported if fewer than 5% of the sets have an xG per shot as low as the team's, or lower.
- "Fewer goals than xG": the replay of section 6, with the team's non-penalty shots conceded. Supported if fewer than 5% of the 10,000 replays end with as few goals as the team conceded, or fewer.
- Otherwise the part is not supported, and we say so. The team's rank in its league is shown for each part, but it does not decide the result.

**The same way as Juventus.** A team conceded few goals in the same way as Juventus if "fewer shots" and "weaker chances" are both supported and "fewer goals than xG" is not. Juventus is judged with these rules too. If it does not come out this way itself, we say so, and the definition stays as it is.

**Check: xG matched to each league.** In each league, StatsBomb's xG added up to fewer goals than were scored, by a different amount (D59). So "fewer goals than xG" is judged again with each shot's xG multiplied by its league's non-penalty goals ÷ xG (if the result is above 1, it is set to 1), so that the replays of each league end, on average, with about as many goals as were really scored. The other two parts already compare each team with its own league. If a judgement changes, both results are shown, and we say that the result depends on how xG is matched to each league.

**Also shown, not judged:** for every team of the four leagues, the measures, the three parts and their ranks in its league (1 = furthest below); the opponents' possessions per match (measure 5 of section 6); the exact chance next to the share of each replay, as in D48; and the line of 5% ÷ 15, the number of judgements in this section, with the judgements that would still pass it.

## 7. Milestones

Time budget: about 10 hours per week. Extra time is used to finish **earlier**, not to add scope (M7 to M13 were added by my own decisions, D29, D35, D41, D46, D51, D54 and D58).

| # | Milestone | Output | Target | Status |
|---|---|---|---|---|
| M0 | Kickoff and plan | PLAN.md, DECISIONS.md | 2026-11-18 | done |
| M1 | Setup | local git repo, virtual environment, `requirements.txt`, `.gitignore`; git name and email for public commits; StatsBomb user agreement read and its requests listed | 2026-11-22 | done (2026-11-18) |
| M2 | Data and checks | registration with StatsBomb first (by me, see `docs/statsbomb_terms.md`); data downloaded and cached locally; data checks script and its results | 2026-11-29 | done (2026-11-18): all checks passed, see `results/data_checks.csv` |
| M3 | Metrics | O1–O4 decided first; shots, xG and goals − xG for all 20 teams | 2026-12-06 | done (2026-11-18): rules committed first (D20), then the results: `results/hypothesis_tests.csv` |
| M4 | Charts and results table → **MVP** | 3 charts and the results table, from one command | 2026-12-13 | done (2026-11-18): `results/charts/` and `results/*.csv`, all from `run_all.py` |
| M5 | Write-up and publish | README; one-page summary (EN/JA); make the GitHub repository public **only after my explicit OK** (it is private until then, D16) | about 2026-12-20 | done (2026-11-18): README, one-page summaries and their PDFs, all written by `run_all.py` (D23–D25); the repository is public (D16) |
| M6 | Polish and talk track | 1-minute (Japanese and English) and 5-minute explanations; likely questions and answers; a link from the project to each kind of job I apply for; 3 practice interviews; a 10-second test of chart 1 with real readers (D26). The talk track itself is kept private | 2026-12-13 (was 2027-01-31, D26) | moved out of this plan (2026-11-25, D34): I prepare and practise on my own |
| M7 | Why were the chances weak? (one level deeper) | rules fixed first (section 6b, D30); the split into "where" and "how" and the defenders in the way, for all 20 teams, with the check; at least one chart; README and one-page summaries updated | 2026-11-29 (D29) | done (2026-11-23): rules fixed first (D30); results (`results/where_how_tests.csv`, D31); chart 4 (D32); a new section of the README and both summaries updated, each still one page (D33); chart 8, on a pitch, added on 2026-12-10 (D53) |
| M8 | What is the how part made of? (two levels deeper) | rules fixed first (section 6c, D36); the how part split into headers, pressure, the last pass and the rest, for all 20 teams, with the check; at least one chart; README updated, and the one-page summaries only if they still fit (decided after the results) | 2026-12-20 (D35) | done (2026-11-27): rules fixed first (D36); results (`results/how_kinds_tests.csv`, D37); chart 5 (D38); a new section of the README, and one rewritten sentence in both summaries, each still one page (D39) |
| M9 | Why so few shots? | rules fixed first (section 6d, D42); the gap in shots conceded split into the possession part, the entry part and the shots-per-entry part, for all 20 teams, with the check; at least one chart; README updated, and the one-page summaries only if they still fit (decided after the results) | 2026-12-20 (D41) | done (2026-12-03): rules fixed first (D42); results (`results/entries_tests.csv`, D43); chart 6 (D44); a new section of the README, and the one-page summaries unchanged: no sentence in them is wrong, and neither has room for one more line (D45) |
| M10 | Checking the xG | rules fixed first (section 6e, D47); my own xG model, with each team's shots conceded predicted by a model fitted without them; the two judgements of section 6 that use xG made again with it, with the check; at least one chart; README updated, and the one-page summaries only if they still fit (decided after the results) | 2026-12-20 (D46) | done (2026-12-09): rules fixed first (D47); results (`results/own_xg_tests.csv`, D48); chart 7 (D49); a new section of the README, and the result with my xG in the point on the goals of the one-page summaries (D50) |
| M11 | A rerun from a clean start | the public repository cloned into a new folder, with a new virtual environment and a new download of the data; every file that `run_all.py` writes compared with the repository, byte for byte (option 2 of D46) | 2026-12-20 (D46) | done (2026-12-09): all 30 files the same; two gaps found and fixed, the versions of the libraries that the others need, and line endings on Windows (D51); checked again after M13 (2026-12-15): every file the same, and a gap fixed, cut-off downloads (D64) |
| M12 | Was it the goalkeeper? | rules fixed first (section 6f, D55); a model of the shots on target that adds where each shot was going; the gap between each team's goals and my xG split into the shots part and the goalkeeper part, for all 20 teams, with the check; at least one chart; README updated, and the one-page summaries only if they still fit (decided after the results) | 2026-12-20 (D54) | done (2026-12-12): rules fixed first (D55); results (`results/post_shot_tests.csv`, D56); chart 9 and a new section of the README, and the one-page summaries unchanged: no sentence in them is wrong, and neither has room for one more line (D57) |
| M13 | Was it only Juventus? | rules fixed first (section 6g, D59); the 2015/16 seasons of La Liga, the Premier League and Ligue 1 downloaded and checked; for every team of the four leagues, the gap in goals conceded split into the fewer-shots part, the weaker-chances part and the goals-vs-xG part; the best defence of each league judged on each part, with the check; at least one chart; README updated, and the one-page summaries only if they still fit (decided after the results) | 2026-12-23 (D58) | done (2026-12-14): rules fixed first (D59); the data of the three more leagues downloaded, named by team id and checked (D60); every team's gap split, and the five teams judged (`results/leagues_tests.csv`, D61); chart 10 (D62); a new section of the README, and the one-page summaries unchanged (D63) |
| — | February 2027 | no new work (freeze) | — | — |

## 8. Risks and limitations

- **One season, one data provider.** xG comes from StatsBomb's model, not ours. M10 checks the two answers that use it with an xG model of my own (section 6e), but its inputs still come from StatsBomb's data.
- **Goalkeeper skill vs. luck cannot be fully separated.** xG measures the chance at the moment of the shot, not how well the shot was struck.
- **No big gap is not proof of no luck.** If goals conceded are close to xG, it only means the gap is within what chance can explain.
- **Possession** may explain fewer shots conceded (O2).
- **Event data only:** we see the players without the ball only when a shot is taken (StatsBomb's "freeze frame", not always every player). Corrected on 2026-11-19 (D28).
- **Three more tests (M7).** Each of the three parts in section 6b is judged at 5%, so the chance that at least one of them is "supported" by luck alone can be up to 15% (3 × 5%).
- **What "how" means (M7).** The how part includes everything that is not the place: the defenders, pressure, the body part, the type of shot and the goalkeeper's position. StatsBomb's xG may already use some of the positions in the freeze frame. The zones use only distance and angle, so small differences of place inside a zone also end up in the how part.
- **Three more tests (M8).** The three parts in section 6c are also judged at 5% each: up to 15% for them, and up to 30% (6 × 5%) for the six parts of sections 6b and 6c together.
- **A straight-line model (M8).** It assumes that each kind changes xG by the same amount in every zone, whatever the other kinds are. League-wide, pressure lowers the xG of headers more than that of other shots, so a check adds this joint effect (section 6c).
- **Kinds overlap (M8).** Most headers come after a cross or a corner. So each part is the difference that its kind makes when the other kinds are the same, not everything that comes with it.
- **The goalkeeper's position (M8)** stays in the rest. A goalkeeper far off the line usually means a one-on-one, so its part could not be read as the goalkeeper's positioning (D36).
- **Two more tests (M9).** The two judgements of section 6d are also made at 5% each: up to 10% for them, and up to 40% (8 × 5%) for the eight parts of sections 6b, 6c and 6d together.
- **Stopped, or not tried (M9).** A low share of entries can mean that Juventus stopped the attacks, or that its opponents chose to sit back and attack less. The data cannot tell these apart.
- **Restarts are new possessions (M9).** An attack that reaches the final third often wins a corner or a throw-in, and StatsBomb counts the restart as a new possession. So the possession part also holds a little of the defending, and the share of entries a little of the number of set pieces. The check in section 6d leaves out the possessions that started in the final third.
- **Entries are seen through the events (M9).** A team counts as in the final third only when it has the ball there; a player who runs into it without the ball is not seen.
- **The goalkeeper in StatsBomb's xG (M10).** League-wide, StatsBomb's xG changes with the goalkeeper's position at the moment of the shot (D47). So "the weakest chances" of section 6 may count part of the goalkeeper's positioning as weak chances, and the replay then tests only the rest of the goalkeeper's work, and luck. My xG leaves the goalkeeper's position out (section 6e). But this position is also a sign of the situation: a goalkeeper far off the line usually means a one-on-one (D36).
- **A simple model, fitted on one season (M10).** In my xG, each input changes log(p ÷ (1 − p)) by the same amount wherever the shot is. League-wide, it predicts goals a little less well than StatsBomb's xG. It is fitted on this season's shots only, so it adds up to about this season's goals, while StatsBomb's xG adds up to fewer (D47). For the same shots, my xG is therefore a little higher on average, which makes "far fewer than my xG" a little more likely.
- **One more test (M10).** The replay with my xG asks the question of section 6 again, with another xG, so it is one more chance that "far fewer" shows up by luck alone. If the two xG give different results, both are shown (section 6e).
- **Checked on one computer (M11).** The rerun from a clean start was checked on Windows, on the computer where the project was built. On another computer, the PDFs depend on its browser and fonts, and the last digits of a number or the drawing of a chart could also come out differently, so some files might not be the same byte for byte (D51).
- **One more test (M12).** The goalkeeper part is judged at 5% too: with the 9 tests before it, up to 50% (10 × 5%) for the tests after section 6.
- **Where a saved shot was going is estimated (M12).** For a saved shot, StatsBomb records where the goalkeeper stopped it, not where it would have crossed the goal line. So the side is carried on along a straight line, and the height is kept as recorded. A shot that dips or curls, or one saved far in front of the goal, is placed less exactly.
- **What the post-shot xG does not know (M12).** The data does not say how hard a shot was struck or how late it changed direction, for example after a touch off a defender. So these end up in the goalkeeper part.
- **What the goalkeeper makes the shooter do (M12).** A goalkeeper who stands well can make shooters aim wide or shoot at him. This shows in the shots part, not in the goalkeeper part, so the goalkeeper part can be smaller than all of the goalkeeper's work.
- **Each team against its own league (M13).** The leagues differ: for example, La Liga had fewer shots per match than Serie A, but with a higher xG per shot (D59). So each team is compared with the average of its own league, and "weaker chances" means weaker than in its own league, not weaker than Juventus's.
- **Three matches missing (M13).** The open data has 377 of Ligue 1's 380 matches. One of the three missing is Paris Saint-Germain's (away at Saint-Étienne). Every measure is per match.
- **Chosen with all goals, split without penalties (M13).** The best defence of each league is chosen by all the goals it conceded, as in a league table. The split and the judgements leave penalties out and count own goals apart, as in section 6.
- **Fifteen more judgements (M13).** Three for each of the five teams, each at 5%: for one team, the chance that at least one of its three is supported by luck alone can be up to 15%.
- **StatsBomb's xG in each league (M13).** In each league, StatsBomb's xG added up to fewer goals than were scored, by a different amount (D59). The split compares each team with its own league's goals per xG, but the replay compares goals with xG itself, as in section 6. The check of section 6g matches xG to each league.
- **A yes-or-no label (M13).** "The same way as Juventus" needs three judgements. A part close to the 5% line can change the label, so the shares and the exact chances are shown next to it.
- **Data terms:** the data is provided "as is" and StatsBomb can stop the service at any time. Raw data must not be shared (see `docs/statsbomb_terms.md`).
- **Explaining AI-written code:** each step ends with a short walk-through of the key lines, so I can explain every calculation.
- **Time:** other commitments in January–February come first, so the MVP is small and planned for mid-December.

## 9. How we work

- Small steps. Each step ends with a 3-line summary, what the output means, and a walk-through of the key lines.
- I decide the theme, the scope and the deliverables. Pushing to GitHub, making the repo public and deleting files need my explicit OK.
- Every decision goes into DECISIONS.md.
