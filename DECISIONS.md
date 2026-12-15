# Decisions log

Every important decision in this project: the date, the options I considered, my choice and the reason.
The code is written with an AI coding assistant (Claude Code). The decisions below are mine.

---

## D1 · 2026-11-18 · Theme and question

**Options**
- A. Juventus 2015/16: why did they concede so few goals? (shots and xG conceded, all 20 teams)
- B. AS Roma 2015/16: what changed when Spalletti replaced Garcia in January? (before vs. after)
- C. Napoli 2015/16 under Sarri: what made their passing different? (pass maps, pass networks)
- D. Player positioning, linked to my earlier research. It needs StatsBomb "360" data, which Serie A 2015/16 does not have.

**Choice:** A

**Reason:** It is the clearest question for non-technical readers, it starts with a data check (rebuilding the goals-conceded figure from raw events), and the story works whatever the result is. A quick look at the open data before planning showed a full season for Serie A 2015/2016 (`competition_id` 12, `season_id` 27). The repo's own data checks will confirm the counts (M2).

## D2 · 2026-11-18 · One-page story (draft)

**Choice:** Question → Hypothesis → Verification → Implication, as written in PLAN.md section 2.

**Reason:** The hypothesis can fail, so the test is honest. Two weak points were found after the draft and will be fixed before the analysis: there was no rule for "far fewer goals than xG" (PLAN.md, O1), and possession could also explain fewer shots conceded (O2).

## D3 · 2026-11-18 · Main readers

**Options:** non-technical readers first (for example HR and business consultants) · technical readers first · one type of company first

**Choice:** Non-technical readers first. Technical detail stays in the repo (code, data checks, this log).

**Reason:** Most people who read the one-page summary will not be technical.

## D4 · 2026-11-18 · Time and roles

**Options:** about 4–5 hours per week (enough for the original timeline) · about 10 hours per week

**Choice:** About 10 hours per week. The AI assistant writes most of the code; I decide what to do, check the results and write the interpretation. The extra time is used to finish earlier, not to add scope.

**Reason:** My strength is deciding what to check and explaining it. Risk: I must still be able to explain the key calculations, so every step ends with a short walk-through of the key lines of code.

## D5 · 2026-11-18 · Format of the deliverables

**Options**
- A. Numbered scripts + README: one command reruns everything and writes the results table
- B. Notebook first: one Jupyter notebook with text, code and charts
- C. A + a small web app

**Choice:** A

**Reason:** Every number in the README can be traced back to code, and a rerun gives the same numbers. The order of the scripts (download → checks → metrics → charts) is also the order of the explanation. With B it is harder to guarantee a clean rerun. C costs the most time for little value to non-technical readers; it may be reconsidered in January if there is time.

## D6 · 2026-11-18 · Project folder and repository name

**Options:** a local folder · a folder on Google Drive

**Choice:** A local folder outside cloud sync. Repository name: `juventus-defence-2015-16`.

**Reason:** The raw event data is large (about 1.2 GB, a rough estimate from 8 of the 380 files) and does not need syncing, and git folders on a synced drive can break. GitHub is the backup, and the data can be downloaded again at any time. The name says what the project is about.

## D7 · 2026-11-18 · How the README states the AI assistance

**Options:** name the tool (Claude Code) · write only "an AI coding assistant"

**Choice:** Name the tool. README text:

> **How this was built.** The code was written with an AI coding assistant (Claude Code). The question, hypothesis, data checks, chart choices and interpretation are mine. Every decision is logged in DECISIONS.md, with the options I considered and the reason for my choice.

**Reason:** Being specific is more honest, and this log shows which parts are my work.

## D8 · 2026-11-18 · Language of the documents

**Options:** simple English · Japanese · both

**Choice:** Simple English for PLAN.md, DECISIONS.md, the README, code comments and chart text. The one-page summary is in English and Japanese.

**Reason:** The README is in English, so the decision log it links to should be readable by the same people.

## D9 · 2026-11-18 · Plan and timeline approved

**Options:** the first timeline (MVP by 31 Dec, public repo around 10 Jan, polish by about 10 Feb) · an earlier timeline (MVP by 13 Dec, public repo around 20 Dec, polish by 31 Jan, no new work in February)

**Choice:** The earlier timeline, and PLAN.md as written on 2026-11-18.

**Reason:** About 10 hours per week is enough to finish earlier. The repo can then be shown from late December, and other commitments in February come first.

## D10 · 2026-11-18 · Name and email in public commits

**Options:** name: GitHub username · real name · the current computer-wide setting; email: GitHub's no-reply address · my personal address; an AI co-author line in commit messages: yes · no

**Choice:** Real name "Masaki Takakuwa", my personal email address, and a "Co-Authored-By: Claude" line in commit messages.

**Reason:** Interviewers can connect the commits to me, and the co-author line matches how the README states the AI assistance (D7). Trade-off accepted: the email address is visible in the public history.

## D11 · 2026-11-18 · Automatic tests

**Options:** tests for the 3–4 key calculations only (about +2 hours) · tests for almost every function (about +4–5 hours) · no tests, only the data checks

**Choice:** Tests for the key calculations only, for example: "in a small hand-built match with 2 goals from shots and 1 own goal, the code counts 3 goals".

**Reason:** The data checks show that the data agrees with the final scores, but they cannot catch every mistake in a calculation (for example, adding up xG the wrong way). A few small tests, where the right answer is known in advance, show that each key calculation works, and they are easy to explain. Tests for every function would cost more time for little extra value.

## D12 · 2026-11-18 · How the data is downloaded and read

**Options:** save the original JSON files unchanged in `data/raw/` and read them with pandas · use the `statsbombpy` library

**Choice:** Save the original files unchanged, and record a fingerprint of each file (a SHA-256 hash: a short code that changes if even one character of the file changes). `statsbombpy` is no longer used.

**Reason:** The original files stay on my computer, so every rerun uses exactly the same data, even offline, and anyone can check that they have the same files by comparing the fingerprints. It also removes the risk that `statsbombpy` does not work with pandas 3. The cost is a little more code.

## D13 · 2026-11-18 · Data checks confirmed

**Options:** the 7 checks proposed in PLAN.md section 5 · the same without checks 5 and 7 (no comparison with a source outside StatsBomb)

**Choice:** All 7 checks, as written.

**Reason:** Checks 5 and 7 compare StatsBomb with an independent public source. This is the most convincing part of the checks, and it costs only about 1 hour (typing in the final table and checking it).

## D14 · 2026-11-18 · Source of the reference final table (checks 5 and 7)

**Options:** the Lega Serie A website (official) · Wikipedia (a fixed version of the page) · the Lega Serie A website, cross-checked with a second copy from RSSSF (a well-known archive of football results)

**Choice:** The Lega Serie A website, cross-checked with RSSSF.

**Reason:** The league's own table is the strongest reference. A second, independent copy costs about 30 more minutes and makes a typing mistake in the reference even less likely. The league website does not put the season in its address (the season is chosen in a menu), so the steps to reach the table and the date it was read are saved with it.

## D15 · 2026-11-18 · How the data is downloaded and checked (M2 work plan)

**Options:** the work plan as proposed by the AI assistant · changes to it

**Choice:** The plan as proposed. Its main points:
- Every file is downloaded from one fixed version (a commit) of StatsBomb's open-data repository, not from the latest version, so a rerun gets exactly the same files.
- Downloads use Python's built-in tools, with no extra library.
- Check 2 also checks that every team met every other team once at home and once away.
- League tables are compared team by team, not by position, because Serie A breaks ties on points with head-to-head results.
- If any check fails, the run stops before the analysis.

**Reason:** A rerun gives the same files and the same numbers, and each check is easy to explain.

## D16 · 2026-11-18 · GitHub repository: private until M5

**Options:** a private repository now, made public at M5 · a public repository now

**Choice:** A private repository now. It becomes public at M5, after the README and the StatsBomb logo are in place, and only after my explicit OK.

**Reason:** GitHub keeps a backup and the history from now on. Going public now would need a README with the StatsBomb credit and logo first (the data terms ask for them on published analysis), and my portfolio site lists my latest public repositories automatically, so an unfinished repository would appear there.

**Update (2026-11-18):** the repository was made public on this date, after my explicit OK, once the README, the one-page summaries and the StatsBomb credit and logo were in place (M5).

## D17 · 2026-11-18 · Rule for "far fewer goals than xG" (O1)

Decided before any xG number was calculated for the analysis.

**Options:** replay the season 10,000 times, letting each shot conceded become a goal with a probability equal to its xG (fixed random seed); "far fewer" if fewer than 5% of the replays end with as few goals as Juventus really conceded · only the rank of goals minus xG among the 20 teams

**Choice:** The replay. The rank of the 20 teams is still shown as a picture.

**Reason:** The replay answers the real question: could the gap be just chance? A rank cannot. "We replayed the season 10,000 times" is also easy to explain. Limitation: one season is too short to detect a small gap, so "within chance" does not prove that there was no luck.

## D18 · 2026-11-18 · Penalties and own goals in the comparison with xG (O3, O4)

**Options:** leave both out (results with penalties shown as a check, own goals counted separately) · keep penalties and leave out own goals · keep both

**Choice:** Leave both out of the main comparison. Results with penalties are shown as a check, and own goals are counted separately.

**Reason:** A penalty is a rare, very high-xG chance, so a few kicks could decide the result; analysts often leave penalties out of xG for this reason. Own goals are not shots and have no xG, so counting them as goals would make the comparison unfair.

## D19 · 2026-11-18 · Possession as another explanation (O2)

**Options:** add shots and xG conceded per 100 opponent possessions as a check · only mention possession as a limitation

**Choice:** Add them as a check. The main numbers stay per match.

**Reason:** "Did they concede few shots only because they kept the ball?" is the most likely question about this analysis, and the check answers it with numbers. Cost: about 2 hours, and a short explanation of how possessions are counted.

## D20 · 2026-11-18 · Analysis rules confirmed before any result

**Options** for the first part of the hypothesis ("the fewest and weakest chances"): supported only if Juventus is 1st of the 20 teams · supported if Juventus is in the top 3

**Choice:** Only if Juventus is 1st. The whole of PLAN.md section 6 is confirmed, including these proposals by the AI assistant:
- add xG per shot conceded, to test "the weakest chances" (the first plan had no measure of the quality of each chance);
- leave penalties out of all the main numbers, not only out of the comparison with xG;
- test Juventus only; the other 19 teams are the comparison;
- possession: "does not explain the low numbers" only if Juventus is also 1st on both per-possession measures;
- if a rule must change after the results are seen, show the result of the planned rule too, and log the reason here.

**Reason:** The hypothesis says "the fewest" and "the weakest", so only first place matches its words. Fixing every rule before calculating means that the results cannot shape the rules.

## D21 · 2026-11-18 · The three charts (M4)

**Options**
- A. (1) a scatter plot of shots conceded per match against xG per shot conceded; (2) goals minus xG for all 20 teams; (3) the 10,000 replays of Juventus's season
- B. bar charts of (1) shots conceded per match and (2) xG per shot conceded; (3) the replays
- C. as A, but (1) is a map of where the shots against Juventus and Napoli came from

**Choice:** A

**Reason:** Chart 1 shows both parts of "the fewest and weakest chances" in one picture. Chart 2 is the picture of all 20 teams promised in D17. C would add a claim that was not fixed before the results (where the shots came from), and more work.

Choices made by the AI assistant, listed here for my review:
- Juventus in orange and the other 19 teams in grey. The two colours were checked for colour-blind readers.
- Each title states the finding, and every number on a chart is read from the results tables. If a result changes, the chart script stops instead of keeping a title that no longer fits.
- The charts ignore personal matplotlib settings and use the font that comes with matplotlib, so they look the same on every computer.
- mplsoccer (for drawing pitches) is not needed, so it was taken out of `requirements.txt`.

## D22 · 2026-11-18 · StatsBomb logo on every chart

**Options:** the logo and "Data: StatsBomb" on every chart · the logo only in the README and the one-page summary

**Choice:** On every chart.

**Reason:** The user agreement asks for the logo on published analysis (1.4), and a chart can be shared on its own. The logo file comes from the same fixed commit of the open-data repository as the data. Like the data, it is downloaded by `src/01_download.py` and not committed.

## D23 · 2026-11-18 · How the numbers get into the README and the one-page summaries (M5)

**Options**
- A. The text is written by hand, with a placeholder wherever a number goes. `src/05_report.py` fills in every number from the results tables and writes the README and the summaries.
- B. The README is written by hand, with the numbers copied from the tables, and a test compares them.

**Choice:** A

**Reason:** No number in the text is typed by hand, so a rerun can never leave an old number behind. Like the chart script, `05_report.py` stops if a result is no longer the one that the text was written for. The cost: the README is changed in its template, not in `README.md` itself.

Choices made by the AI assistant, listed here for my review:
- The templates are in `templates/`. `05_report.py` writes `README.md`, `docs/summary_en.md` and `docs/summary_ja.md` from them.
- `05_report.py` also stops if a template contains a typed number: a digit outside a placeholder, except in a few names and units that are not results (the season "2015/16", the repository name, "per 100 possessions").
- The one-page summaries name me as the author. My real name is already public in the commits (D10).
- The README shows StatsBomb's logo from the same fixed commit of the open-data repository, because the logo file is not committed (D22).

## D24 · 2026-11-18 · The implication

**Options:** a lesson about football and a lesson for data work (two sentences) · the football lesson only · the data-work lesson only

**Choice:** Both sentences:

> Judge a defence by the quality of the chances it allows, not only by how many shots or goals it concedes.
>
> Before explaining a headline number, break it into its drivers: Juventus's record came from very few shots and the weakest chances in the league, and luck is not needed to explain it.

**Reason:** The first sentence is for readers who know football. The second shows a habit that any data work needs: before explaining a headline number, break it into what drives it.

**Changed on the same day, before anything was published (my choice, after the AI assistant pointed out the problem).** The first wording of the second sentence was "Juventus's record came from the weakest chances, not the fewest shots". It could be read as if the number of shots did not matter, but Juventus allowed the 2nd fewest shots, only 2 more than Napoli in the whole season. The new wording names both drivers. The results and the verdicts did not change.

## D25 · 2026-11-18 · How the one-page summaries become PDFs

**Options**
- A. Add Python-Markdown (a widely used library) to turn each summary into a web page, and print the page with Microsoft Edge or Google Chrome, without opening a window.
- B. No new library: write the text of the summaries in HTML.
- C. No PDF: only the summaries on GitHub, printed by hand when needed.

**Choice:** A

**Reason:** The summaries stay easy to edit as Markdown, and `run_all.py` makes the PDFs like every other output. The version of the library is fixed in `requirements.txt`.

Choices made by the AI assistant, listed here for my review:
- `src/06_pdf.py` stops if a summary does not fit on one A4 page.
- A PDF stores the time when it was printed. A new print is compared with the old PDF without those times, and the old file is kept if nothing else changed, so a rerun does not change the PDFs.
- If neither browser is found, the step is skipped with a message. The Markdown summaries are still written.
- Each print uses a new, empty browser profile, so my own browser (settings, history, sign-ins) is not touched.

## D26 · 2026-11-18 · Talk track and practice for interviews (M6)

**Options**
- A. The minimum: a 1-minute and a 5-minute explanation in Japanese, and about 15 likely questions with answers (about 5 hours).
- B. A, plus a short link from the project to each kind of job I apply for, and the 1-minute explanation in English (about 8 hours).
- C. B, plus 3 practice interviews with the AI assistant as the interviewer (2 in Japanese, 1 in English), and a 10-second test of chart 1 with 1–2 people who do not work with data (about 12 hours).

Who writes first: the AI assistant writes an outline (the order of the points and the numbers to use), and I write the sentences in my own words · the AI assistant writes a full draft and I edit it · I write everything and the AI assistant only checks it.

Deadline: 2026-12-13 · the 1-minute explanation and the main answers by 2026-12-06, the rest by 2027-01-31 · 2027-01-31 (the first plan).

