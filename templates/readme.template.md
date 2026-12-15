# Why did Juventus concede so few goals? Serie A 2015/16

Juventus conceded only {{juve_goals_total}} goals in {{matches_per_team}} league matches in 2015/16, the fewest of the {{n_teams}} teams ({{second_goals_team}} were next, with {{second_goals_total}}). This project asks why, with StatsBomb's free event data for all {{n_matches}} matches of the season.

**Short answer: Juventus faced few shots, and those shots were hard to score from.**

- **The hardest shots to score from in the league.** On average, a shot against Juventus had a {{juve_xg_per_shot_pct}} chance of going in (its xG), the lowest of the {{n_teams}} teams, also with an xG model of my own. With {{juve_shots_per_match}} shots a match, Juventus also faced the {{juve_shots_rank}} fewest.
- **Was it luck? It depends on the xG.** With StatsBomb's xG, the goals conceded are within what chance can explain. With [my own xG](#do-the-answers-hold-with-my-own-xg), which leaves out where the goalkeeper stood, they are far fewer than expected, but only just. Measured with where the shots on target were going, the goalkeepers' part of that gap is within what chance can explain ([was it the goalkeepers?](#was-it-the-goalkeepers)).
- **Why so hard to score from? Half of it was where the shots came from.** The other half: from the same places, the shots against Juventus were still less likely to go in ([one level deeper](#one-level-deeper-why-were-the-chances-weak)). Headers, pressure and the kind of the last pass explain only {{kinds_share}} of this other half; I expected {{kinds_expected_pct}} or more ([two levels deeper](#two-levels-deeper-what-is-the-how-part-made-of)).
- **Was it only Juventus? No.** In the same season, {{same_way_teams}}, the best defences of {{n_same_way}} other big leagues, also conceded few goals by facing few shots and weak chances ([was it only Juventus](#was-it-only-juventus)).
- **Why so few shots? Fewer attacks are only {{possession_part_share}} of the answer.** The rest: fewer of the opponents' attacks reached the final third, and fewer of those ended in a shot ([why so few shots](#why-so-few-shots)).

**One-page summary:** [English](docs/summary_en.md) ([PDF](docs/summary_en.pdf)) · [Japanese](docs/summary_ja.md) ([PDF](docs/summary_ja.pdf)) · **Full method and every number:** [docs/details.md](docs/details.md)

![Juventus allowed the weakest chances, but not the fewest](results/charts/1_chances.png)

## Question and hypothesis

- **Question:** Why did Juventus concede so few goals?
- **Hypothesis**, written before any analysis: Juventus allowed the fewest and the weakest chances in the league, and their goals conceded were about what xG predicted. So the main reason was how they defended, not their goalkeeper or luck.

> **xG (expected goals):** for each shot, the chance that it becomes a goal, from StatsBomb's model (based on many similar past shots). A team's xG conceded is the sum over all the shots it faced.

For every question below, the rules for judging the answer were fixed and committed before any of its results was calculated, starting with [the rules in PLAN.md](PLAN.md#6-analysis-rules-fixed-on-2026-11-18-before-any-result-was-calculated). All {{n_teams}} teams are measured in the same way, from the shots of their opponents. Penalties are left out of the main numbers. "Within what chance can explain" means that {{far_fewer_pct}} or more of {{n_replays}} random replays (or random sets of matches) were as extreme.

## What I found

- **The weakest chances: supported.** The average shot against Juventus had a {{juve_xg_per_shot_pct}} chance of going in, the lowest of the {{n_teams}} teams.
- **The fewest chances: not supported, but close.** {{juve_shots_per_match}} shots per match, the {{juve_shots_rank}} fewest. {{fewest_shots_team}} faced {{shots_gap_text}} fewer in the season, but more dangerous ones.
- **Goals about what xG predicted: consistent with the data.** {{juve_goals_from_shots}} goals from non-penalty shots against {{juve_xg}} xG. In {{replay_share}} of the replays of the season, Juventus conceded as few, so the gap is within what chance can explain.
- **Possession explains part of the low numbers.** Counted per 100 opponent possessions, Juventus is {{juve_shots_per_100_rank}} on shots and {{juve_xg_per_100_rank}} on xG.

Details: [the first question](docs/details.md#what-i-found).

## One level deeper: why were the chances weak?

**Half from where the opponents shot, half from how.** Each shot was compared with the league's shots from the same place (one of {{n_zones}} zones by distance and angle). Shots from the same places as those against Juventus had an xG per shot {{where_points}} points below the league's {{league_xg_per_shot_pct}} (**where**), and from those places the shots against Juventus were another {{how_points}} points lower (**how**). Both parts are the lowest of the {{n_teams}} teams and supported. More defenders in the shooting lane do not explain the how part ({{defenders_rank}} of {{n_teams}}, not supported).

![From the league's xG per shot to Juventus's, in two steps: where and how](results/charts/4_where_how.png)

Details: [method, check and the distance chart](docs/details.md#one-level-deeper-why-were-the-chances-weak).

## Two levels deeper: what is the how part made of?

**Not what I expected.** Headers, pressure on the shooter and the kind of the last pass explain only {{kinds_share}} of the how part; before the results, I expected {{kinds_expected_pct}} or more. None of the three is supported. Most of the how part is something these kinds do not explain.

![The how part of Juventus, split into headers, pressure, the last pass and the rest](results/charts/5_how_kinds.png)

Details: [the model and each kind](docs/details.md#two-levels-deeper-what-is-the-how-part-made-of).

## Why so few shots?

**Fewer attacks are only {{possession_part_share}} of the answer.** Juventus faced {{entries_juve_shots}} non-penalty shots per match, against {{entries_league_shots}} in the league. The gap splits into three steps: fewer opponent possessions ({{possession_part_share}}), a lower share of them reaching the final third ({{entry_part_share}}; {{entries_rank}} lowest, supported) and fewer shots once there ({{shots_per_entry_part_share}}; {{shots_per_entry_rank}} lowest, supported). I expected the attacks to stop mostly before the final third; they did not. The data shows where the attacks stopped, not whether Juventus stopped them or the opponents did not try.

![From the league's shots per match to Juventus's, in three steps](results/charts/6_entries.png)

Details: [method, check and Napoli's different way](docs/details.md#why-so-few-shots).

## Do the answers hold with my own xG?

**The weakest chances hold; the answer on luck sits on the line.** StatsBomb's xG model is not public and also uses where the goalkeeper stood. So I built my own (a logistic regression on the place, the kind of shot and the defenders, but not the goalkeeper), with each team's shots measured by a model fitted on the other {{n_other_teams}} teams. With it, Juventus again allowed the weakest chances. But Juventus conceded {{juve_goals_from_shots}} goals against {{own_juve_xg}} expected, and only {{own_replay_share}} of the replays were as low: just under the {{far_fewer_pct}} line (the exact chance is {{own_exact_chance}}, just over it).

![Juventus's goals against the goals expected by three xG models](results/charts/7_own_xg.png)

Details: [the model, how well it predicts, and the check with the goalkeeper's position](docs/details.md#do-the-answers-hold-with-my-own-xg).

## Was it the goalkeepers?

**Their part is within what chance can explain.** Adding where each shot on target was going (post-shot xG) splits the gap to my xG into two parts of about the same size: the shots (blocked, off target or within reach) and the goalkeepers. The goalkeepers let in {{gk_goals_below}} goals fewer than an average goalkeeper would have, the {{gk_rank}} furthest below of the {{n_teams}} teams, but {{gk_replay_share}} of the replays were as low. This does not prove they were only average: one season is short.

![From the goals my xG expected to the goals Juventus conceded, in two steps: where the shots went and the goalkeepers](results/charts/9_goalkeepers.png)

Details: [post-shot xG, each goalkeeper, and the check](docs/details.md#was-it-the-goalkeepers).

## Was it only Juventus?

**No.** StatsBomb's open data also has La Liga, the Premier League and Ligue 1 of 2015/16. Of the {{n_other_best}} other best defences, {{same_way_teams}} conceded few goals in the same way as Juventus: fewer shots and weaker chances than their own league, and goals within what chance can explain. {{not_same_way_text}}

![Two of the four other best defences conceded few goals the same way](results/charts/10_leagues.png)

Details: [the table of all five teams, the check and the stricter line](docs/details.md#was-it-only-juventus).

## So what

> Judge a defence by the quality of the chances it allows, not only by how many shots or goals it concedes.
>
> Before explaining a headline number, break it into its drivers: Juventus's record came from very few shots and the weakest chances in the league, and with StatsBomb's xG, luck is not needed to explain it. With my own xG, the weakest chances hold, but the answer on luck sits on the line. Where the shots on target were going splits that gap into two parts of about the same size, and the goalkeepers' part is within what chance can explain. The few shots came only partly from the opponents having the ball fewer times ({{possession_part_share}} of the gap); the rest came from a lower share of their attacks reaching the final third and fewer shots once there. One level deeper, the weak chances came about half from where the opponents shot and half from how. Two levels deeper, the kinds of shots that I expected to explain most of the how part explain only {{kinds_share}} of it: test an explanation before you tell it. And Juventus was not alone: {{n_same_way}} of the {{n_other_best}} other best defences of the season conceded few goals in the same way.

## Main limitations

- **One season, one data provider.** The main xG is StatsBomb's model. My own xG checks it, but uses the same data and is fitted on this one season.
- **"Within chance" is not proof of no luck.** The replays would have called the goals "far fewer than xG" only if Juventus had conceded {{far_fewer_max_goals}} or fewer.
- **Stopped, or not tried.** Few entries or few shots can mean that Juventus stopped the attacks, or that the opponents chose to attack less. The data cannot tell these apart.
- **Event data only.** It shows where the other players were only at the moment of a shot.
- **{{n_later_tests}} more tests**, each at {{supported_pct}}, so at least one could come out positive by luck alone. With a stricter line that allows for them, the shots once in the final third and the far fewer goals than my xG would not pass.

All the limitations, and how the data was checked: [docs/details.md](docs/details.md#limitations).

## How to rerun

You need Python `3.12`. The data download is about {{download_gb}}. In Windows PowerShell, from the project folder:

```powershell
py -3.12 -m venv .venv
.venv\Scripts\python -m pip install -r requirements.txt
.venv\Scripts\python run_all.py
```

`run_all.py` runs the steps in [`src/`](src/) in order: it downloads {{n_files}} files from one fixed version (commit) of StatsBomb's open data, checks them, calculates the measures, draws the charts, writes this README, the details page and the one-page summaries, and prints the summaries to PDF. The last step needs Microsoft Edge or Google Chrome; without them, it is skipped. A second run gives exactly the same tables, charts and text, byte for byte, and leaves the PDFs as they are. The tests of the key calculations: `.venv\Scripts\python -m pytest`.

This was also checked from a clean start, in a fresh clone with a new virtual environment and a new download: everything came out the same, byte for byte ([DECISIONS.md](DECISIONS.md#d64--2026-12-15--a-second-rerun-from-a-clean-start-and-cut-off-downloads-stopped-m11)). Every data file is checked against the fingerprints in [`results/data_manifest.csv`](results/data_manifest.csv). If the download stops because of the network, run the same command again: the complete files are kept.

## How this was built

The code was written with an AI coding assistant (Claude Code). The question, hypothesis, data checks, chart choices and interpretation are mine. Every decision is logged in [DECISIONS.md](DECISIONS.md), with the options I considered and the reason for my choice.

## Files

| Path | What it is |
|---|---|
| [`run_all.py`](run_all.py) | runs every step, in order |
| [`src/`](src/) | the steps: download, data checks, measures, charts, text, PDFs |
| [`templates/`](templates/) | the text of this README, of the details page and of the summaries, with a placeholder for every number |
| [`results/`](results/) | the tables and charts written by the steps |
| [`reference/`](reference/) | the official final table, typed in from two public sources |
| [`docs/`](docs/) | the details page, the one-page summaries (Markdown and PDF), and a summary of StatsBomb's terms |
| [`tests/`](tests/) | tests of the key calculations |
| [`PLAN.md`](PLAN.md), [`DECISIONS.md`](DECISIONS.md) | the plan, and every decision with its options and reason |

## Data

**Data: StatsBomb.** This project uses StatsBomb's free open data, under the StatsBomb Public Data User Agreement ([my summary of the terms](docs/statsbomb_terms.md)). The raw data is not in this repository: `run_all.py` downloads it.

<img src="{{logo_url}}" alt="StatsBomb" width="240">