**Choice:** C. The AI assistant writes the outline, and I write the sentences. Deadline 2026-12-13.

**Reason:** In an interview, what counts is whether I can say it in my own words, and only practice shows where I get stuck: for example, "Did you write the code yourself?" (the README says that an AI assistant wrote it, D7). Writing the sentences myself also shows what I do not understand yet. I need the talk track earlier than the first plan's date, and M5 finished about a month early, so the time is there now, before my other commitments in January and February. The 10-second test checks a goal in section 1 of PLAN.md (each chart can be understood in 10 seconds), which no real reader has tested yet. This adds to the first plan for M6, but it uses the time saved, and the deadline moves earlier, not later.

Choices made by the AI assistant, listed here for my review:
- The talk track is not in this repository. It names the companies I apply to, so it stays in a folder that git ignores.
- The talk track uses only numbers that are also in the README, so a reader can check every number I say in an interview.
- Order: the 1-minute explanation first (it is needed in any interview), then the likely questions, then the 5-minute explanation and the job links, and last the practice interviews and the 10-second test.

**Changed on the same day (my choice).** The AI assistant writes a first draft of each text, and I correct it. The AI assistant pointed out the risk: a text that is not in my own words can sound learned by heart. The practice interviews check that I can say the points in my own words, without reading.

## D27 · 2026-11-18 · Charts on a phone, and the rules of the 10-second test (M6)

**What was checked.** The public pages were opened 375 pixels wide, like a small phone. In the README, GitHub shows each chart 309 pixels wide, so the text of a chart is 7 to 13 pixels high (the README's own text is 16): small, but readable without zooming. This is a little smaller than `src/04_charts.py` expected (about 340 pixels). In the one-page summaries, the two charts were side by side, each 151 pixels wide, with text of 3.5 to 6.3 pixels: not readable without zooming.

**Options**
- README charts: keep them as they are · make the text larger and draw the charts again.
- Summary charts: on GitHub, show them one below the other at full width, and keep them side by side in the PDF · keep them as they are (the PDF is the main form of the summary, and on GitHub a chart can be tapped to open it).

**Choice:** Keep the README charts. Show the summary charts one below the other on GitHub, and keep them side by side in the PDF.

**Reason:** Interviewers will mostly see the README on a computer or the summary on paper, and the README charts can be read on a phone. The summary charts could not be read on a phone at all, and the fix does not change the PDF: the new print is the same as the old one, except for the time it was printed.

Choices made by the AI assistant, listed here for my review:
- The summaries now show the charts as Markdown pictures. `src/06_pdf.py` makes them 49% wide when it prints, so the PDF did not change.
- The comment in `src/04_charts.py` now gives the measured width (309 pixels) instead of the expected one. The charts did not change.

**Rules of the 10-second test, fixed before the test (D26).** 1–2 people who do not work with data, have not seen the chart and can read simple English look at chart 1 for 10 seconds. Then, without looking, they say in a few words what it shows.
- Pass: they say, in any words, that the shots Juventus allowed were the least likely to go in (the weakest chances).
- Partly: they only say that Juventus stands out or defends well, without the quality of the shots.
- Fail: they cannot say, or they read it wrongly (for example, "Juventus faced the fewest shots": they faced the 2nd fewest).

If anyone does not pass, I decide whether to change the title or the axis names, and the change is logged here. The names of the people are not written down.

**Changed on the same day, after checking GitHub (my choice, after the AI assistant pointed out the problem).** On a computer, GitHub then showed the two summary charts one below the other at full width (911 pixels each), so the summary page became very long. Now each chart is 440 pixels wide, so that the two charts are side by side on a computer, about as before, and one below the other on a phone, where GitHub shrinks each chart to the width of the screen. The PDF still did not change.

**Changed again on the same day, after checking more window widths (my choice, after the AI assistant pointed out the problem).** In a window 1,280 pixels wide, GitHub showed the list of files on the left, so the text of the page was only 846 pixels wide, and the two 440-pixel charts were one below the other there. Now each chart is 410 pixels wide: the two charts and the space between them need 824 pixels. This was tested on GitHub's page before the change: the charts were side by side in windows 1,280 and 1,440 pixels wide. In a narrower window with the list of files open, they are still one below the other (for example 1,200 pixels, where the text is 766 pixels wide). The PDF still did not change.

## D28 · 2026-11-19 · Correction: where the other players were is known at each shot

**What was found.** While looking for the next analysis, the AI assistant counted what StatsBomb's event data contains. For almost every shot, it also records where the players were at the moment of the shot (StatsBomb's "freeze frame"; not always every player). So the limit written in the README, the one-page summaries and section 8 of PLAN.md ("the data shows what happened on the ball, not where the other players were") was wrong. No result changes: the analysis did not use these positions.

**Options**
- Correct the sentence now.
- Correct it later, together with the next analysis, which may use these positions.

**Choice:** Correct it now.

**Reason:** The pages are public, and a reader who knows StatsBomb's data would notice the mistake. The new sentence says that the data shows where the other players were only when a shot was taken.

Choices made by the AI assistant, listed here for my review:
- The new wording, in English and Japanese. The one-page summaries use a short form of it, so that they still fit on one page.

## D29 · 2026-11-19 · One level deeper: why were the chances weak? (M7)

**What happened.** After M5, I asked the AI assistant for ideas that would take the project to a higher level. It first counted what the data contains, league-wide and without looking at any team: the positions of the players at the moment of almost every shot (the freeze frame, D28), the same season of four other European leagues, and many defending events.

**Options**
1. Use the positions at the moment of each shot to explain why the chances against Juventus were weak (about 8–10 hours).
2. Build my own xG model, to check that the results do not depend on StatsBomb's model (about 10–12 hours, and a new library).
3. Compare the best defences of the five big European leagues of 2015/16 (about 15–20 hours, and about five times the data).

Also considered: pressing (where the ball was won back), and an interactive dashboard.

**Choice:** 1, as a new milestone, M7.

**Reason:** The project so far shows what was special about Juventus's defence (the weakest chances in the league), not why. Option 1 answers why, with data that the project already has, in the time available.

**When.** Options: M7 first (rules by 2026-11-22, results by 2026-11-29), then M6 from 2026-11-30 · M6 first, and M7 in December–January · both at the same time.

**Choice:** M7 first. M6 keeps its deadline (2026-12-13, D26), so it has two weeks instead of three. If M7 is not finished by 2026-11-29, M6 starts anyway.

**Reason:** The talk track can then include the answer from the start, and January stays free for my other commitments.

## D30 · 2026-11-19 · Rules of the second question, fixed before any result (M7)

**Options**
- How to answer the question: split the gap into "where" and "how", and count the defenders in the way · only count the defenders in the way and the space of the shooter (this cannot say how much of the gap each reason explains).
- How to judge each part: compare Juventus with random sets of team-matches, supported if fewer than 5% are as extreme · supported only if Juventus is 1st of the 20 teams.
- Frames with few players: use all of them, and check the result without the frames with fewer than 8 players · leave those frames out · use all of them, without a check.

**Choice:** Split the gap into "where" and "how", and count the defenders in the way. Judge each part against random sets of team-matches. Use all frames, with the check. The rules are in PLAN.md section 6b.

**Reason:** The split shows how much of the weak chances came from where the opponents shot, and how much from how hard their shots were, like breaking a business result into its drivers. Random sets of matches answer whether a difference could be chance, as the replays did in D17; a rank cannot. A frame with few players may show a fast counter-attack with few defenders back, so leaving those frames out would bias the result; the check shows whether they matter.

**My expectation**, written before any result: the where part and the how part are about the same size.

Choices made by the AI assistant, listed here for my review:
- The zones: 10 groups of the same size by distance, and 3 by angle inside each, made from the shots of all 20 teams.
- The goalkeeper is not counted as a defender in the way. The goalkeeper's position belongs to the goalkeeper's own play, which the first hypothesis keeps apart from how the team defended.
- Direct free kicks are left out of "defenders in the way", because the wall would count as defenders in the way.
- The distance to the nearest defender is shown, but not judged, so that there are no more tests.
- A random set is made of whole team-matches, so that the shots of one match stay together. The same random sets are used for all three parts and for the check.
- In the check, the zones stay the same, and the expected numbers are calculated again without the frames with fewer than 8 players.
- "About the same size" in my expectation means that each part is between a third and two thirds of the gap.
- The code stops if a non-penalty shot has no location or no freeze frame.

**Changed before the rules were committed (my choice, after the AI assistant pointed out a flaw in its own proposal).** The first version compared Juventus with random sets of 38 team-matches. But Juventus conceded fewer shots per match than the average team, so such a set has more shots than Juventus conceded, and its average varies less: Juventus's value would look less like chance than it is, and a part would be "supported" too easily. Now each random set is filled with whole team-matches until it has at least as many shots as Juventus conceded.

## D31 · 2026-11-19 · Details of the second question, decided while writing the code (M7)

The rules of PLAN.md section 6b were published before any of their numbers was calculated (D30). While writing the code, the AI assistant made the following choices, which the rules did not fix. All of them were made before the first results were calculated, and they are listed here for my review.
- The distance to the nearest defender is compared "in the same way" as the defenders in the way, so direct free kicks are left out of it too.
- Ranks: 1st is the value that helps the defence most, that is, the lowest where part, how part and distance to the nearest defender, and the most extra defenders in the way.
- The zones are cut at the values, so two shots at the same distance, or at the same angle in one distance group, are always in the same zone. So the zones have about the same number of shots, not exactly the same.
- A team-match in which a team conceded no shot is still one of the 760 team-matches.
- The random sets use the same fixed random seed as the replays (D17).
- The last team-match of a random set usually goes past Juventus's number of shots, so a random set has a few more shots than Juventus. This makes the comparison very slightly less strict. In `results/where_how_tests.csv`, every part is far from the 5% line, so this does not change any judgement.
- The code stops if a team's shots or xG per shot differ from step 3, which reads the same data in another way.
- The code is in `src/where_how.py` (tested in `tests/test_where_how.py`) and `src/03b_where_how.py`, which `run_all.py` runs between steps 3 and 4. The other scripts keep their names, because this file refers to them.

**A check outside the repository.** The AI assistant also counted the key numbers again with other methods: the zones with another tool, the defenders in the way with another way of testing whether a point is inside a triangle, and Juventus's parts straight from its shots. All of them matched. The first version of that check had its own mistake, for the one shot taken from the goal line outside the posts; the project's code was right.

## D32 · 2026-11-19 · The chart of the second question (M7)

Chosen after the results, as in D21.

**Options**
- A. a bridge chart: from the league's xG per shot to Juventus's, in two steps (where, then how)
- B. a scatter plot of the 20 teams, with the where part across and the how part up
- C. a bar chart of the extra defenders in the way, for the 20 teams
- For the defenders in the way (not supported): say it in the text of the README and the summaries · also draw chart C in the README

**Choice:** A, and the defenders in the way in the text only.

**Reason:** A shows the main result in one picture: Juventus's gap from the league splits into two parts of about the same size. Breaking a number into its drivers is a common way to explain a result. B compares the teams, but its axes ("the where part", "the how part") are hard to read for someone who does not know the method. C shows only the part that was not supported. With one chart, each summary can still fit on one page.

Choices made by the AI assistant, listed here for my review:
- The chart is `results/charts/4_where_how.png`. Grey is the league; orange is Juventus and its two parts. These are the two colours of the other charts, so no new colour was needed.
- The title uses the words of my expectation, "about the same size" (D30). The subtitle says that each part was the lowest of the 20 teams and unlikely to be chance, because the chart itself shows only Juventus. As for the other charts, the script stops if one of these results changes.
- `results/where_how_tests.csv` now also has the league's xG per shot (shown, not judged), so every number on the chart is read from the results tables. Nothing else in the tables changed.
- The value of each step is at the end it moves to (on the left of the bar), and each total is at the end of its bar. In the sketch I chose from, the values of the steps were on the right.

## D33 · 2026-11-23 · The second question in the README and the one-page summaries (M7)

**Options** for the one-page summaries, which must still fit on one page (before this change, about 4 more lines of English and 3 of Japanese fitted):
- A. put chart 4 in place of chart 3 (the replays): charts 1 and 4 side by side. Chart 3 stays in the README, and the summaries still give its result in words
- B. words only: charts 1 and 3 as before, and chart 4 only in the README
- C. charts 1, 3 and 4 side by side (each smaller, so the text on the charts is very small in print)

For the README: a new section after "What I found" · one more paragraph in "What I found", with chart 4 next to the other charts.

**Choice:** A, and a new section in the README.

**Reason:** The two charts of a summary now tell one story: Juventus allowed the weakest chances (chart 1), and why they were weak (chart 4). The result of the replays is still in the text, and its chart is in the README. A section of its own shows that the second question had its own rules, fixed before its results.

Choices made by the AI assistant, listed here for my review:
- Each summary gets one more point under "What the data shows" and one more sentence under "Limits": what "how" means (everything that is not the place, so not only how Juventus defended). The README gets the new section, one more sentence in "Short answer" and in "So what", and two more limitations: what "how" means, and the chance that one of the new tests is supported by luck alone (the most it can be, from the rules).
- To keep the Japanese summary on one page, it is shorter in two places: the note on xG no longer says that xG comes from StatsBomb's model (the limits still say so), and the data checks give one example instead of two. The new point in the English summary was written short for the same reason.
- The Japanese limits said 「運がなかった」, which can be read as "they were unlucky". It now says 「運が関係なかった」 ("luck played no part"), the meaning of the English summary.
- `src/05_report.py` reads every number of the new text from `results/where_how_tests.csv`, `results/where_how_teams.csv` and `src/config.py`. As for the first question, it stops if a result that the text describes changes.
- Room left at the bottom of each page, measured by printing with Edge on my computer: about 3 mm in English and 6 mm in Japanese. On a computer with other fonts, a summary may not fit; the PDF step then stops and says so.

**Changed on 2026-11-24, after checking GitHub (my choice, after the AI assistant pointed out the problem).** GitHub lines up two pictures side by side at the bottom. Chart 4 is shorter than chart 1, so on a computer it started 68 pixels lower, and the titles of the two charts were not at the same height. (Chart 3, shown there before, is about as tall as chart 1, so this did not show.) The PDF already lines them up at the top (`src/06_pdf.py`). Options: line up the tops on GitHub too · leave it. Now both charts in each summary have `align="top"`, which GitHub keeps, so their tops line up on GitHub as well. The PDF did not change.

## D34 · 2026-11-25 · The talk track and the practice move out of this plan (M6)

**What happened.** I prepare and practise for interviews on my own, and I ask the AI assistant when I have a question.

**Choice:** M6 leaves this plan. The talk track, the links to each kind of job I apply for, and the practice interviews are mine, outside this repository. The AI assistant answers when I ask, and does not start this work by itself.

**Reason:** This work already happens on my own, so the plan no longer schedules it.

Choices made by the AI assistant, listed here for my review:
- The 10-second test of chart 1 (D27) leaves the plan with M6. I can still do it on my own, with the rules of D27.

## D35 · 2026-11-25 · Two levels deeper: what is the how part made of? (M8)

**What happened.** After M7, I asked to take the project deeper. As before D29, the AI assistant first counted league-wide numbers only, without looking at any team.

**Options**
1. Split the how part of M7 by the kinds of shots: headers, pressure, the kind of the last pass and the goalkeeper's position (about 8–10 hours).
2. Follow each possession of the opponents, to see where their attacks stopped: before the final third, before the penalty box, or before a shot (about 10–12 hours).
3. Build my own xG model, to check that the results do not depend on StatsBomb's model (about 10–12 hours, and maybe a new library).

**Choice:** 1, as a new milestone, M8.

**Reason:** The README says that what the how part is made of "was not tested". This is the next question a reader would ask, and the data to answer it is already in the project. The zones and the random sets of M7 can be used again, so it takes the least time.

**When.** Options: by 2026-12-13 · by 2026-12-20 · by the end of January.

**Choice:** by 2026-12-20 (the AI assistant suggested 2026-12-13): the rules by 2026-11-29, the results by 2026-12-06, a chart by 2026-12-13, and the README and the summaries by 2026-12-20. January stays free for my other commitments, as in D29.

## D36 · 2026-11-25 · Rules of the third question, fixed before any result (M8)

**What was looked at first**, league-wide only, with no team split out (with a script outside the repository):
- Headers are 14% of the non-penalty shots, and their xG is on average 7.4 points lower than the average of their zones. Most headers come after a cross (45%) or a corner (32%).
- Pressure goes with a lower xG, more for headers than for other shots: inside the zones, 3.6 points lower for headers and 0.8 points lower for other shots.
- Shots with the goalkeeper more than 3.3 yards off the goal line have an xG 5.4 points above the average of their zones. These are mostly one-on-ones, where the goalkeeper has to come out.

**Options**
- The kinds: headers, pressure and the kind of the last pass · headers and pressure only · headers, pressure and the goalkeeper's position (the examples that the README gives).
- The method: a straight-line model inside the zones, whose parts add up to the how part exactly · the averages of groups of zone × kind, with every order of the kinds tried and averaged (many groups would have very few shots, for example headers from far away).

**Choice:** headers, pressure and the kind of the last pass, with a straight-line model inside the zones. The rules are in PLAN.md section 6c.

**Reason:** The three kinds come straight from the event data, with clear definitions. The goalkeeper's position is left out: far off the line usually means a one-on-one, so its part would mix the kind of chance with the goalkeeper's positioning, and the first hypothesis keeps the goalkeeper's own play apart from how the team defended (D30). The straight-line model gives each kind its own part, the parts add up to the how part, and the order of the kinds does not matter. For a straight-line model, these parts are the SHAP values of the kinds, with the league's shots from the same zone as the baseline; SHAP values are a common way to explain what drives a model's output. Groups of zone × kind would need many extra rules for the groups with few shots.

**My expectation**, written before any result: the three kinds explain most of the how part (two thirds or more).

Choices made by the AI assistant, listed here for my review:
- The kinds of the last pass are sorted in the order of section 6c, so a corner that is also a cross counts as a corner. "Any other pass" is the reference, because it is the most common kind.
- A shot is a header when StatsBomb's body part is "Head"; every other body part counts as not a header.
- The model uses all the league's non-penalty shots, Juventus's too, as the zone averages of section 6b do. It has no constant term: inside each zone, the how part and every column already average zero.
- The same random sets, random seed and 5% line as in section 6b.
- In the check, the part of header × under pressure is split half and half, because a joint effect of two kinds cannot be given to one of them alone.
- "Most" in my expectation means two thirds of the how part or more, as D30 used thirds.
- The code stops if a shot's key pass cannot be found in the same match.
- Whether the one-page summaries show the result is decided after the results, as in D33. About 3 mm (English) and 6 mm (Japanese) of each page are left.

## D37 · 2026-11-25 · Details of the third question, decided while writing the code (M8)

The rules of PLAN.md section 6c were published before any of their numbers was calculated for any team (D36). While writing the code, the AI assistant made the following choices, which the rules did not fix. All of them were made before the first results for the teams were calculated, and they are listed here for my review.
- A shot's key pass must be a pass of the same match: the code stops if the linked event is missing, and also if it is not a pass. In the data, every key pass is a pass by the same team in the same match, so the code never stops here.
- StatsBomb marks a through ball in two ways (the mark "through ball", or the technique "Through Ball"); either one counts. In this data, the two always agree.
- StatsBomb's other kinds of pass, "Recovery" and "Interception", are open play, not set pieces.
- The code also stops if a kind of last pass is unknown, if a column of the model adds nothing to the others (for example a kind that no shot has), or if a column belongs to no part.
- The code stops if its zones or any team's how part differ from step 3b. Step 3b does not save its random sets, so the code also checks that its sets are the same: they must give the same shares as `results/where_how_tests.csv` for the where part and the how part.
- Ranks: 1st is the lowest part, the one that helps the defence most, as in D31. The rest also gets a rank, which is shown only.
- My expectation is met if the three parts together are at least two thirds of the how part, also if they are more than all of it (then the rest has the other sign). Only the model without header × under pressure is used for it.
- Shown, not judged: for each kind, the league's shots, their plain average how part and the coefficients (`results/how_kinds_league.csv`); for each team, how many more shots of each kind it faced per shot than the league's shots from the same zones (the columns that start with "extra_" in `results/how_kinds_teams.csv`). In the model without the check, a team's part is the coefficient × this number, added over the five kinds for the last-pass part.
- The share of the how part that the three parts explain is shown for Juventus only. For a team whose how part is close to zero, it would mean little.
- The code is in `src/how_kinds.py` (tested in `tests/test_how_kinds.py`) and `src/03c_how_kinds.py`, which `run_all.py` runs after step 3b.

**A check outside the repository.** The AI assistant also counted the key numbers again in other ways: the raw files read with other code, the zones made with another tool, the model fitted with one yes-or-no column per zone instead of subtracting the zone averages (this gives the same coefficients), and the parts, the random sets and the shares made again for all teams. All of them matched.

## D38 · 2026-11-25 · The chart of the third question (M8)

Chosen after the results, as in D21 and D32.

**Options**
- A. a bridge chart of Juventus's how part, in the same form as chart 4: the header part, the pressure part, the last-pass part and the rest
- B. the 20 teams: the three parts together, and the rest
- C. chart 4 made longer: from the league's xG per shot to Juventus's, through the where part, the three parts and the rest

**Choice:** A.

**Reason:** A shows the main result in one picture: the three kinds explain only a small share of the how part, and most of it is the rest. It has the same form as chart 4, so it reads as the next level of it. B compares the teams, but with 20 rows and parts of both signs it is hard to read on a phone, and the three parts together were not judged. In C, on the scale of chart 4, the header and pressure parts would be too thin to see.

Choices made by the AI assistant, listed here for my review:
- The chart is `results/charts/5_how_kinds.png`. All its bars are Juventus's, so all are orange, and a thin line marks zero. The how part as a whole is at the bottom, with the same name as on chart 4.
- The values are in percentage points of xG per shot, with two decimals: with one, the header and pressure parts would read 0.0. Each value is at the end its bar moves to, as on chart 4. The values of the rest and of the whole how part are in bold; those of the three kinds are not.
- The title gives the share of the how part that the three parts explain together (the row "my expectation" of `results/how_kinds_tests.csv`). The subtitle gives the share I expected (D36) and says that each of the three parts is within what chance can explain. As for the other charts, the script stops if one of these results changes. It also stops if the share is below zero, or if the four parts do not add up to the how part beyond rounding.

## D39 · 2026-11-27 · The third question in the README and the one-page summaries (M8)

Decided after the results, as PLAN.md section 4 planned for M8, and as in D33.

**Options for the README**
- A. a new section after the one of the second question: "Two levels deeper: what is the how part made of?"
- B. a short paragraph and chart 5 at the end of the section of the second question, with no new heading

**Options for the one-page summaries**
- A. no change: the third question only in the README
- B. the last sentence of the limits rewritten with the result of the third question, with no chart
- C. one more point in the list of results, with no chart

**Choice:** README A, summaries B.

**Reason:** In the README, a section of its own shows the three questions in the same form, each with its own rules fixed first. In B, two questions with different rules (sections 6b and 6c) would share one section. In the summaries, the old last sentence of the limits gave pressure and headers as examples of the how part, but the third question shows that they explain almost none of Juventus's how part, so that sentence had to change anyway. B says this, and that my expectation was not met, in about the same space. C would need about two more lines, and neither summary has that room. Chart 5 is not added to the summaries: it starts from the how part of chart 4 and is hard to read without it.

The README's section of the second question said that what the how part is made of, "for example the pressure on the shooter, headers, or the goalkeeper's position, was not tested". After the third question this was no longer true, so the sentence now points to the new section.

Choices made by the AI assistant, listed here for my review:
- The AI assistant drafted the text, and I read the draft before it went into `templates/`.
- The three parts are written with their sign and two decimals, as on chart 5. The other differences are written without a sign, with "less", as in the section of the second question. The shares of the random sets are whole percents, as for the defenders in the way.
- "Close to zero" means smaller than a tenth of the how part. "Most of it comes from fewer shots after a through ball" means: of the five kinds of last pass, the through ball has the largest piece (its coefficient times Juventus's extra share), and that piece is more than half of the last-pass part. The pieces come from the rounded values in the tables, and they are shown, not judged.
- The examples of what the rest may be (the goalkeeper's position, the type of shot, small differences of place inside a zone) come from the limitation "What 'how' means", and the text says that they are not tested.
- The text does not name decisions such as D36: a typed number in a template stops `src/05_report.py`. So the README says "before the results" instead, as in the section of the second question.
- `src/05_report.py` stops if one of the facts that the new text states in words is no longer true: for example, if one of the three parts becomes supported, if my expectation is met, or if the through ball is no longer most of the last-pass part.
- The room left at the bottom of each printed summary, measured as in D33: English about 3 mm (as before), Japanese about 1 mm (one more line).

## D40 · 2026-11-28 · The Japanese one-page summary, rewritten with the answer first

Decided after reading the Japanese summary again. No result changes, and the English summary and the charts stay as they are.

Read again, the Japanese summary was hard to follow:
- the answer came last: the order was question, hypothesis, results, and then the conclusion;
- some words were translated word for word from English, or made up ("許したチャンス", the chances allowed; "場所と状況", where and how; "一段深く", one level deeper);
- the labels got in the way: Juventus allowed the 2nd fewest shots of the 20 teams, but the label "not supported" made this look like a bad result;
- the conclusion ended with a general rule, not with what was found.

**Options**
- A. rewrite the Japanese summary: the answer first, then the evidence, how it was checked, and the limits, in plain Japanese. The English summary and the charts stay as they are.
- B. rewrite both summaries in this order.
- C. fix only the words of the Japanese summary, and keep its order and labels.

**Choice:** A.

**Reason:** The main problem was the order, not only the words: a reader had to reach the end to find the answer, so C would not fix it. The English summary reads naturally, and the README already starts with a short answer, so B would take about twice the time for little gain. The cost of A: the two summaries no longer have the same order, and the Japanese one is no longer a translation of the English one.

Choices made by the AI assistant, listed here for my review:
- The AI assistant drafted the text, and I read the whole draft before it went into `templates/`.
- Each point of the list starts with a short sentence in bold that says what was found, so that the bold sentences alone tell the story.
- The hypothesis that failed ("the fewest shots": Juventus was 2nd) is now said under "how it was checked", not as a label.
- The Japanese text calls an opponent's possession an "attack" (攻撃), the usual plain word. The README says "possessions".
- To fit on one page, the note on xG is one line: it no longer says that xG is calculated from many past shots from similar places and situations. The limits still say that xG is the value of StatsBomb's model.
- The line on who did what says the same as before (D7), in plainer words: the AI (Claude Code) wrote the code, and I decided the question, the hypothesis, the data checks, the choice of charts and the reading of the results.
- Three new values in `src/05_report.py`, so that the Japanese text can say shares in plain words: the name of the team with the second fewest goals in Japanese; "about once in N times" for the replays (1 ÷ the share, rounded; it stops if N would be under 2); and "about once in 1000 times" said once for both shares of the random sets of the second question (each share × 1000, rounded; it stops if the two are not the same number from 1 to 9).
- `src/05_report.py` stops if a fact that the new text states in words is no longer true: the team with the fewest shots is under 0.5 shots a match from Juventus; counted per 100 opponent possessions, Juventus drops to a lower place on shots; Juventus has the lowest xG conceded per 100 opponent possessions too; Juventus's opponents had the ball fewer times a match than the league average; and the where part and the how part are each 40% to 60% of the gap ("about half").
- The room left at the bottom of each printed summary, measured as in D33: English about 3 mm (as before), Japanese about 4 mm (about 1 mm before).

## D41 · 2026-12-02 · Why so few shots? (M9)

**What happened.** After M8 and the rewrite of the Japanese summary (D40), I asked to carry on with the work. As before D29 and D35, the AI assistant first counted league-wide numbers only, without looking at any team: how far the possessions went, step by step.

**Options**
1. Follow each possession of the opponents, to see where their attacks stopped: before the final third, or inside it, before a shot (about 10–12 hours). This was option 2 of D35.
2. Build my own xG model, to check that the results do not depend on StatsBomb's model (about 10–12 hours).
3. No new analysis: check that the project can be run again from the start on a clean computer, and polish it (about 3–4 hours).

**Choice:** 1, as a new milestone, M9.

**Reason:** Juventus conceded few goals because it allowed few shots and weak chances (PLAN.md section 6). M7 and M8 looked into the weak chances, but the few shots were explained only in part, by possession (D19). Option 1 asks where the opponents' attacks stopped, with data that the project already has.

**When.** By 2026-12-20, as the AI assistant suggested: the rules first (fixed on 2026-12-02, D42), the results by 2026-12-10, a chart by 2026-12-13, and the README by 2026-12-20. January stays free for my other commitments, as in D29.

## D42 · 2026-12-02 · Rules of the fourth question, fixed before any result (M9)

**What was looked at first**, league-wide only, with no team split out (with a script outside the repository):
- A team had the ball 99.5 times a match on average. 51.9% of these possessions reached the final third, and there were 0.252 non-penalty shots for each possession that did: 99.5 × 51.9% × 0.252 = 13.0, the league's non-penalty shots per match.
- How "reached" is counted matters: if the place of a pass that did not arrive, or of a defending event such as a duel, also counted, the share would be 62.3%.
- 17.6% of the possessions started in the final third (for example after a corner, a throw-in or a free kick near the goal, or a ball won high up the pitch), so they always reach it. Of the other possessions, 41.6% reached it.
- Two numbers of the published team table were also used: Juventus's opponents had the ball 90.1 times a match (the league: 99.5), and Juventus conceded 9.1 shots a match (the league: 13.0). So the possession part of section 6d was known before the rules were fixed: about 28% of Juventus's gap. My expectation below is about the other two parts.

**Options**
- The steps: three (the possessions × the share that reached the final third × the shots per possession that reached it) · four, with the share that reached the penalty box as well.
- The possessions: all of them, with a check without the possessions that started in the final third · only the possessions that started outside the final third.

**Choice:** Three steps, and all the possessions, with the check. The rules are in PLAN.md section 6d.

**Reason:** Three steps answer the question in one sentence: did Juventus stop the attacks before the final third, or near its own goal? A fourth step would add one more test, and its last step would mix in the shots from outside the box, so it would be hard to read. With all the possessions, the three parts add up exactly to the published gap (9.1 and 13.0 shots a match). Only the possessions that started outside the final third would leave out about 4 in 10 shots (for example those after a corner, or after a ball lost high up the pitch). The check uses only those possessions, to see whether the possessions that started in the final third change a judgement.

**My expectation**, written before any result: Juventus stopped the attacks mostly before the final third: the entry part is two thirds or more of the entry part + the shots-per-entry part.

Choices made by the AI assistant, listed here for my review:
- An entry counts only the places where the team with the ball had it (section 6d). A pass that did not arrive shows where the ball was meant to go, not where the team had it.
- The final third is x ≥ 80, the last third of StatsBomb's 120-yard pitch.
- The possession part is shown, not judged: it is measure 5 of section 6, already judged as possession (D19).
- The split uses logarithms, so that the three parts add up to the gap whatever the order. Changing the factors one at a time would give a different split for each order.
- Shots are counted as in measure 1, so every non-penalty shot of the opponents counts, also the 121 shots in the league (1.2%) taken while the other team had the ball. In the check, only the shots of the team with the ball count, because the check follows the possessions.
- A possession in which the team with the ball never had it in the sense of section 6d (1.8% of the league's possessions, with no shot) is not an entry, and counts as one that started outside the final third.
- The random sets are made as in section 6b (whole team-matches, 10,000 sets, the same random seed, 5%, one side), but each judgement fills its sets up to its own count: possessions for the share of entries, entries for the shots per entry. This follows the reason of D30.
- My expectation is met if the entry part ÷ (the entry part + the shots-per-entry part) is two thirds or more, as D30 used thirds. This also covers the case where the shots-per-entry part is above zero: the entry part is then more than all of the two together.
- "The league" means all 760 team-matches together, Juventus's too, as in sections 6b and 6c.
- The chart, and whether the one-page summaries show the result, are decided after the results, as in D32, D33 and D39.
- The limits that this question adds are in PLAN.md section 8, including the two more tests: up to 40% for the eight parts of sections 6b, 6c and 6d together.

## D43 · 2026-12-03 · Details of the fourth question, decided while writing the code (M9)

The rules of PLAN.md section 6d were published before any of their numbers was calculated for any team (D42). While writing the code, the AI assistant made the following choices, which the rules did not fix. All of them were made before the first results for the teams were calculated, and they are listed here for my review.
- The first place of a possession is the place of its first event, in the order of the file, that shows that the team with the ball had it. This place decides whether the possession started outside the final third (the check).
- The code stops if any team's opponent possessions or non-penalty shots conceded differ from step 3 (`results/team_metrics.csv`), which counted them in another way. They are the same for all 20 teams. It also stops if a possession belongs to a team that did not play in the match, or if a possession or a shot is not counted in any team-match.
- If a team had the same shots per match as the league, the logarithm of the ratio of shots would be zero. Then each part is the league's shots per match × the logarithm of its ratio: the limit of the rule as the two come together. The code stops if a factor is zero or not a number. Neither happens in the data.
- The code stops if the three parts of a team do not add up to its gap (beyond rounding).
- Ranks: 1st is the lowest value, the one that helps the defence most, for the possessions per match, the share of entries and the shots per entry. The parts get no rank: a part also depends on the size of the team's whole gap, so its rank could differ from the rank of its factor.
- The random sets are made with the function of section 6b, with the same seed and the same order of the 760 team-matches as in sections 6b and 6c, so their random orders are the same as there. The code checks that the four lists of sets (for the share of entries and for the shots per entry, with all the possessions and in the check) follow the same random orders and differ only in their lengths.
- A random set's share of entries and shots per entry are calculated like a team's: all its counts added, then divided.
- My expectation is judged with all the possessions only, not in the check. The rule of D42 is made for an entry part + shots-per-entry part below zero, which the published table showed before the rules were fixed, so the code stops if it is not below zero.
- Shown, not judged: the league's numbers (`results/entries_league.csv`); every team's three factors, gap and parts, with all the possessions and in the check (`results/entries_teams.csv`); and the share of each part in Juventus's gap (`results/entries_tests.csv`).
- The code is in `src/entries.py` (tested in `tests/test_entries.py`) and `src/03d_entries.py`, which `run_all.py` runs after step 3c. Step 3d reads the raw files itself, so `src/sbdata.py` and the outputs of the other steps do not change.

**A check outside the repository.** The AI assistant also counted the numbers again in another way: every event of the season put into one table, with the rules of section 6d applied column by column; the parts with another formula (the gap × the logarithm of each ratio ÷ the sum of the three logarithms); the ranks by counting the teams with a lower value; and the random sets drawn once from the seed and cut where the running count reaches Juventus's count. All of them matched the tables, for every team and for both ways of counting.

## D44 · 2026-12-03 · The chart of the fourth question (M9)

Chosen after the results, as in D21, D32 and D38.

**Options**
- A. a bridge chart in the same form as charts 4 and 5: from the league's non-penalty shots conceded per match to Juventus's, through the possession part, the entry part and the shots-per-entry part
- B. the 20 teams as dots: the share of entries across and the shots per entry up, with lines at the league's values
- C. a funnel: the opponents' possessions, entries and shots per match, for the league and for Juventus

**Choice:** A.

**Reason:** A shows the answer to the question in one picture: how much of Juventus's gap in shots each of the three steps explains. It has the same form as charts 4 and 5, so it is read in the same way. B shows where Juventus stands among the 20 teams on the two values that were judged, but not the possession part or how the gap is split. C has the plainest numbers, but it does not show how much each step explains, and its entries per match also hold the effect of the number of possessions. What B would add, that Juventus was not the lowest on either judged value, is in the subtitle of A.

Choices made by the AI assistant, listed here for my review:
- The chart is `results/charts/6_entries.png`. Grey is the league; orange is Juventus and its three parts, as on chart 4. It shows the split with all the possessions; the check (only the possessions that started outside the final third) is in the tables only.
- The title says that Juventus was lower at each of the three steps, and the script stops if any of the three parts is zero or above. The subtitle gives the three steps as a product, Juventus's ranks among the 20 teams on the two judged values, and that both are lower than chance can explain. The ranks are read from `results/entries_tests.csv`, and the script stops if either judgement changes.
- My expectation (D42) is not on the chart: with it, the subtitle would be seven lines long, too many for a phone. The README gives it.
- The values are in shots per match, with one decimal. The script stops if the three parts do not add up to the gap beyond rounding, if the league's value plus the gap is not Juventus's value, or if the values as shown, with one decimal, do not add up. Juventus's value is read from `results/entries_teams.csv`, the others from `results/entries_tests.csv`.
- The names of the rows use the words of the subtitle. The x axis has a tick every 2 shots.

## D45 · 2026-12-03 · The fourth question in the README, not in the one-page summaries (M9)

Decided after the results, as PLAN.md section 4 planned for M9, and as in D33 and D39.

**Options for the README**
- A. a new section after the one of the third question: "Why so few shots?"
- B. the same section right after "What I found", before the sections on the weak chances

**Options for the one-page summaries**
- A. no change: the fourth question only in the README
- B. the point on possession rewritten with the result of the fourth question, in the same number of lines
- C. one more point in the list of results, with another sentence cut

**Choice:** README A, summaries A.

**Reason:** In the README, A keeps the questions in the order in which they were asked, each with its own rules fixed first, and leaves the headings and links as they are. B would read in the order of the answer (few shots, then weak chances), but it would push the strongest result further down (the weak chances, with both of their parts the lowest of the 20 teams), and it would break the flow from "one level deeper" to "two levels deeper". In the summaries, unlike in M8 (D39), the new results make no sentence wrong: the point on possession already says that possession explains part. The room left at the bottom of each printed summary, measured as in D33, is less than one line (English about 3 to 4 mm, Japanese about 4 to 5 mm). So B would squeeze the point on possession into one line in English and two in Japanese, and the result per 100 possessions (section 6) would leave the summaries; C would need another sentence to be cut.

Choices made by the AI assistant, listed here for my review:
- The AI assistant drafted the text, and I read the draft before it went into `templates/`.
- The new section has the same form as those of the second and third questions: the question, the link to the rules fixed first, the method, a paragraph for each part, my expectation, the check, the chart and the tables. The Short answer and the So what each get one sentence, and the paragraph on possession in "What I found" a link to the new section.
- Shots per match have one decimal, as on chart 6. The shares of the gap are whole percents, and the shares of the random sets have two decimals, as for where and how. `src/05_report.py` stops if the values as shown do not add up: the league's value minus Juventus's must be the gap, and so must the sum of the three parts, and the three shares of the gap must add up to 100%.
- "Two ways to few shots" compares Juventus with Napoli, the team that faced the fewest shots. It was seen after the results, so it is shown, not judged. "Mostly in one step" uses the same two thirds as my expectation (D42).
- The limitation on the number of tests now counts the tests of the second, third and fourth questions: 8, so the chance that at least one of them is supported by luck alone can be up to 40%. It also says which supported parts would pass a stricter rule that allows for the 8 tests (5% ÷ 8, about 0.6%): where, how and the share of entries would, and the shots per entry would not. This is a note on the limits, not a new rule: no judgement changes.
- Two limitations of PLAN.md section 8 (D42) are added to the README: "Stopped, or not tried" and "Restarts are new possessions". "Event data only" gets one more sentence: a team counts as in the final third only when it has the ball there.
- `src/05_report.py` stops if one of the facts that the new text states in words is no longer true: for example, if either judgement changes, if one of the three parts is zero or above, if the possession part is half of the gap or more, if Napoli no longer has the lowest share of entries, or if a supported part would pass, or fail, the stricter rule in another way.

**A check outside the repository.** The limitation "Restarts are new possessions" says that StatsBomb starts a new possession at every corner, throw-in and free kick. The AI assistant checked this on the raw data of the season: it holds for every one of them, and in the final third most of them follow a possession of the same team, as when an attack wins a corner. So the same limitation in PLAN.md section 8 needed no change.

## D46 · 2026-12-04 · Checking the xG with my own model (M10)

**What happened.** M9 was finished on 2026-12-03, before its target (D41). I had asked to carry on with the work that week, so the AI assistant offered the two options of D41 that were left.

**Options**
1. Build my own xG model, to check that the answers do not depend on StatsBomb's model (about 10–12 hours). This was option 2 of D41.
2. No new analysis: check that the project can be run again from the start on a clean computer, and polish it (about 3–4 hours). This was option 3 of D41.

**Choice:** 1, as a new milestone, M10.

**Reason:** Two answers of the first question rest on StatsBomb's xG, a model that I did not build and cannot look into: "the weakest chances" and "goals about what xG predicted" (PLAN.md section 6). The first thing a reader may ask is whether that xG can be trusted. An xG model of my own, whose inputs I can name, checks both answers with the same rules. Option 2 is short, and can follow if there is time left in December.

**When.** By 2026-12-20, as the AI assistant suggested: the rules first (fixed on 2026-12-04, D47), the results by 2026-12-10, a chart by 2026-12-13, and the README by 2026-12-20. January stays free for my other commitments, as in D29.

## D47 · 2026-12-04 · Rules of the xG check, fixed before any result (M10)

**What was looked at first**, league-wide only, with no team split out (with a script outside the repository). The season's 9,877 non-penalty shots had 858 goals, and StatsBomb's xG adds up to 826.0 for them. Logistic regressions with different inputs predicted these shots. The matches were split into 10 groups, and the shots of each group were predicted by a model fitted on the other nine, so no shot was predicted by a model that had seen its match. The log loss (lower is better) and the AUC (how often a goal has a higher xG than a shot that missed; 0.5 for guessing):
- the league's share of goals, for every shot: 0.2952, 0.500
- StatsBomb's xG: 0.2299, 0.827
- the place (distance, its logarithm, and angle): 0.2561, 0.764
- the place and the kinds (body part, direct free kick, pressure, the kind of the last pass): 0.2419, 0.799
- these and the defenders at the moment of the shot (in the way, and the nearest): 0.2346, 0.815
- these and the goalkeeper's position: 0.2360, 0.820

On the log-odds scale, the inputs with the defenders describe 80% of the spread of StatsBomb's own xG, and 85% with the goalkeeper's position as well. So StatsBomb's xG changes with the goalkeeper's position at the moment of the shot, beyond what the place, the kinds and the defenders say. In my model, the goalkeeper's position hardly changes how well goals are predicted.

**Options**
- The inputs: the place and the kinds only · these and the defenders at the moment of the shot, without the goalkeeper's position · these and the goalkeeper's position as well.
- The judgements made again with my xG: "the weakest chances" only · this and "goals about what xG predicted" (the replay of D17).

**Choice:** The defenders at the moment of the shot, without the goalkeeper's position, with a check that adds it; and both judgements. The rules are in PLAN.md section 6e.

**Reason:** The hypothesis keeps the goalkeeper apart from how the team defended (PLAN.md section 2; the goalkeeper is also left out of the defenders in the way, D30). StatsBomb's xG moves with the goalkeeper's position, so "the weakest chances" may count part of Buffon's positioning as weak chances, and the replay then tests only the rest of his work, and luck. An xG without the goalkeeper's position measures the chances apart from the goalkeeper, so the replay with it asks more fairly whether the goalkeeper or luck mattered. Leaving it out costs almost nothing league-wide (log loss 0.2346 without it, 0.2360 with it). The place and the kinds alone predict less well (0.2419), so if they disagreed with StatsBomb's xG, the reason could just be a weaker model. The check with the goalkeeper's position shows how much of a difference from StatsBomb's results comes from this input.

**My expectation**, written before any result: with my xG, Juventus is still 1st (lowest) of the 20 teams in xG per shot conceded, and its goals conceded are within what chance can explain, not far fewer than my xG.

Choices made by the AI assistant, listed here for my review:
- The model is a logistic regression, fitted with numpy by Newton's method, so no new library is needed. Like the straight-line model of section 6c, it is ordinary statistics (PLAN.md section 3).
- Each team's shots conceded get their xG from a model fitted on the other 19 teams' shots conceded: 20 models. So Juventus's own goals conceded play no part in the xG that measures Juventus. The 10 groups of matches above were only for the look before the rules.
- The forms of the inputs: distance and its logarithm, and angle; header, a body part that is neither a foot nor the head (23 shots), direct free kick, under pressure; the five kinds of last pass of section 6c; the defenders in the way, with 3 or more counted as 3; and log(1 + the distance to the nearest defender). These forms were chosen on league-wide numbers before the rules were fixed. The 2 shots taken straight from a corner have no column of their own.
- Each input is scaled to an average of 0 and a spread of 1 before the fit. This does not change the predictions; it only keeps Newton's method steady. The code stops if the fit does not settle.
- In the check, the goalkeeper's position is: how far in front of the goal line the goalkeeper stood (from 0 to 40 yards); whether the goalkeeper stood inside the triangle between the ball and the two posts; and a yes-or-no column for the 2 frames that show no goalkeeper, which get the league's median distance.
- The rules of section 6 are used as they are: 1st of 20, with a tie counted as first; the replay with 10,000 replays, the seed 2016 and 5%.
- My xG is fitted on this season, so league-wide it adds up to about the season's 858 goals, while StatsBomb's xG adds up to 826.0. For the same shots, my xG is therefore a little higher on average, which makes "far fewer than my xG" a little more likely. This is kept, because my xG is what this season's shots predict, and it is written in PLAN.md section 8.
- My expectation is met if both judgements with my xG are the same as with StatsBomb's xG.
- The chart, and whether the one-page summaries show the result, are decided after the results, as in D32, D33, D39 and D45.
- The limits that this check adds are in PLAN.md section 8.

**Corrected on 2026-12-04, after the league-wide tables of step 1 and before any team result (my choice, after the AI assistant found the mistake in its own look).** The look above gave 0.2360 for "these and the goalkeeper's position", but this number was wrong. Only 2 frames show no goalkeeper (1 goal, 1 miss), and the 10 groups put them in different groups. So the fit that predicted each of them saw only the other one, its yes-or-no column split goals from misses there, and each of the two shots got a very poor prediction. Without this column, the same 10 groups give 0.2325 (AUC 0.821). So the goalkeeper's position does help to predict goals, and the sentences "In my model, the goalkeeper's position hardly changes how well goals are predicted" and "Leaving it out costs almost nothing league-wide" were wrong. In the league-wide table `results/own_xg_league.csv`, the goalkeeper's position takes the log loss of my xG from 0.2344 to 0.2321, about half of the way to StatsBomb's 0.2299. Options: keep the rules and write this correction · put the goalkeeper's position into the main model, with the model without it as the check. The rules do not change: the goalkeeper's position is left out because the hypothesis keeps the goalkeeper apart from how the team defended, and the check with it is shown next to each result. The code of section 6e does not have this problem: both frames were conceded by one team, so the fit without that team leaves the column out, and every other fit sees both frames.

## D48 · 2026-12-08 · The replay with my xG lands on the 5% line; choices made while coding (M10, steps 1–2)

Decided after the results of step 2, before any chart or text.

**What happened.** With my xG, 4.87% of the 10,000 replays end with as few goals as Juventus conceded (16), or fewer. This is under 5%, so by the rule of PLAN.md section 6e the goals were far fewer than my xG. This is not the same as with StatsBomb's xG (24.73%), so my expectation is not met. But the replays only estimate a chance that can also be worked out exactly, with no random draws: the shots are added one at a time to the chances of 0, 1, 2, ... goals. This exact chance is 5.09%, just over 5%. With 10,000 replays, the share moves around the exact chance by about 0.2 points, so with another seed about one run in three would land under 5%. (Outside the repository, 1,000,000 replays with other seeds gave 5.05%.) So the random draws of the replays decided this judgement. The replay rule of D17, proposed by the AI assistant, did not say what happens this close to the line.

**Options**
- Keep the judgement of the rule, and show the exact chance next to it.
- Keep the judgement of the rule only.
- Judge on the exact chance instead.

**Choice:** Keep the judgement of the rule, and show the exact chance next to it. With my xG, the judgement stays "far fewer goals than xG", and my expectation stays "not met". `results/own_xg_tests.csv` shows the exact chance of every xG next to the share of the replays (StatsBomb's xG 25.13%, my xG 5.09%, the check 10.38%). A note says what would change if the exact chance were used: here, the judgement with my xG, the two comparisons of the replay, and my expectation.

**Reason:** The rule was fixed before the results, so judging on the exact chance now would change a rule after seeing them (PLAN.md section 6). But leaving the exact chance out would hide that this judgement sits on the line and was decided by chance.

Choices made by the AI assistant while writing the code of section 6e, listed here for my review:
- An input with only one value in a fit (all 0, for example) cannot be told apart from the constant, so it is left out of that fit and reported. In this season this happens once: Hellas Verona conceded both shots whose frame shows no goalkeeper, so the check's fit without Hellas Verona has none of them. 03e stops if any other fit leaves an input out.
- 03e stops if any team's non-penalty shots, goals or StatsBomb's xG conceded differ from step 3 (`results/team_metrics.csv`), or if the number of shots of each kind differs from step 3c (`results/how_kinds_league.csv`).
- 03e also makes the two judgements with StatsBomb's xG, with the same code as with my xG, and stops if they differ from step 3 (`results/hypothesis_tests.csv`): the same rank, the same share of replays and the same words. So it has the same shots, in the same order, the same replays and the same rules as step 3. The replays with my xG use the same seed and Juventus's shots in the same order. 03e also stops if the share of the replays is more than four times their usual spread away from the exact chance, since the two would then not come from the same shots.
- The league-wide table starts with a row that gives every shot the league's share of goals, to show how well an xG predicts with no information about the shots.
- "Their ranks" in section 6e include goals minus xG: 1 is the team whose goals were furthest below its xG.
- `tests/test_own_xg.py` has 12 tests whose answers were worked out by hand. Three of them were added or made stricter after a check with deliberate mistakes in a copy of the code (outside the repository).

**A check outside the repository.** Everything was counted again in another way (the raw files read with Python's json module, the fits with scipy's BFGS method, the team sums with numpy, the ranks with scipy, the replays drawn one at a time), and the numbers agree to the 4 decimals of the tables.

## D49 · 2026-12-08 · The chart of the xG check (M10, step 3)

Chosen after the results, as in D21, D32, D38 and D44.

**Options**
- A. the goals Juventus conceded against three bars: the goals expected from the same shots by StatsBomb's xG, by the check (my xG with the goalkeeper's position) and by my xG, each with the share of the replays that end with as few goals, or fewer, and the exact chance (D48)
- B. the replays with the three xG, one above the other, in the same form as chart 3
- C. the 20 teams as dots: xG per shot conceded with StatsBomb's xG across and with my xG up

**Choice:** A.

**Reason:** A shows the answer at a glance: the goals expected change with the xG model, and only with my xG does the replay land on the 5% line. It can be read without knowing football or statistics. What A does not show is how the replays spread around the goals expected; chart 3 shows that for StatsBomb's xG. B shows it for all three, but the three look alike, so the differences look small, and it needs a new table. C shows that Juventus allowed the weakest chances with my xG too, but that answer did not change, and the change that matters, in the replay, is not on it.

Choices made by the AI assistant, listed here for my review:
- The chart is `results/charts/7_own_xg.png`. All three bars are Juventus's, so all are orange, as on chart 5. The row of my xG, the one the title is about, stands out in bold black text. The bars are in order of the goals expected, the fewest at the top. A line marks the goals Juventus conceded, as on chart 3.
- Each bar has its name above it and, below it, the share of the replays and the exact chance. These lines use the whole width of the chart, so they stay readable on a phone; next to the bars, they would not fit. They are the size of the tick labels on the other charts. A box in the background colour behind each text keeps the line from running through it. The check is named "My xG with the keeper's position".
- The title says that the goals were far fewer than expected only with my xG, and only just. The script stops if any of the three judgements of the replay changes, or if, with my xG, the share of the replays is no longer under the line while the exact chance is on or over it, as the values are and as they are shown, with one decimal.
- The goals and StatsBomb's xG conceded are read from `results/team_metrics.csv`, my xG and the check from `results/own_xg_teams.csv`, and the shares and the exact chances from `results/own_xg_tests.csv`. The script stops if the goals differ between the two team tables, or if goals minus xG in `results/own_xg_tests.csv` does not match them beyond rounding.
- The judgement of the weakest chances is not on the chart: it is the same with all three xG. The README gives it.
- Checked outside the repository: the chart was drawn from tables changed in memory in 16 ways. The 12 that would make the chart wrong stopped it; the 4 that would not (a difference of rounding only, another order of the bars, an exact chance of exactly 5%, values still on their two sides of the line) drew it. It also reads at 309 pixels wide, as GitHub shows it on a phone (D27).

## D50 · 2026-12-09 · The xG check in the README and in the one-page summaries (M10, step 4)

Decided after the results, as PLAN.md section 4 planned for M10, and as in D33, D39 and D45. With either option for the README, the Short answer and the So what change: they said, with no condition, that luck is not needed to explain Juventus's record, and section 6e says that if the two xG give different results, the text says that the answer depends on the xG model. Three limitations change too, and one is added.

**Options for the README**
- A. a new section after the one of the fourth question: "Do the answers hold with my own xG?", with a link to it from the two answers in "What I found" that use xG
- B. the same results inside "What I found", right after the paragraph on the goals

**Options for the one-page summaries**
- A. the point on the goals gets the result with my xG, and the sentence that luck is not needed (in Japanese, the end of the answer) gets the condition "with StatsBomb's xG"
- B. one sentence in the limitations only
- C. no change

**Choice:** README A, summaries A.

**Reason:** In the README, A gives the xG check its own section, with its rules fixed first, as for each question before it. B would put each answer next to its check, but it would mix the judgements of section 6 with those of section 6e, and chart 7 would stand in the middle of "What I found". In the summaries, the bold heading of the point on the goals said "consistent" (in Japanese, that Juventus cannot be called lucky), and the So what said that luck is not needed. With my xG, the goals are far fewer than expected, only just, so a reader of the summary alone would take the answer to be firmer than it is. B would keep those words in the bold heading of the point and leave the correction to the limitations, which fewer readers reach; C would leave the summaries as the one place that does not follow section 6e.

Choices made by the AI assistant, listed here for my review:
- The AI assistant drafted the text, and I read the draft before it went into `templates/`. After that, two wordings in the new section were changed, with no change to any number: "a team's own goals" became "the goals that a team conceded" (in football, an own goal is something else), and "the season's 858 goals" became "the 858 goals from the season's non-penalty shots" (the season had more goals, from penalties and own goals).
- The new section has the same form as those of the questions before it: why the check is needed, the link to the rules fixed first, my xG and how well it predicts the league's goals, a paragraph for each judgement, my expectation, goals minus xG (shown, not judged), chart 7 and the tables. The AUC and the log loss are each said in words: the AUC as how often a goal has a higher xG than a shot that missed, and the log loss next to its value when every shot gets the league's share of goals.
- Next to the share of the replays, the section gives the exact chance that they estimate (D48), and says "only just": with my xG, the replays are under the line and the exact chance is over it. The answer is written as the rule gives it (far fewer); "only just" is a note, not a second rule.
- The limitations: "One season, one data provider" now says that my xG checks the two answers that use StatsBomb's xG, but that its inputs also come from StatsBomb's data, and that it is fitted on this one season. "The goalkeeper's part and luck cannot be fully separated" gets one more reason, as in PLAN.md section 8: StatsBomb's xG uses the goalkeeper's position, so part of the goalkeeper's positioning may count as weak chances; but a goalkeeper far off the line is also a sign of the situation, usually a one-on-one. "A simple model of my own" is new. The limitation on the number of tests now counts the replay with my xG too: 9 tests, so up to 45%, and a stricter rule of 5% ÷ 9, about 0.6%. Where, how and the share of entries would still pass it; the shots per entry and the far fewer goals than my xG would not. This is a note on the limits, not a new rule: no judgement changes.
- In the summaries, the weakest chances get "also with my own xG", and the point on the goals gets the share of the replays with my xG, with "only just". To keep each summary on one page, with as much room left at the bottom as before (measured as in D33: English about 3 mm, Japanese about 4 mm), other words were cut. In English, the data checks give one example instead of two, and the limitations no longer say that the xG is StatsBomb's model: the point on the goals now says which xG gives which answer. In Japanese, the first point loses its subject, which its bold words already give, and the limitations lose the sentence that "within chance" does not rule out luck, with the number of goals that "far fewer" would have needed: the point on the goals now shows with numbers that the answer on luck depends on the xG.
- `src/05_report.py` reads the three tables of the xG check and stops if a fact that the new text states is no longer true: for example, if any of the six judgements or my expectation changes; if, with my xG, the share of the replays is no longer under the line, or is under it by a tenth of the line or more, or the exact chance is no longer on or over the line, as the values are or as they are shown; if my xG no longer predicts a little less well than StatsBomb's, or no longer adds up to within 1% of the goals and to a little more than StatsBomb's xG; or if the replay with my xG would pass the stricter rule.
- Checked outside the repository: the new stops were tried on tables changed in memory in 32 ways, and each stopped with the message intended. Three cases that must not stop did not: the real tables, before and after the others, and the share of the replays with my xG at 4.6%, still under the line by less than a tenth of it.

## D51 · 2026-12-09 · A rerun from a clean start, and two gaps fixed (M11)

**What happened.** M10 was finished on 2026-12-09, before its target (D46). D46 had left its option 2 for December, if there was time: check that the project can be run again from the start on a clean computer. I chose to do it now, as a new milestone, M11. The AI assistant proposed how to check it, and I agreed to the steps before they started.

**How it was checked.** The public repository, at commit `100cb5f`, was cloned into a new, empty folder, with no login. A new virtual environment got only `requirements.txt`, downloaded from the internet, not from copies kept on this computer. The data was downloaded again from the fixed commit. `run_all.py` was then run as the README says, without the settings that only this computer has: Python's environment variables and my own matplotlib settings. Last, every file in the folder was compared with the commit, byte for byte.

**Result.** All 30 files that `run_all.py` writes came out the same as in the repository, byte for byte: the 18 tables, the 7 charts, the README, the two summaries and their two PDFs. The PDFs were left as they were, because the new prints differed only in the time when they were printed. The data checks passed, the fingerprints of the 382 downloaded files matched `results/data_manifest.csv`, and the tests passed. The run took about 8 minutes, most of it the download. Libraries that my own virtual environment has but `requirements.txt` does not list, such as mplsoccer and scipy (left from M1, D21), were not needed.

**Two gaps found**
1. `requirements.txt` gave exact versions only for the five libraries that the code uses, not for the thirteen that those need. A new install takes their newest versions, so a later rerun could give charts that look the same but differ byte for byte: pillow, for example, writes the PNG files. This time, each of the thirteen was the version of my own virtual environment, or a newer one that changed no file.
2. On Windows, git writes text files with CRLF line endings when it checks them out (the setting `core.autocrlf`, which Git for Windows turns on by default), and the scripts write LF. After the rerun, `git status` listed 21 of the files as changed, though each was the same as in the commit, byte for byte, and `git diff` showed nothing: git took the change in a file's size for a change in the file.

**Options**
- A. fix both: an exact version for every library in `requirements.txt`, and a `.gitattributes` file that keeps LF line endings on every computer
- B. fix only the versions, and say in the README that `git status` may list files that did not change
- C. fix neither, and list both gaps as limitations

**Choice:** A. The check is also written into the README (one paragraph in "How to rerun"), into PLAN.md (M11) and here; the other options were here and in PLAN.md only, or nowhere.

**Reason:** The README says that a rerun gives the same files, byte for byte. With open versions, this could stop being true after a new release of a library, with no change to my code. The `.gitattributes` file changes no file in the repository, only the line endings of the copies that git writes on Windows, and it lets `git status` be the simple check that a reader expects. One paragraph in the README lets a reader see that the rerun was checked from a clean start, not only in my own folder.

Choices made by the AI assistant, listed here for my review:
- The thirteen versions are those of my own virtual environment, which made the published files. A new install would have taken newer versions of two of them, fonttools and packaging; the first check used those, and no file changed. colorama is needed only on Windows, as pytest asks for it.
- The settings left out of the check: the environment variables `PYTHONIOENCODING` (set by the AI assistant's tools), `PYTHONHTTPSVERIFY` (set on this computer, but not read by Python 3.12) and `PYTHONDONTWRITEBYTECODE`, and my own matplotlib settings (an empty settings folder instead, so matplotlib used its standard settings). `PYTHONUTF8` was not set. pip did not use its copies of the libraries on this computer.
- How the files were compared: for each file, the fingerprint that git gives to a file's content (as `git hash-object --no-filters` makes it) was made from the bytes on disk and compared with the one in the commit. `git status` alone could not be used, because of gap 2.
- `.gitattributes` also marks the PNG and PDF files as binary, so that git never changes their bytes.
- Checked outside the repository: both fixes were tried before this commit, in a second fresh clone of `100cb5f`, with the two new files added and every other file checked out again under them. All 18 versions were installed as written; all 30 files came out the same as in the commit, byte for byte; the tests passed; and after the run, `git status` listed only the two new files. Under the new `.gitattributes`, the content that git stores for each file in the repository stays the same.

**Limitation:** this was checked on the computer where the project was built (Windows 11, Python 3.12.10, Microsoft Edge 158). On another computer, the PDFs depend on its browser and fonts, and the last digits of a number or the drawing of a chart could also come out differently. This was not checked (PLAN.md section 8).

## D52 · 2026-12-10 · The README's short answer and the English one-page summary, rewritten with the answer first

Decided on 2026-12-10, after M11, for the rest of December (January stays free, D29 and D46). No result changes, and the charts and the Japanese summary stay as they are.

The first lines that a reader of the repository sees were hard to follow:
- the short answer at the top of the README was one paragraph of six long sentences;
- the English summary still had the order that D40 changed in the Japanese one: the question, the hypothesis, the results with labels ("supported", "not supported"), and the answer only at the end, under "So what".

**Options**
- A. rewrite the README's short answer and the English summary with the answer first, as in the Japanese summary since D40. No new analysis.
- B. a new question: did Juventus stop the opponents' attacks, or did the opponents hold back? How the attacks that did not reach the final third ended (Juventus won the ball, the opponent lost it, or the ball went out of play), compared with the league, with the rules fixed first. About 10 to 12 hours; event data cannot fully tell these apart, so the answer could stay unclear.
- C. compare Juventus with the teams that conceded few goals in the other big leagues of 2015/16, with the same measures. A change of scope, with about five times the data: more than 15 hours, so it would not be done by 2026-12-20.

**Choice:** A.

**Reason:** These lines are what a reader sees first, so they most need to give the answer fast. A changes no result, so it takes about 4 to 6 hours and has little risk. B could end without a clear answer, and C would not be done in December.

Choices made by the AI assistant, listed here for my review:
- The AI assistant drafted the text, and I read both drafts, with the numbers filled in, before they went into `templates/`. The files that `src/05_report.py` now writes are the same as those drafts, byte for byte.
- The short answer at the top of the README is now one sentence in bold and four points. Each point starts with a short sentence in bold, often a question and its answer, and three of the points link to the sections with the details. The rest of the README is the same.
- The English summary now has the order of the Japanese one: the answer, a one-line note on xG, five points, the two charts, how it was checked, and the limits. "Question", "Hypothesis" and "So what" are gone, as in D40, because the answer is now at the top. The part of the hypothesis that failed ("the fewest shots": Juventus was 2nd) is said under "How it was checked".
- One point is not the same as in the Japanese summary. On why there were so few shots, the English summary gives the result of M9: the opponents' fewer attacks explain under half of the gap, and the rest is that fewer of their attacks reached the final third, and fewer of those ended in a shot. The Japanese summary keeps the count per 100 opponent possessions (D40): it has no room for one more line (D45).
- To fit on one page, the English summary no longer has two sentences of the old one: the example of a data check, and the limit that "within chance" is not proof of no luck. The point on luck now says that the answer depends on the xG, and the README still has this limit.
- Every fact that the new text states in words was already checked by `src/05_report.py`: for example, Juventus's opponents had the fewest possessions per match; the where part and the how part are each about half of the gap; and with my xG, the replays are under the 5% line by less than a tenth of it. So there is no new check and no new value. Two comments in it now name the English summary as well.
- The English summary says that the hypothesis and its rules were on GitHub before any result was calculated. Checked in the list of pushes that GitHub keeps for the repository: the hypothesis was in PLAN.md from the first push, and each of the five sets of rules (`ada634d`, `759899f`, `418ebda`, `46cdb96` and `18c82cc`) was pushed before the next commit, the first one that used it.
- The room left at the bottom of each printed summary, measured as in D33: English about 2 mm (about 3 mm before), Japanese about 4 mm (as before).

## D53 · 2026-12-10 · Chart 8: where the shots against Juventus were taken, on a pitch (shown, not judged)

Decided on 2026-12-10, after D52, for something that makes the answer easier to see. No result changes: the chart shows where the where part of the second question (D31) comes from. It is not a new test.

**Options**
- A. a pitch, with the shots against Juventus compared with the league's in the zones of section 6b. About 6 to 8 hours. No new library: the pitch is drawn with lines in matplotlib (mplsoccer was left out in D21).
- B. one animation: the replays of chart 3 building up, with both xG. About 5 to 7 hours. It does not play in a PDF or on a printed page.
- C. a page where the reader picks any of the 20 teams. About 10 to 14 hours, so it would not be done by 2026-12-20.

**Choice:** A.

**Reason:** A shows half of the answer to why the chances were weak, the where part, as places on the pitch, which anyone can read in a few seconds. B adds movement but no new fact, and C needs more time than is left.

After the first two drafts, a second choice:
- A. the 10 distance groups of the zones, drawn as rings around the goal;
- B. the 30 zones, as first planned.

**Choice:** A. With 345 shots against Juventus, a zone holds about 11 of them on average, so most of the differences between the 30 zones are chance, and that draft looked patchy. A ring holds about three times as many. The angle groups of the zones showed no clear pattern.

Choices made by the AI assistant, listed here for my review:
- The chart is `results/charts/8_distance.png`. Each ring holds a tenth of the league's non-penalty shots, so the league's share is the same in every ring, and it is the middle of the colour scale: grey. Fewer of the shots against Juventus than that is blue, more is Juventus orange, with the same scale on both sides. The blue and the orange were checked with a palette checker: they stay apart for colour-blind readers, and they are about as light as each other.
- The farthest ring has no outer edge, so it is drawn only up to 40 yards from the goal. Drawn to the corners of the pitch, it would look far bigger than the other rings. Its share still counts all its shots.
- Two labels only, on the nearest and the farthest ring. The subtitle gives the average distance of the shots against Juventus and of the league's shots, and Juventus's rank.
- The title says "farther from the goal", and the subtitle "the farthest of the 20 teams". `src/04_charts.py` and `src/05_report.py` stop if, on average, the shots against Juventus are no longer taken the farthest from the goal, or if the rings no longer hold the same share of the league's shots.
- The distance is from the centre of the goal, as for the zones (section 6b).
- New in `results/`: `where_how_distances.csv` (the 10 rings, with the league's and Juventus's shots and shares), two columns in `where_how_teams.csv` (the average distance of the shots that each team conceded, and its rank, 1 = the farthest) and two rows at the end of `where_how_tests.csv` (the league's average distance and Juventus's). All are shown, not judged. Every other number in these tables is the same as before.
- Two new tests, for the table of the rings (D11).
- In the README: a new paragraph and chart 8, after chart 4. Not in the one-page summaries: neither has room for it (D52), and they already say that half of it was where the shots came from.
- Checked outside the repository: from StatsBomb's raw files, with plain Python and none of the project's code, the average distance of the shots conceded by each of the 20 teams, and the shots of the league and of Juventus in each ring, are the same as in the tables. With the 10 distance groups alone, without the angle, the where part is almost the same as with the 30 zones: it comes almost all from the distance.

## D54 · 2026-12-10 · Was it the goalkeeper? (M12)

**What happened.** After chart 8 (D53), I asked to make the project more advanced and to keep going. The AI assistant looked at league-wide numbers only and offered three options.

**Options**
1. Split the goalkeepers' part from the rest, with a model of where each shot on target was going (a "post-shot xG"): how much of the gap between goals and xG came from the shots, and how much from the goalkeepers. About 10 to 12 hours.
2. Add three more leagues of the same season, the Premier League, La Liga and Ligue 1, to see whether other strong defences worked in the same way. About 16 to 20 hours, about 3.4 GB more data, and a rerun about four times as long. The open data has only 34 Bundesliga matches of 2015/16, all of Bayer Leverkusen, so Bayern Munich could not be compared.
3. A page where the reader picks any of the 20 teams and sees the same splits as charts 4 to 6. About 10 to 14 hours, with GitHub Pages turned on. No new fact.

The AI assistant also thought of telling, from the defensive actions, whether Juventus stopped the attacks or the opponents did not try (a limit of M9), but left it out, because what counts as "stopped" is hard to draw.

**Choice:** 1, as a new milestone, M12.

**Reason:** The hypothesis says that the main reason was the defence, not the goalkeeper (PLAN.md section 2), but the goalkeeper has only been tested together with luck (sections 6 and 6e). Splitting the goalkeepers' part out answers a question that a reader is likely to ask: was it Buffon? It reuses the model of M10, and it fits in the time before 2026-12-20. Option 2 needs more time than is left before January, which stays free (D29), and option 3 adds no new fact.

**When.** By 2026-12-20, as the AI assistant suggested: the rules first (2026-12-10, D55), the results by 2026-12-12, a chart by 2026-12-14, and the README by 2026-12-20.

## D55 · 2026-12-10 · Rules of the goalkeeper question, fixed before any result (M12)

**What was looked at first**, league-wide only, with no team split out (with scripts outside the repository).
- Of the season's 9,877 non-penalty shots, 3,067 were on target ("Goal", "Saved" or "Saved to Post"), with the 858 goals. StatsBomb records the end of each of them with its height. For a goal, this is where it crossed the goal line. For a saved shot, it is where the goalkeeper stopped it: a median of 2.3 yards in front of the goal line, and for a few shots far more. Carried on along the line from where the shot was taken, 99.9% of the saved shots reach the goal line inside the goal. For 1 shot on target, the recorded end is not in front of where the shot was taken.
- Logistic regressions on the shots on target, with the matches split into 10 groups as in D47 (each group predicted by a model fitted on the other nine). The log loss (lower is better) and the AUC:
  - the share of goals among the shots on target, for every shot: 0.5927, 0.500
  - my xG only (from the inputs of section 6e, also fitted on the other nine groups; its log-odds as the one input): 0.4941, 0.772
  - where the shot was going only (side, height, their squares and their product): 0.5269, 0.723
  - my xG and where the shot was going: 0.4065, 0.863
  - these and the goalkeeper's position: 0.3963, 0.871
  - with StatsBomb's xG in place of mine: 0.4857 and 0.782 alone, 0.3907 and 0.873 with where the shot was going.
- The 2 freeze frames that show no goalkeeper are both of shots on target (1 goal, 1 saved). Each team's shots on target were faced by 1 to 4 goalkeepers (the goalkeeper shown in each frame). A team faced 153.3 shots on target on average.

**Options**
- What the model of the shots on target uses, besides where the shot was going: my xG · my xG and the goalkeeper's position · StatsBomb's xG.
- What is judged: the goalkeeper part only · also the shots part, with random sets of matches as in section 6b.

**Choice:** My xG and where the shot was going, without the goalkeeper's position, with a check that adds it; and only the goalkeeper part is judged. The rules are in PLAN.md section 6f.

**Reason:** Without the goalkeeper's position in the model, everything that the goalkeepers did, where they stood as well as how they saved, ends up in the goalkeeper part, and that is the question. With the position in the model, a goalkeeper who stands well faces shots that look easier, so his positioning would move to the shots part. StatsBomb's xG already changes with the goalkeeper's position (D47), so it would also move part of it. My xG leaves the goalkeeper out, as in section 6e. The shots part mixes the defenders' blocks with the opponents' aim, so a judgement of it would be hard to read; it is shown, and judging one part only adds only one test.

**My expectation**, written before any result: Juventus's goalkeepers let in far fewer goals than an average goalkeeper would have from the same shots on target, beyond what chance can explain.

Choices made by the AI assistant, listed here for my review:
- The model is a logistic regression fitted with numpy by Newton's method, with the code of section 6e (`src/own_xg.py`): each input is scaled to an average of 0 and a spread of 1, and the code stops if a fit does not settle.
- The forms of the inputs: the log-odds of my xG; side and height, their squares and their product. The side is kept between 0 and 4 yards and the height between 0 and 8 feet (about 2.67 yards), so a point outside the goal counts as on its edge. These forms were chosen on league-wide numbers before the rules were fixed.
- For a saved shot, the line from where the shot was taken through its recorded end is carried on to the goal line (x = 120), and the height is kept as recorded. A goal's end is already on the goal line. For the 1 shot on target whose recorded end is not in front of where it was taken, the recorded side is kept.
- For each team, both models are fitted without it: my xG as in section 6e, so the my xG of its shots is the same as there, and then the post-shot xG. The shots of the other teams that the post-shot model learns from get their my xG from the same fit without the team.
- "Saved Off Target" (a save of a shot that was going wide) and "Post" (a shot that hit the post or the bar and stayed out) count as not on target.
- The replay is that of section 6: 10,000 replays, the seed 2016, 5%, as few goals or fewer. The exact chance is shown next to it, as in D48.
- In the check, the goalkeeper's position is that of section 6e: how far in front of the goal line (0 to 40 yards), inside the triangle or not, and the yes-or-no column for a frame without a goalkeeper, which gets the league's median distance. Both such frames were conceded by one team (D48), so the check's fit without that team leaves the column out.
- "Their ranks": 1 is the team furthest below in each part, that is the most chances lost between the shot and the goal line, and the goalkeepers furthest below the post-shot xG.
- My expectation is met if the goalkeeper part is supported.
- The chart, and whether the one-page summaries show the result, are decided after the results, as before.
- The limits that this question adds are in PLAN.md section 8.

## D56 · 2026-12-11 · Details of the goalkeeper question, decided while writing the code (M12, steps 1–2)

The rules of PLAN.md section 6f were published before any of their numbers was calculated for any team (D55).

**What came out** (`results/post_shot_tests.csv`, `results/post_shot_teams.csv`). Juventus conceded 16 goals from 94 shots on target, against a post-shot xG of 19.53: the goalkeeper part is -3.53, the 5th lowest of the 20 teams. 17.27% of the replays end with 16 goals or fewer (the exact chance is 17.51%), so the goalkeeper part is not supported, and my expectation is not met. With the check (the goalkeeper's position also in the model), the goalkeeper part is -2.59 and 25.76% of the replays (exact chance 25.97%): the same judgement. Shown, not judged: the shots part is -3.95, the 3rd lowest.

Choices made by the AI assistant while writing the code, which the rules did not fix, listed here for my review. All but the last two were made before the first results for the teams were calculated.
- The shots on target are the non-penalty shots whose outcome is "Goal", "Saved" or "Saved to Post" (3,067 in the season). The code stops if a shot has an outcome that the rules do not name.
- Where a shot on target was going: the rule of D55 for a saved shot is used for every shot on target, goals included. For a goal that ends on the goal line, carrying the line on changes nothing. In the data, 2 goals end 0.1 yards in front of the goal line, so their side moves by less than 0.01 yards. The 1 shot on target whose end is not in front of where it was taken is a goal taken from the goal line itself; it keeps its recorded side. For 5 shots on target the line reaches the goal line outside the goal (by at most 0.4 yards), so their side counts as that of a post; no height is above the bar or below the ground.
- The code stops if a shot on target has no end or no height (none does), or if an input of the post-shot xG is not a number.
- For each team, my xG is fitted once without the team, and this fit gives my xG of the shots on both sides of the post-shot fit, as D55 says. The code stops if my xG differs from step 3e: each team's sum (`results/own_xg_teams.csv`), and the log loss and the AUC over the season (`results/own_xg_league.csv`).
- The league-wide table (`results/post_shot_league.csv`) has five rows: the share of goals among the shots on target, given to each of them (no information about the shots); my xG as it is; my xG alone fitted on the shots on target (a model with the log-odds of my xG as its one input, fitted without each team like the others); the post-shot xG; and the check. My xG as it is gives the chance of a goal to any shot, on target or not, so on the shots on target it adds up to far fewer than the goals. So the fair comparison with the post-shot xG, which section 6f calls "my xG alone on the same shots", is my xG alone fitted on the shots on target; both rows are shown.
- The coefficients (`results/post_shot_coefficients.csv`) come from my xG fitted on all the league's shots, then the post-shot model fitted on all its shots on target, as in `results/own_xg_coefficients.csv`.
- A fit may leave an input out only where D55 expects it: the check's fit without Hellas Verona leaves out "no goalkeeper in the frame". The code stops if any other fit leaves an input out.
- The goalkeeper of a shot is the one named in its freeze frame, found as in section 6e: the goalkeeper who is not a teammate of the shooter. The code stops if a frame names a goalkeeper but the check reads no goalkeeper position from it, or the other way round.
- The row of the judgement also shows Juventus's rank in the goalkeeper part (shown, not judged), and, as in D48, the exact chance next to the share of the replays. The two give the same judgement, with the post-shot xG and with the check, so the table has no note.
- The code is in `src/post_shot.py` (tested in `tests/test_post_shot.py`, 9 tests whose answers were worked out by hand) and `src/03f_post_shot.py`, which `run_all.py` runs after step 3e. Step 3f reads the raw files itself, so `src/sbdata.py` and the outputs of the other steps do not change.
- Added after the first results, as a check (no number changed): the code stops if Juventus's shots are not in the order of step 3, since the replays give each shot its random numbers in order. Replaying Juventus's non-penalty shots with StatsBomb's xG must give the share of the replays in `results/hypothesis_tests.csv`. The shots and goals of each team are checked against step 3 before this, so that a wrong count is reported as a wrong count.
- Added after the first results (no number changed): one more line in a test, for an input left out of a fit of my xG, after a check with deliberate mistakes showed that no test covered it.

**A check outside the repository.** The AI assistant also counted everything again in another way: the raw files read with Python's json module; the inputs of my xG written again; where each shot was going from the point where two lines meet; every fit with scipy's BFGS method instead of Newton's method; the tables of the teams and of the goalkeepers with plain dictionaries; the ranks by counting; and the exact chance from the Fourier transform instead of adding the shots one at a time. All the numbers agree to the 4 decimals of the tables, and the shares of the replays are the same. Copies of the code with deliberate mistakes were all caught: 36 of 36 by the tests, and 7 of 7 by the stops of step 3f on the real data.

## D57 · 2026-12-12 · Chart 9, and the goalkeeper question in the README, not in the one-page summaries (M12, steps 3–4)

Decided after the results, as PLAN.md section 4 planned for M12, and as in D33, D39, D45 and D50. On 2026-12-12 I asked the AI assistant to keep going without asking me about details. So the AI assistant chose the chart and wrote the text, in the same forms as for the questions before, and its choices are listed here for my review.

**Chart 9** (`results/charts/9_goalkeepers.png`): a bridge, the same form as charts 4 to 6. It goes from the goals that my xG expected, down by the shots part and by the goalkeeper part, to the goals that Juventus conceded. The first bar is grey, like the league on charts 4 and 6, since my xG is fitted on the other teams' shots. The title gives the answer ("Was it the goalkeepers? Partly, but chance can explain their part"), and the subtitle says what the post-shot xG is and gives the share of the replays and the line of the rule. The values have two decimals: with one, they would not add up to the goals. Other forms considered: the goalkeeper part of all 20 teams (it shows that Juventus was 5th, but not how the part relates to the gap to my xG), and the replays (chart 3 already shows replays). `src/04_charts.py` stops if the goalkeeper part becomes supported, with the post-shot xG or in the check; if either part is no longer below zero ("partly"); if the two tables give Juventus different goalkeeper parts; if my xG and the two parts do not lead to the goals, beyond rounding; or if their values with two decimals do not add up.

**README.** A new section, "Was it the goalkeepers?", after the one of the xG check, with the same form as the sections before it: why the question is asked, the link to the rules fixed first, the post-shot xG and how well it predicts the league's shots on target, the two parts, the judgement with the exact chance next to the replays, the check, my expectation, the shots part (shown, not judged), who was in goal (shown, not judged), chart 9 and the tables. The short answer and the So what get one sentence each, and the paragraph on the goals in "What I found" links to the new section. The limitations change in four ways:
- "Within chance" is not proof of no luck: the goalkeeper part would have been supported only with 13 goals or fewer (see below).
- "The goalkeeper's part and luck cannot be fully separated" now says that the post-shot xG adds where each shot on target was going, but not how hard it was struck.
- The three limits of PLAN.md section 8 for M12 are new: where a saved shot was going is estimated, what the post-shot xG does not know, and what the goalkeeper makes the shooter do.
- The number of tests counts the goalkeeper part too: 10 tests, so up to 50%, and a stricter rule of 5% ÷ 10, about 0.5%. Where, how and the share of entries would still pass it; the goalkeeper part is not a positive result. This is a note on the limits, not a new rule: no judgement changes.

**The one-page summaries: unchanged**, as in D45. No sentence in them is wrong after M12: they say that the answer on luck depends on the xG, which stays true. And neither has room for one more line: about 2 mm are left at the bottom of the English one and about 4 mm of the Japanese one (measured in D52; they have not changed since), and a line needs about 5 mm. The README's short answer gives the result of the goalkeeper question.

**Added to `results/post_shot_tests.csv` after the results (shown, not judged; no judgement changed):** the most goals that would still have counted as far fewer, by the replays (as the rule says) and by the exact chance. This is the limit that the first question shows for its replay (D17), here for the goalkeeper part. With the post-shot xG, both ways give 13: Juventus's goalkeepers would have had to let in 13 goals or fewer, instead of 16, for the rule to say that they let in far fewer than an average goalkeeper would have. In the check, they give 13 and 12: there the limit sits right on the line, so both are shown, as in D48. The README gives only the number with the post-shot xG, and `src/05_report.py` stops if the two ways do not agree on it. `src/post_shot.py` has the new function (`most_goals_far_fewer`, with one more test in `tests/test_post_shot.py`, written before the code). Each exact chance is added up on its own, so near 1 its last digit can fall by rounding alone; the function allows a fall of up to 1e-12, and the test covers this.

Considered and left out: the chance that the rule would say "supported" if the goalkeepers really had been as much better than average as they seemed. At the size seen in the data, this only says again what the share of the replays says, in another form; the limit above says it more plainly.

`src/05_report.py` reads the four tables of the goalkeeper question and stops if a fact that the new text states is no longer true. For example: if the goalkeeper part becomes supported, with the post-shot xG or in the check, or my expectation is met; if either part of Juventus is no longer below zero; if my xG or the goals are not those of the xG check; if the two parts do not add up to goals minus my xG; if the values with two decimals do not lead to the goals; if the two parts are no longer of about the same size (each 40% to 60% of the gap); if the post-shot xG no longer predicts the league's shots on target better than my xG alone fitted on them; if the replays or the exact chance fall under the line; if the two limits differ; or if the goalkeepers in the frames are not two, who faced all of Juventus's shots on target.

**Found while checking, and fixed: the PDFs and an update of the browser.** When everything was run again, the two PDF summaries were printed with new bytes, although their text had not changed. Microsoft Edge had been updated (from version 158 to 159), and a PDF names the version of the browser that printed it. Apart from the print times, which `src/06_pdf.py` already left out of its comparison, these version numbers were the only bytes that differed. So `src/06_pdf.py` now also leaves out the browser's version numbers when it compares a new print with the old one, and keeps the old PDF if nothing else changed. A version number of another length would move the rest of the file, so such a print still counts as changed. The PDFs in the repository stay as they were.

**Checked outside the repository.** The stops of chart 9 were tried on tables changed in memory: of 11 cases, the real tables and two harmless changes were drawn, and the other 8 stopped with the message intended. The new stops of the text were tried in 26 cases: the real tables (twice) and one change within rounding passed, and the other 23 stopped with the message intended (one case first stopped for another reason, because it changed my xG on one row only; after the case was fixed, it stopped as intended).

## D58 · 2026-12-14 · Was it only Juventus? Three more leagues of the same season (M13)

**What happened.** After M12 (D57), I asked to go on to the next step, and added that if this data felt used up, something new with other data could be interesting. The AI assistant's view: the question has now been split six ways, and what is still not explained (most of the how part, D37, and the shots part of section 6f) would need data that this season does not have, such as the positions of all the players during play, or how hard each shot was struck. So more work on Serie A 2015/16 alone would add less and less. It looked at what else the open data holds at the same commit, and offered three options.

**What was looked at.** `competitions.json` at the pinned commit, and the match files: full 2015/16 seasons of La Liga (380 matches), the Premier League (380) and Ligue 1 (377), in the same format as Serie A; 34 Bundesliga matches of 2015/16, all of them Bayer Leverkusen's; and newer seasons and tournaments with "360" data (the positions of the players in view at every event), for example Bayer Leverkusen's 34 Bundesliga matches of 2023/24, UEFA Euro 2024 (51 matches) and the 2022 World Cup (64 matches). From the final scores in the match files, the fewest goals conceded per match: Atlético Madrid (18 in 38) in La Liga, Paris Saint-Germain (19 in 37) in Ligue 1, and Manchester United and Tottenham Hotspur (35 in 38 each) in the Premier League.

**Options**
1. The same question in the three other full leagues of 2015/16: did the best defence of each league concede few goals in the same way as Juventus? The same code, and data of the same kind from the same commit, about 3.4 GB more. About 12 to 15 hours.
2. A second project with 360 data, for example how Bayer Leverkusen defended in 2023/24, in a new repository. About 30 to 40 hours: it would not be finished before January, which stays free (D29), and the data has only Leverkusen's league matches of that season, so there is little to compare with.
3. No new analysis: make the README quicker to read, for example with the answers to the six questions in one table at the top. About 3 to 5 hours, and no new fact.

**Choice:** 1, as a new milestone, M13.

**Reason:** It answers the question that a reader is likely to ask next: was this only Juventus? It reuses the code and the way of working (rules first), with data of the same provider, season and format, and it fits before January. D54 estimated this option at 16 to 20 hours; the estimate is smaller here because only the question of section 6 is asked again, not the later ones. Option 2 is left for later.

**When.** By 2026-12-23, as the AI assistant suggested: the rules first (2026-12-14, D59), the results by 2026-12-17, a chart by 2026-12-20, and the README by 2026-12-23.

## D59 · 2026-12-14 · Rules of the question on three more leagues, fixed before any result (M13)

**What was looked at first**, league-wide only, with no team's shots, xG or goals split out (with scripts outside the repository).
- The three leagues' match files and events files at the pinned commit: 1,140 files, 3.41 GB, downloaded with the project's own download code into the local cache, which is not committed.
- The data checks of section 5 that need no official table. La Liga and the Premier League pass checks 2, 3, 4 and 6. In Ligue 1, checks 3 and 6 pass, and two failed:
  - check 2: the open data has 377 of the 380 matches. Bastia v Gazélec Ajaccio, Saint-Étienne v Paris Saint-Germain and Troyes v Bordeaux are missing.
  - check 4: in 14 matches, the goals counted from the events were fewer than the final score (931 goals against 949). The reason: in 20 matches, the events call the away team by a shorter name, "Marseille" for "Olympique de Marseille" or "Caen" for "Stade Malherbe Caen", with the same team id as in the match file, so their goals were not counted for them. With each event's team named as in the match file, matched by team id, all 377 matches agree (949 goals). In the other three leagues, every event's team has one of the two team ids of its match, and the same name as in the match file.
- League-wide numbers, from the non-penalty shots (Ligue 1 with the names fixed; its league totals do not depend on the names):

| League | Matches | Shots | Goals | xG | Shots per team-match | xG per shot | Goals per xG | Possessions per team-match |
|---|---|---|---|---|---|---|---|---|
| Serie A | 380 | 9,877 | 858 | 826.0 | 13.00 | 0.0836 | 1.039 | 99.5 |
| La Liga | 380 | 9,071 | 945 | 903.8 | 11.94 | 0.0996 | 1.046 | 99.4 |
| Premier League | 380 | 9,817 | 914 | 900.1 | 12.92 | 0.0917 | 1.015 | 94.6 |
| Ligue 1 | 377 | 8,723 | 852 | 803.6 | 11.57 | 0.0921 | 1.060 | 99.2 |

- Every non-penalty shot of the four leagues has a freeze frame. The frames that do not show the opponents' goalkeeper: 2 in Serie A, 11 in La Liga, 13 in the Premier League and 6 in Ligue 1.
- The only team numbers looked at: the goals conceded per match in the final scores, which pick the teams. The three lowest of each league: Juventus 20, Napoli 32 and Inter Milan 38 (each in 38 matches); Atlético Madrid 18, Barcelona 29 and Real Madrid 34 (in 38); Manchester United 35, Tottenham Hotspur 35 and Leicester City 36 (in 38); Paris Saint-Germain 19 in 37, Lille 27 in 38 and Saint-Étienne 35 in 37.

**Options**
- Which teams: the best defence of each league, all of them if tied · the three best of each league (12 teams in all).
- How the parts are judged: each part against chance (random sets of team-matches for the fewer shots and the weaker chances, as in section 6b, and the replay of section 6 for the goals) · the same, and the weaker chances also split into where and how, as in section 6b (about 17 to 20 hours) · the parts shown only, not judged.

**Choice:** The best defence of each league, and each part judged against chance. The rules are in PLAN.md section 6g.

**Reason:** The question is about the best defences, as Juventus was the best of Serie A. Three teams per league would triple the judgements and crowd a chart. Judging each part against chance uses methods that the README already explains, and it can say whether a team conceded few goals in the same way as Juventus; showing the parts without judging them could not. Splitting the weaker chances into where and how would probably not be finished before January.

**My expectation**, written before any result: some of the four other teams conceded few goals in the same way as Juventus, and some did not.

Choices made by the AI assistant, listed here for my review:
- The three seasons are found by name and downloaded by `src/01_download.py` from the same commit, and their files are added to `results/data_manifest.csv`.
- In all four leagues, each event's team is named as in the match file, matched by team id. For Serie A, La Liga and the Premier League, this changes nothing.
- Data checks: checks 1, 3, 4 and 6 as they are; check 2 as it is for La Liga and the Premier League, and for Ligue 1 passed only if exactly the three matches above are missing. Checks 5 and 7 only for the chosen teams: their goals conceded in the final scores are compared with the official final table of their league, typed in from one public source, with the source and the date it was read (as in D14, but with one source); for Paris Saint-Germain, the goals of its missing match are added from the same source. If one differs, the code stops.
- "The fewest goals conceded per match" counts all goals in the final scores, as a league table does. Teams share the fewest only if their goals per match are exactly the same.
- The league's numbers are those of all its team-matches together, the team's own included, as in sections 6b and 6d.
- The random sets: for each team, one random order per set over the team-matches of its own league, with the seed 2016. "Fewer shots" takes the first team-matches of the order, as many as the team played (38, or 37); "weaker chances" takes them until it has at least as many non-penalty shots as the team conceded, as in section 6b.
- The replay is that of section 6: 10,000 replays, the seed 2016, as few goals or fewer. For Juventus, the code uses the same shots in the same order as section 6, so the replay is the same, and it stops if the share differs from `results/hypothesis_tests.csv`. The exact chance is shown next to each share, as in D48.
- The check multiplies each shot's xG by its league's non-penalty goals ÷ xG (if the result is above 1, it is set to 1), and replays again with the same seed.
- "The same way as Juventus" is decided on the main judgements, not on the check. My expectation ("some") is met if 1, 2 or 3 of the 4 other teams come out this way.
- "Their ranks in its league": 1 is the team furthest below its league in each part, as in D55.
- The chart, and whether the one-page summaries show the result, are decided after the results, as before.
- The limits that this question adds are in PLAN.md section 8.

## D60 · 2026-12-14 · The data of the three more leagues: downloaded, named by team id and checked (M13, step 1)

**What was done.** `src/01_download.py` now also downloads the same season of La Liga, the Premier League and Ligue 1, from the same commit as Serie A: 1,140 more files in `results/data_manifest.csv`, so the download in the README is now 1,522 files and about 4.6 GB (both numbers come from the manifest). A new step, `src/03g_leagues.py` (step 3g of `run_all.py`), reads the four leagues with each event's team named as in the match file, matched by team id, and makes the data checks of the three more leagues (`results/leagues_checks.csv`). Only if all of them pass does it write each league's numbers (`results/leagues_league.csv`). All 21 checks pass (7 for each league), and the league numbers are those of D59. No team's result of section 6g has been calculated yet.

Choices made by the AI assistant, listed here for my review:
- One source for checks 5 and 7: RSSSF, for all three leagues (`reference/best_defences_rsssf.csv`, read on 2026-12-14; the pages and columns are described in `reference/README.md`). It is the archive of the second copy of the Serie A table (D14), its pages are plain text that anyone can read, and its Ligue 1 page has both the final table and the score of Paris Saint-Germain's missing match, as the rules ask (one source, and the missing match from the same source). RSSSF gives that match as Saint-Étienne 0–2 Paris Saint-Germain (round 23), so 0 goals are added.
- The checks of the three more leagues are made in step 3g, not in `src/02_checks.py`, so that their 3.4 GB of events are read once, not twice. Serie A's checks, `src/02_checks.py` and `results/data_checks.csv` do not change.
- Check 2 is the same code as for Serie A, which can now take the list of missing matches: it passes only if the pairs of teams that never met at a ground are exactly the listed ones. Without a list (Serie A), it passes in exactly the same cases as before, with the same text.
- Check 5 for these leagues: the teams typed in must be exactly the teams with the fewest goals conceded per match in StatsBomb's final scores, and their matches and goals conceded, with the matches not in the open data added, must equal the source. Check 7 does the same with the goals counted from the events. With one source, the typed-in numbers are checked against StatsBomb's data, not against a second copy as in D14.
- The names by team id are given to `sbdata.load_events` only by step 3g. The steps of the earlier questions do not use them, so their results cannot change. A team id that is not one of the two teams of its match stops the run.
- Step 3g also reads Serie A, with the teams named by id. It stops if Serie A's matches, shots, goals, own goals and possessions differ from `results/team_metrics.csv`, or its xG by more than the rounding of that table. They are the same.
- `results/leagues_league.csv` also shows each league's own goals and possessions. The possessions per team-match are measure 5 of section 6, for the whole league.
- On a console that cannot show accents, the new step prints them as codes (for example `\xe9` for "é") instead of stopping.
- The league numbers are calculated only after every check has passed, so data that failed a check is never used, and a failed check is always written to the table first.

**Checked outside the repository.**
- A recount of the four leagues from the raw files, with team ids and without the project's code: the same numbers as `results/leagues_league.csv`. The events' team names differ from the match file only in Ligue 1, in 20 matches (33,947 events by their team, 33,463 by the team in possession), and no event of the four leagues has a team id that is not one of the two teams of its match.
- Copies of the code with one mistake each, run on the real data, were stopped by the expected checks: without the names by id, Ligue 1's checks 4 and 7; without the list of missing matches, or with a wrong one, Ligue 1's check 2; with a typing mistake in Atlético Madrid's goals conceded, La Liga's checks 5 and 7; without Paris Saint-Germain's missing match, Ligue 1's checks 5 and 7; with Manchester United left out, the Premier League's check 5; with penalties counted, the comparison of Serie A with step 3. The copy without a mistake passed every check.
- 4 new tests (59 in all), each seen failing for the expected reason (a missing function or argument) before the code was written.
- `run_all.py` twice: the second run gave the same 41 output files as the first, byte for byte. Against the last commit, only `results/data_manifest.csv` (1,140 more rows) and two numbers in the README (the files and the size of the download) changed. The other tables, the charts, the summaries and the PDFs are the same.

Not done yet: the README says that a rerun from a clean start was checked (D51). That check was made before M13. The README is updated in a later step of M13.

## D61 · 2026-12-14 · The five best defences judged, and the details decided while writing the code (M13, step 2)

The rules of PLAN.md section 6g were published before any of their numbers was calculated for any team (D59).

**What came out** (`results/leagues_tests.csv`, `results/leagues_teams.csv`):
- Juventus: "fewer shots" and "weaker chances" are supported (no random set was as low on either), and "fewer goals than xG" is not (24.73% of the replays, as in section 6). So Juventus itself comes out "the same way as Juventus".
- Atlético Madrid: "fewer shots" (0.10% of the sets) and "weaker chances" (0.00%) are supported, but "fewer goals than xG" is supported too (4.02% of the replays; the exact chance is 4.37%). Not the same way.
- Manchester United: "fewer shots" is supported (0.54%), but "weaker chances" is not (37.13%). Not the same way.
- Tottenham Hotspur: "fewer shots" (1.79%) and "weaker chances" (2.28%) are supported, and "fewer goals than xG" is not (24.97%). The same way.
- Paris Saint-Germain: "fewer shots" (0.18%) and "weaker chances" (0.00%) are supported, and "fewer goals than xG" is not (12.00%). The same way.
- So 2 of the 4 other teams conceded few goals in the same way as Juventus, and my expectation ("some": 1 to 3 of the 4) is met.
- The check, with xG matched to each league, gives the same judgement for all five teams (for example, Atlético Madrid 2.44% and Paris Saint-Germain 6.76%). The exact chances give the same judgements as the replays, so the table has no note.
- At the line of 5% / 15 (0.33%), the judgements still supported are "fewer shots" and "weaker chances" of Juventus, Atlético Madrid and Paris Saint-Germain. Tottenham Hotspur's two (1.79% and 2.28%) and Atlético Madrid's "fewer goals than xG" (4.02%) do not pass it, so the labels of these two teams rest on judgements made at 5% (PLAN.md section 8).

Choices made by the AI assistant while writing the code, which the rules did not fix, listed here for my review. All of them were written down (outside the repository) before the first result for any team was calculated.
- The team-matches of each league are in the order of steps 3b and 3d: the home teams of all the matches, by date, then the away teams. For Juventus, the random sets of "weaker chances" are then the very sets of section 6b.
- "Fewer shots" takes the first team-matches of each random order with `where_how.random_sets`, by giving every team-match a count of 1. With the same seed, this draws the same orders as the sets of "weaker chances", as the rules ask (a test checks this). These sets have as many team-matches as the team played, so their shots are compared as whole numbers, and a tie counts as "as few".
- A set's xG per shot is all its xG divided by all its shots, as in section 6b.
- The replays use each team's non-penalty shots in the order of step 3. As in step 3f, the code stops if Juventus's share differs from `results/hypothesis_tests.csv`; as in step 3e, it stops if a share is more than four times its usual spread away from its exact chance.
- The check uses each league's goals per xG before rounding. Few shots reach a matched xG above 1: 1 in Serie A, 3 in La Liga, 1 in the Premier League and 7 in Ligue 1 (printed by step 3g).
- The rank on each row of `results/leagues_tests.csv` is that of the part, as D59 says: 1 is the team furthest below its league in that part, and the gap ranks by goals per match. The rank of the measure itself can differ, since the parts are in goals per match: the same ratio of shots is worth more goals for a team that concedes more. For example, Juventus's shots per match are the 2nd lowest of Serie A, but its fewer-shots part is the 3rd. `results/leagues_teams.csv` has both ranks for every team.
- The share of each part in the gap is shown for the five teams only, in `results/leagues_tests.csv`.
- Step 3g now compares Serie A with `results/team_metrics.csv` team by team, not only the league's sums as in D60: the same matches, shots, goals, own goals and opponents' possessions, and the same xG to the 4 decimals of that table.
- The five teams are found again from the final scores with the code of data check 5, and the code stops if Serie A's is not Juventus.
- My expectation is in `src/config.py`: 1 to 3 of the 4 other teams.
- As in D48, a note would say what changes if the exact chances were used instead of the replays. Nothing changes here.
- The code is in `src/leagues.py` (4 more tests in `tests/test_leagues.py`, with answers worked out by hand; 63 tests in all) and `src/03g_leagues.py`. The two tables of step 1 do not change.

**Checked outside the repository.**
- A recount of both tables from the raw files, with plain Python and none of the project's code: the parts with the logarithmic mean written out, the ranks by counting, one random order per set cut in the two ways, the replays drawn one at a time, and the exact chances with the Fourier transform. Every number of both tables agrees to its 4 decimals, and so do the judgements, the labels, my expectation and the list at 5% / 15.
- For Juventus, all 10,000 sets of "weaker chances" are the same as those of step 3b (from 19 to 36 team-matches, and 345 to 380 shots).
- Copies of `src/leagues.py` with one mistake each (8 in all) were each caught by the new tests. Copies of step 3g with one mistake each, run on the real data: with Juventus's shots in another order, with penalties in the teams' numbers, with the exact chance of other shots, or with another team as Serie A's best defence, the run stops; with the team-matches in another order, it runs, and the recount finds different shares. The copy without a mistake writes the same four tables.
- `run_all.py` twice: the second run gave the same 43 output files as the first, byte for byte. Against the last commit, only the two new tables were added. The other tables, the charts, the README, the summaries and the PDFs are the same.

## D62 · 2026-12-14 · Chart 10 (M13, step 3)

Decided after the results, as PLAN.md section 4 planned for M13. As in D57, I asked the AI assistant to keep going without asking me about details, so the AI assistant chose the chart, and its choices are listed here for my review.

**Chart 10** (`results/charts/10_leagues.png`): one bar for each of the five best defences, Juventus at the top, then in the order of `results/leagues_tests.csv`. Each bar goes from 0 to the team's gap to its own league in goals per match, and is split into the three parts: fewer shots, weaker chances and fewer goals than xG. A part that the rule supports is solid; a part within chance is light and hatched, so the judgement is not told by colour alone. On the right, "yes" or "no" answers whether the team conceded few goals in the same way as Juventus. The title gives the answer, with the number of teams from the table.

Choices made by the AI assistant:
- One chart for the five teams, not a bridge for each (as charts 4 to 6 and 9): five bridges would not fit on one chart, and the question is about how the teams compare.
- The colours of the three parts were checked with a palette checker, also for colour-blind readers. The weaker-chances part keeps Juventus orange. The goals part is purple, not grey: in the checker, grey did not count as a colour of its own.
- The values on the chart are the gaps only. The parts, their shares of the gap and the judgements are in `results/leagues_tests.csv`.
- The chart does not show the line of 5% / 15 (D61). It needs a sentence, which goes in the README.
- The footer names the four leagues, since this chart is not about Serie A only.
- The code stops if Juventus is not first in the table, if a part is not below zero (the bars are drawn to the left of 0), if a team's parts do not add up to its gap, if a team's "yes" or "no" does not follow from its three judgements, or if my expectation's count is not the number of "yes" among the four other teams.

**Checked outside the repository.** Tables with one mistake each (6 in all) were given to the chart code: each one stops it with the message written for it, and a table with one "yes" fewer draws the chart with the title "One of the four ...". At the width of a phone (309 pixels, D27), the text can still be read.

## D63 · 2026-12-14 · The question on three more leagues in the README, not in the one-page summaries (M13, step 4)

Decided after the results, as PLAN.md section 4 planned for M13. As in D57, the AI assistant wrote the text in the same form as for the questions before, and its choices are listed here for my review.

**README.** A new section, "Was it only Juventus?", after the one of the goalkeeper question: why the question is asked, the link to the rules fixed first, how the best defences are found (with the two teams level in the Premier League), the split and the judgements, the result with the reason for each "no", a table of the five teams, my expectation, the check, the stricter line and chart 10. The short answer and the So what get one sentence each.
- The table and the sentences that depend on the results are written by `src/05_report.py` from `results/leagues_tests.csv`: the teams that conceded few goals in the same way, the reason for each "no", the teams level on goals, and the labels that would change with the stricter line.
- The table gives Juventus's fewer shots as supported, while the first question said "not supported". A sentence explains why: the first rule asked for the fewest shots in the league; this one asks whether the shots were fewer than chance can explain.
- "Close to the line": with the stricter line of 5% ÷ 15, Atlético Madrid would become "yes" and Tottenham Hotspur "no", so the count of the other teams would still be two. The text says that these two labels rest on judgements made at 5%.
- Three limitations are new: each team is compared with its own league, Ligue 1 has matches missing, and the yes-or-no label (a part close to the line can change it, and "within chance" for the goals part does not mean that the goals were the same as the xG).
- The sentence on the rerun from a clean start (D51) now says that it was checked before the three other leagues were added. That check was not made again for M13.
- `src/05_report.py` stops if a fact that the text states is no longer true: for example, my expectation is met, the check gives the same judgements, the exact chances change none, every part is below its league, some label changes with the stricter line, La Liga had fewer shots per match than Serie A but a higher xG per shot, and Ligue 1 has matches missing, one of them Paris Saint-Germain's. "Ligue 1" may now be typed in the templates: it is a name, not a result.

**The one-page summaries: unchanged**, as in D57. No sentence in them is wrong after M13: they are about Juventus. And neither has room for one more line (D57). The README's short answer gives the result.

**Checked outside the repository.** Results with one mistake each (10 in all) were given to the new code of `src/05_report.py`: each one stops it with the fact written for it, and the original results pass. With Atlético Madrid's goals part made "not supported", the text names three teams and gives no reason for Atlético Madrid.

## D64 · 2026-12-15 · A second rerun from a clean start, and cut-off downloads stopped (M11)

**What happened.** After M13, the README said that the rerun from a clean start (D51) was checked before the three other leagues were added (D63). I chose to check it again, now that the data is about 4.6 GB, in the same way as D51: the public repository, at commit `1a39acf`, cloned into a new, empty folder with no login; a new virtual environment with only `requirements.txt`, not from copies kept on this computer; a new download of the data; `run_all.py` run without the settings that only this computer has; and every file compared with the commit, byte for byte.

**Result.** The network of this computer broke twice during the download, and `run_all.py` stopped; run again, it went on from the files it already had, as it should. But the third run stopped later, in `src/03g_leagues.py`, on a file that it could not read. Seven events files of the three other leagues (four of the Premier League, one of La Liga, two of Ligue 1) had been saved cut off, as if they were complete. With those seven files deleted and the same command run again, every file in the folder came out the same as in the commit, byte for byte (88 files, the PDFs left as they were), the tests passed, and `git status` showed no change. The data of Serie A was never touched by the problem.

**The gap.** When a server closes the connection before it has sent the whole file, Python's `urllib.request.urlopen` gives the part that came and raises no error. `download_file` then saved that part as the file. And nothing compared the new files with `results/data_manifest.csv`, the published fingerprints: step 1 only wrote that table again. A cut-off file was found only if some later step could not read it; a file cut off at a place that still reads as JSON could have changed the results without any error.

**Options**
- A. check the size: a download whose size is not the one the server gave counts as a failed try, and is tried again
- B. A, and also check every raw file against the published fingerprints before the analysis, and stop with the names of the files that differ
- C. change no code, and list the gap as a limitation

**Choice:** B. The README's sentence on the rerun now says that it was checked after the three other leagues were added, and what this check found.

**Reason:** A stops the cause. B also catches a cut-off file that was saved before this fix, or that is wrong for any other reason, and it checks a stranger's data against mine before any result is made: the README says that a rerun gives the same files, and this is the check that the data under them is the same.

Choices made by the AI assistant, listed here for my review:
- The fingerprints are checked in step 1, `src/01_download.py`, not in step 2: step 1 already makes them, in `sbdata.write_manifest`. If `results/data_manifest.csv` is there (it comes with the repository), a raw file whose fingerprint differs from it stops the run before the table is written again, and the message names the files and says to delete them and run again. A file that is not in the table yet (a new league) is allowed. If the fixed commit of the open data is changed on purpose, the table must be deleted first; the message says so.
- The size is compared with the "Content-Length" that the server sends. If a server sends none, the size cannot be checked, and only the fingerprints catch a cut-off file. StatsBomb's server sent it for the files checked.
- Three new tests (`tests/test_download.py`), written and seen to fail before the code: a local server that promises a file and closes early, one that sends the whole file, and a changed raw file against the table.
- Checked outside the repository: the fault was made again with a local server (it promised 100,000 bytes and closed after 5,000; `urlopen` returned the 5,000 with no error). And the new code was tried in the fresh clone: with one events file cut to the size it had been saved at, step 1 stopped and named it, and left `results/data_manifest.csv` as it was; with the file whole again, step 1 passed.

**Limitation:** as in D51, this was checked on the computer where the project was built (Windows 11, Python 3.12.10, Microsoft Edge). A download broken by the network still stops the run; the fix makes it stop with the reason, and a second run goes on from the files that are complete.

## D65 · 2026-12-15 · A short README, with the details on their own page

**What happened.** After M13, the README had grown to about 6,600 words: after the short answer, six sections of the same shape (the rules, the method, a paragraph for each judgement, my expectation, the check, the chart and the tables), 15 limitations and the table of the data checks. A reader with a few minutes, such as an interviewer, could not get through it.

**Options** (for where the details go)
- A. move them, word for word, to a new page, `docs/details.md`, written by `src/05_report.py` from its own template in the same way as the README, and keep in the README one short section per question with its chart and a link to the details
- B. keep them in the README, folded in `<details>` blocks that open on a click
- C. delete them, and leave the reader to PLAN.md, DECISIONS.md and the tables

**Choice:** A.

**Reason:** nothing is lost, and every number on the new page still comes from the results tables and passes the same checks. B keeps the page long to scroll through, and a link from the short answer does not open a folded block. C would lose the only written description of some methods, such as how the post-shot xG is made.

Choices made by the AI assistant, listed here for my review:
- The new page has the old text of "What I found" to "Limitations", the same word for word apart from the paths of its links (it is in `docs/`), and without "So what", which stays in the README. Its headings are the same, so the links between its sections still work.
- The README keeps the title, the short answer, the question and hypothesis, the first chart, a short section for each question with the same heading and its chart, "So what", five main limitations, how to rerun (shortened), how this was built, the files and the data credit. Chart 8 and the two other charts of the first question are on the details page only. Its length is now about 2,100 words.
- The one-page summaries, the charts and the tables do not change.
- Checked outside the repository: every relative link in the README and the details page points to a file that exists, and every `#` link to a heading of that file.

