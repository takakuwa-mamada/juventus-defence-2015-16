# Why did Juventus concede so few goals? Serie A 2015/16

Juventus conceded only {{juve_goals_total}} goals in {{matches_per_team}} league matches in 2015/16, the fewest of the {{n_teams}} teams ({{second_goals_team}} were next, with {{second_goals_total}}). This project asks why, with StatsBomb's free event data for all {{n_matches}} matches of the season.

**Short answer: Juventus faced few shots, and those shots were hard to score from.**

- **The hardest shots to score from in the league.** On average, a shot against Juventus had a {{juve_xg_per_shot_pct}} chance of going in (its xG), the lowest of the {{n_teams}} teams, also with an xG model of my own. With {{juve_shots_per_match}} shots a match, Juventus also faced the {{juve_shots_rank}} fewest.
- **Was it luck? It depends on the xG.** With StatsBomb's xG, the goals conceded are within what chance can explain. With [my own xG](#do-the-answers-hold-with-my-own-xg), which leaves out where the goalkeeper stood, they are far fewer than expected, but only just. Measured with where the shots on target were going, the goalkeepers' part of that gap is within what chance can explain ([was it the goalkeepers?](#was-it-the-goalkeepers)).
- **Why so hard to score from? Half of it was where the shots came from.** The other half: from the same places, the shots against Juventus were still less likely to go in ([one level deeper](#one-level-deeper-why-were-the-chances-weak)). Headers, pressure and the kind of the last pass explain only {{kinds_share}} of this other half; I expected {{kinds_expected_pct}} or more ([two levels deeper](#two-levels-deeper-what-is-the-how-part-made-of)).
- **Was it only Juventus? No.** In the same season, {{same_way_teams}}, the best defences of {{n_same_way}} other big leagues, also conceded few goals by facing few shots and weak chances ([was it only Juventus](#was-it-only-juventus)).
- **Why so few shots? Fewer attacks are only {{possession_part_share}} of the answer.** The rest: fewer of the opponents' attacks reached the final third, and fewer of those ended in a shot ([why so few shots](#why-so-few-shots)).

**One-page summary:** [English](docs/summary_en.md) ([PDF](docs/summary_en.pdf)) · [Japanese](docs/summary_ja.md) ([PDF](docs/summary_ja.pdf))

![Juventus allowed the weakest chances, but not the fewest](results/charts/1_chances.png)

## Question and hypothesis

- **Question:** Why did Juventus concede so few goals?
- **Hypothesis**, written before any analysis: Juventus allowed the fewest and the weakest chances in the league, and their goals conceded were about what xG predicted. So the main reason was how they defended, not their goalkeeper or luck.

> **xG (expected goals):** for each shot, the chance that it becomes a goal, from StatsBomb's model (based on many similar past shots). A team's xG conceded is the sum over all the shots it faced.

The rules for judging each part of the hypothesis were fixed and committed before any result was calculated: see [the rules in PLAN.md](PLAN.md#6-analysis-rules-fixed-on-2026-11-18-before-any-result-was-calculated) and commit [`ada634d`](https://github.com/takakuwa-mamada/juventus-defence-2015-16/commit/ada634db4f19c5ba55dfc3bf216a6a9ed6b2d269). All {{n_teams}} teams are measured in the same way, from the shots of their opponents. Penalties are left out of the main numbers, and own goals are counted separately.

## What I found

**The weakest chances: supported.** The average shot against Juventus had a {{juve_xg_per_shot_pct}} chance of going in (its xG), the lowest of the {{n_teams}} teams. Together with the small number of shots, this gave Juventus the lowest xG conceded per match: {{juve_xg_per_match}}. With an xG model of my own, Juventus is again the lowest ([the xG check](#do-the-answers-hold-with-my-own-xg)).

**The fewest chances: not supported, but close.** Juventus faced {{juve_shots_per_match}} shots per match, the {{juve_shots_rank}} fewest. {{fewest_shots_team}} faced {{shots_gap_text}} fewer in the whole season ({{fewest_shots_per_match}} per match), but more dangerous ones: a {{fewest_shots_xg_per_shot_pct}} chance per shot. The rule asked for first place, so this part of the hypothesis is not supported.

**Goals about what xG predicted: consistent with the data.** Juventus conceded {{juve_goals_from_shots}} goals from non-penalty shots, while the chances they allowed were worth {{juve_xg}} xG: {{goals_below_xg}} goals fewer than expected ({{bigger_gap_count}} had a bigger gap). To see whether a gap like this could be chance, the season was replayed {{n_replays}} times: in each replay, every shot that Juventus faced became a goal with a probability equal to its xG. {{replay_share}} of the replays ended with {{juve_goals_from_shots}} goals or fewer. Under {{far_fewer_pct}} would have meant "far fewer goals than xG", so the gap is within what chance can explain. With penalties included, the result is the same ({{replay_share_with_penalties}} of the replays). With an xG model of my own that leaves out the goalkeeper's position, this answer changes, only just: see [the xG check](#do-the-answers-hold-with-my-own-xg) and [the goalkeeper question](#was-it-the-goalkeepers).

**Possession: it explains part of the low numbers.** A team that keeps the ball gives its opponents fewer chances to attack. So the shots and xG conceded were also counted per 100 opponent possessions (a possession is one spell of play by one team, however short). On this scale, Juventus is {{juve_shots_per_100_rank}} on shots and {{juve_xg_per_100_rank}} on xG. The rule fixed in advance says that possession explains part of the low numbers unless Juventus is first on both. The fourth question splits the gap in shots into possession and two more steps, in [its own section](#why-so-few-shots).

All the results: [`results/hypothesis_tests.csv`](results/hypothesis_tests.csv) (the tests) and [`results/team_metrics.csv`](results/team_metrics.csv) (every measure for every team).

## One level deeper: why were the chances weak?

Juventus allowed the weakest chances. Why? Either the opponents shot from places where shots rarely go in (**where**), or, from the same places, their shots were less likely to go in (**how**), for example because more defenders were in the way. A second set of rules was fixed and committed before any of these results was calculated: see [the second set of rules in PLAN.md](PLAN.md#6b-rules-of-the-second-question-fixed-on-2026-11-19-before-any-result-was-calculated) and commit [`759899f`](https://github.com/takakuwa-mamada/juventus-defence-2015-16/commit/759899fbcabf277f23ff7a81e1a6e59321113d5b).

For each shot, StatsBomb's data also gives the position of the players in view at that moment (the "freeze frame"). Every non-penalty shot of the season was put in one of {{n_zones}} zones by its distance and angle to the goal ({{n_distance_groups}} groups by distance, then {{n_angle_groups}} by angle), each with about the same number of shots. The expected xG of the place of a shot is the league's average xG in its zone. For each part, Juventus's value was compared with {{n_random_sets}} random sets of whole team-matches, each with at least as many shots as Juventus faced: a part is supported if fewer than {{supported_pct}} of the random sets are as extreme.

**Where the shots were taken: supported.** The league's average xG per shot was {{league_xg_per_shot_pct}}. For shots from the same places as the shots against Juventus, it was {{juve_place_xg_per_shot_pct}}: {{where_points}} percentage points less, the lowest of the {{n_teams}} teams. Only {{where_share}} of the random sets were as low.

**How, from the same places: supported.** From those places, the shots against Juventus had an xG per shot of only {{juve_xg_per_shot_pct}}: another {{how_points}} percentage points less, again the lowest of the {{n_teams}} teams ({{how_share}} of the random sets were as low). So the gap of {{gap_points}} percentage points splits into two parts of about the same size, {{where_part_of_gap}} and {{how_part_of_gap}}, as I expected before the results.

**More defenders between the ball and the goal: not supported.** Compared with the league's shots from the same places, the shots against Juventus did not have more defenders in the way (direct free kicks, with their wall, are left out). Juventus was {{defenders_rank}} of the {{n_teams}} teams, and {{defenders_share}} of the random sets had at least as many. Without the frames that show fewer than {{min_players_in_frame}} players, the result is the same ({{check_defenders_rank}}). So the how part is not explained by the number of defenders in the way. What it is made of is the third question, in [the next section](#two-levels-deeper-what-is-the-how-part-made-of). On average, the nearest defender was {{nearest_defender_text}} than usual for the same places ({{nearest_defender_rank}} of the {{n_teams}} teams; shown, not judged).

![From the league's xG per shot to Juventus's, in two steps: where and how](results/charts/4_where_how.png)

**How far from the goal (shown, not judged).** On average, the shots against Juventus were taken {{juve_shot_distance}} yards from the centre of the goal, the farthest of the {{n_teams}} teams (the league's average: {{league_shot_distance}} yards). In the chart below, each ring is one of the {{n_distance_groups}} distance groups of the zones, and holds {{ring_league_share}} of the league's shots. Only {{nearest_ring_share}} of the shots against Juventus came from the nearest ring (up to about {{nearest_ring_to}} yards), and {{farthest_ring_share}} from the farthest (beyond about {{farthest_ring_from}} yards).

![The shots against Juventus were taken farther from the goal: fewer from near the goal, more from far out](results/charts/8_distance.png)

All the results: [`results/where_how_tests.csv`](results/where_how_tests.csv) (the tests), [`results/where_how_teams.csv`](results/where_how_teams.csv) (every team), [`results/where_how_zones.csv`](results/where_how_zones.csv) (the zones) and [`results/where_how_distances.csv`](results/where_how_distances.csv) (the rings of the chart).

## Two levels deeper: what is the how part made of?

From the same places, the shots against Juventus were still less likely to go in. Why? A third set of rules was fixed and committed before any of these results was calculated: see [the third set of rules in PLAN.md](PLAN.md#6c-rules-of-the-third-question-fixed-on-2026-11-25-before-any-result-was-calculated) and commit [`418ebda`](https://github.com/takakuwa-mamada/juventus-defence-2015-16/commit/418ebda3e13924f26bfb24171e6dadc91530f408). They look at three kinds of shots that StatsBomb records for every shot:

- headers;
- shots under pressure: StatsBomb's mark that an opponent was pressing the shooter at that moment. It is not a measure of how much a team pressed;
- the kind of the last pass before the shot: a corner, another set piece, a cross, a through ball, another pass, or no pass.

First, a straight-line model of all the league's shots, comparing only shots in the same zone, gives how much each kind changes the xG of a shot on average. Then, for each kind, Juventus's part is that amount times how much more or less often their opponents had that kind of shot than the league's shots from the same places. What the three kinds do not explain is the rest. Each part was compared with the same {{n_random_sets}} random sets as in the section above.

**Headers: not supported.** On average, a header is worth {{header_effect_points}} percentage points less than another shot from the same zone, with the same pressure and the same kind of last pass. But the shots against Juventus were headers only {{extra_header_points}} percentage points less often than the league's shots from the same places. So the header part is close to zero: {{header_part_points}} points ({{header_rank}} of the {{n_teams}} teams; {{header_share}} of the random sets were as low).

**Under pressure: not supported.** On average, a shot under pressure is worth only {{pressure_effect_points}} percentage points less. The shots against Juventus were under pressure a little less often than the league's ({{extra_pressure_points}} percentage points less often). So this part is close to zero too: {{pressure_part_points}} points ({{pressure_rank}} of the {{n_teams}} teams; {{pressure_share}} of the random sets were as low).

**The kind of the last pass: not supported.** {{last_pass_part_points}} points, the lowest of the {{n_teams}} teams, but {{last_pass_share}} of the random sets were as low. Most of it comes from fewer shots after a through ball, the kind of last pass that is worth the most (shown, not judged).

**My expectation: not met.** Together, the three parts explain {{kinds_share}} of Juventus's how part. Before the results, I expected {{kinds_expected_pct}} or more. The rest is {{rest_points}} of the {{how_part_points}} points, the lowest of the {{n_teams}} teams (shown, not judged). So the how part is mostly something that these three kinds do not explain. Examples are the goalkeeper's position, the type of shot, or small differences of place inside a zone; this project does not test them. With one more column for headers under pressure (the check), every judgement is the same.

![The how part of Juventus, split into headers, pressure, the last pass and the rest](results/charts/5_how_kinds.png)

All the results: [`results/how_kinds_tests.csv`](results/how_kinds_tests.csv) (the tests), [`results/how_kinds_teams.csv`](results/how_kinds_teams.csv) (every team) and [`results/how_kinds_league.csv`](results/how_kinds_league.csv) (the league-wide model).

## Why so few shots?

Besides the weak chances, Juventus faced the {{juve_shots_rank}} fewest shots, and possession explains only part of this. Where did the opponents' attacks stop: before the final third, or inside it, before a shot? A fourth set of rules was fixed and committed before any of these results was calculated: see [the fourth set of rules in PLAN.md](PLAN.md#6d-rules-of-the-fourth-question-fixed-on-2026-12-02-before-any-result-was-calculated) and commit [`46cdb96`](https://github.com/takakuwa-mamada/juventus-defence-2015-16/commit/46cdb960505e5b2212629ff3a405cfc0dbb7e147).

The shots that a team faces per match are the product of three numbers: how many possessions its opponents had per match, the share of those possessions that reached the final third (the third of the pitch nearest the goal they attack) with the ball, and the shots per possession that got there (per *entry*). So the gap between a team and the league splits into three parts, one for each number, which add up exactly; they are calculated with logarithms, so the order of the steps does not matter. For the last two numbers, Juventus's value was compared with {{n_random_sets}} random sets of whole team-matches, as in the sections above, each with at least as many possessions (for the share) or entries (for the shots per entry) as Juventus faced. These numbers say where the attacks stopped, not who stopped them (see the limitations).

The league's teams faced {{entries_league_shots}} non-penalty shots per match, and Juventus {{entries_juve_shots}}: {{entries_gap}} fewer.

**Possessions: shown, not judged.** Juventus's opponents had the ball {{juve_possessions_per_match}} times per match, against {{league_possessions_per_match}} on average in the league, the fewest of the {{n_teams}} teams. This part is {{possession_part}} shots per match, {{possession_part_share}} of the gap. Possession was already judged in the first question, so it is not judged again.

**The share that reached the final third: supported.** {{juve_entry_share}} of the opponents' possessions got there, against {{league_entry_share}} in the league: the {{entries_rank}} lowest of the {{n_teams}} teams ({{lower_entry_teams}} were lower). No random set was as low. This part is {{entry_part}} shots per match, {{entry_part_share}} of the gap.

**Shots once there: supported.** {{juve_shots_per_entry}} shots per entry, against {{league_shots_per_entry}} in the league: the {{shots_per_entry_rank}} lowest. Only {{shots_per_entry_share}} of the random sets were as low. This part is {{shots_per_entry_part}} shots per match, {{shots_per_entry_part_share}} of the gap.

**My expectation: not met.** Before the results, I expected the attacks to stop mostly before the final third: at least {{entries_expected_pct}} of the last two parts together would come from the share that got there. It is {{entries_expectation_share}}: the share that got there makes {{entry_part}} shots per match of the gap, and the shots once there {{shots_per_entry_part}}.

**Two ways to few shots (shown, not judged).** {{fewest_shots_team}}, who faced the fewest shots ({{fewest_shots_per_match}} per match), did it mostly in one step: their opponents reached the final third less often than any other team's ({{fewest_shots_entry_share}} of their possessions), and this step makes {{fewest_shots_entry_part_share}} of their gap. Juventus's gap is spread over all three steps.

**Check.** A possession that starts in the final third, such as a corner, a throw-in or a free kick near the goal, or a ball won high up the pitch, always counts as reaching it. Without these possessions, both judgements are the same: Juventus is {{entries_check_rank}} lowest on the share and {{shots_per_entry_check_rank}} on the shots per entry, and {{entries_check_share}} and {{shots_per_entry_check_share}} of the random sets were as low.

![From the league's shots per match to Juventus's, in three steps](results/charts/6_entries.png)

All the results: [`results/entries_tests.csv`](results/entries_tests.csv) (the tests), [`results/entries_teams.csv`](results/entries_teams.csv) (every team, with all the possessions and in the check) and [`results/entries_league.csv`](results/entries_league.csv) (the league).

## Do the answers hold with my own xG?

Two answers of the first question rest on StatsBomb's xG: the weakest chances, and goals about what xG predicted. StatsBomb's model is not public, and it also uses the goalkeeper's position at the moment of the shot, while the hypothesis keeps the goalkeeper apart from how the team defended. So I built an xG model of my own, whose inputs I can name, and made the two judgements again with the same rules. A fifth set of rules was fixed and committed before any of these results was calculated: see [the rules of the xG check in PLAN.md](PLAN.md#6e-rules-of-the-xg-check-fixed-on-2026-12-04-before-any-result-was-calculated) and commit [`18c82cc`](https://github.com/takakuwa-mamada/juventus-defence-2015-16/commit/18c82cc9c3619a3df97c81ac75927c658feaef1c).

**My xG.** A logistic regression gives each shot its chance of becoming a goal from its place (the distance and the angle to the goal), its kind (a header or another body part, a direct free kick, under pressure, the kind of the last pass) and the defenders at that moment (how many were in the way, and how far away the nearest one was), but not from the goalkeeper's position. The shots that each team conceded get their xG from a model fitted on the other {{n_other_teams}} teams' shots, so the goals that a team conceded play no part in the xG that measures it. League-wide, my xG predicts goals a little less well than StatsBomb's: a goal has a higher xG than a shot that missed {{own_auc_pct}} of the time, against {{sb_auc_pct}} (the AUC), and the log loss is {{own_log_loss}} against {{sb_log_loss}} (lower is better; it is {{base_log_loss}} if every shot gets the league's share of goals). My xG adds up to {{own_xg_sum}} for the {{league_goals}} goals from the season's non-penalty shots, and StatsBomb's to {{sb_xg_sum}}: for the same shots, my xG is a little higher on average. As a check, everything was done again with the goalkeeper's position as well.

**The weakest chances, with my xG: supported.** By my xG, the average shot against Juventus had a {{own_juve_xg_per_shot_pct}} chance of going in, the lowest of the {{n_teams}} teams, as with StatsBomb's xG. With the goalkeeper's position as well, it is {{check_juve_xg_per_shot_pct}}, again the lowest. So this answer does not depend on the xG model.

**Goals about what my xG predicted: far fewer, but only just.** For the shots that Juventus faced, my xG expected {{own_juve_xg}} goals, against {{juve_xg}} with StatsBomb's xG, and Juventus conceded {{juve_goals_from_shots}}. In {{n_replays}} replays with my xG (with the same seed as before), {{own_replay_share}} ended with {{juve_goals_from_shots}} goals or fewer. This is under {{far_fewer_pct}}, so by the rule the goals were far fewer than my xG: the goalkeeper or luck also mattered. But only just: the replays estimate a chance that can also be worked out exactly, with no random draws, and this exact chance is {{own_exact_chance}}, just over the line. With the goalkeeper's position as well, {{check_replay_share}} of the replays ended with {{juve_goals_from_shots}} goals or fewer (the exact chance is {{check_exact_chance}}): within what chance can explain, as with StatsBomb's xG. So this answer depends on the xG model, and on whether it knows where the goalkeeper stood.

**My expectation: not met.** Before the results, I expected both judgements with my xG to be the same as with StatsBomb's xG. The weakest chances are the same; the goals, by the rule, are not. With the exact chances instead of the replays, it would have been met (shown, not judged).

**Goals minus xG (shown, not judged).** With my xG, Juventus's goals were {{own_goals_below_xg}} below xG, the {{own_gap_rank}} furthest below of the {{n_teams}} teams: {{further_below_own_xg_teams}} were further below.

![Juventus's goals against the goals expected by three xG models](results/charts/7_own_xg.png)

All the results: [`results/own_xg_tests.csv`](results/own_xg_tests.csv) (the tests), [`results/own_xg_teams.csv`](results/own_xg_teams.csv) (every team, with my xG and in the check), [`results/own_xg_league.csv`](results/own_xg_league.csv) (how well each xG predicts the league's goals) and [`results/own_xg_coefficients.csv`](results/own_xg_coefficients.csv) (the model fitted on all the league's shots).

## Was it the goalkeepers?

The hypothesis says that the main reason was how Juventus defended, not their goalkeeper or luck. So far the goalkeepers have only been tested together with luck: with my xG, Juventus conceded {{own_goals_below_xg}} goals fewer than expected, far fewer by the rule, but only just. But my xG gives each shot its chance at the moment it is struck, so it does not see what happens after that: to it, a shot that a goalkeeper saved and a shot that missed the target look the same. A sixth set of rules was fixed and committed before any of these results was calculated: see [the rules of the goalkeeper question in PLAN.md](PLAN.md#6f-rules-of-the-goalkeeper-question-fixed-on-2026-12-10-before-any-result-was-calculated) and commit [`87d9e87`](https://github.com/takakuwa-mamada/juventus-defence-2015-16/commit/87d9e87e572567d9b5be3f01bcffdd6816342c38).

**Post-shot xG.** StatsBomb records where each shot on target ended, with its height: for a goal, where it crossed the goal line; for a saved shot, where the goalkeeper stopped it. For a saved shot, the line from where it was struck through that point is carried on to the goal line. This gives where each of the season's {{n_on_target_league}} non-penalty shots on target was going. A second logistic regression gives each shot on target its chance of becoming a goal from my xG and where it was going, but not from where the goalkeeper stood: its post-shot xG. As before, the shots that each team conceded get both xGs from models fitted on the other {{n_other_teams}} teams' shots. On the league's shots on target, the post-shot xG predicts goals better than my xG alone, fitted on the same shots: a goal gets a higher chance than a saved shot {{post_auc_pct}} of the time, against {{alone_auc_pct}}, and the log loss is {{post_log_loss}} against {{alone_log_loss}}.

So the gap between a team's goals and my xG splits into two parts, which add up to it exactly:

- **the shots part**: the post-shot xG of the shots on target, minus my xG of all the shots. It is below zero when the shots were blocked, missed the target, or went where a goalkeeper can reach them;
- **the goalkeeper part**: the goals, minus the post-shot xG of the shots on target. It is below zero when the goalkeepers let in fewer goals than an average goalkeeper would have from the same shots on target.

**The goalkeeper part: not supported.** Juventus conceded {{juve_goals_from_shots}} goals from {{juve_on_target}} shots on target, whose post-shot xG adds up to {{juve_post_xg}}. So their goalkeepers let in {{gk_goals_below}} goals fewer than an average goalkeeper would have: {{gk_part_share}} of the gap to my xG, and the {{gk_rank}} furthest below of the {{n_teams}} teams. In {{n_replays}} replays of these shots on target (with the same seed as before), each a goal with a chance equal to its post-shot xG, {{gk_replay_share}} ended with {{juve_goals_from_shots}} goals or fewer (the exact chance is {{gk_exact_chance}}). This is not under {{far_fewer_pct}}, so the goalkeeper part is within what chance can explain. This does not prove that the goalkeepers were only average: to be called far fewer, they would have had to let in {{gk_far_fewer_max_goals}} goals or fewer. With the goalkeeper's position also in the post-shot xG (the check), their positioning moves to the shots part, and the goalkeeper part is {{check_gk_goals_below}} goals fewer ({{check_gk_replay_share}} of the replays, and an exact chance of {{check_gk_exact_chance}}): the same judgement.

**My expectation: not met.** Before the results, I expected the goalkeepers to have let in far fewer goals than the post-shot xG.

**The shots part (shown, not judged).** From {{post_own_juve_xg}} by my xG to {{juve_post_xg}} by the post-shot xG: {{shots_part_goals_below}} goals fewer, the other {{shots_part_share}} of the gap, and the {{shots_part_rank}} furthest below of the {{n_teams}} teams. A goalkeeper who stands well can also cause some of this part (see the limitations).

**Who was in goal (shown, not judged).** {{keeper_main}} faced {{keeper_main_on_target}} of the {{juve_on_target}} shots on target and let in {{keeper_main_goals}} goals, against a post-shot xG of {{keeper_main_post_xg}}. {{keeper_other}} faced the other {{keeper_other_on_target}} and let in {{keeper_other_goals}} (post-shot xG {{keeper_other_post_xg}}). The goalkeeper of each shot is the one in its freeze frame.

![From the goals my xG expected to the goals Juventus conceded, in two steps: where the shots went and the goalkeepers](results/charts/9_goalkeepers.png)

All the results: [`results/post_shot_tests.csv`](results/post_shot_tests.csv) (the test), [`results/post_shot_teams.csv`](results/post_shot_teams.csv) (every team, with the post-shot xG and in the check), [`results/post_shot_goalkeepers.csv`](results/post_shot_goalkeepers.csv) (Juventus's goalkeepers), [`results/post_shot_league.csv`](results/post_shot_league.csv) (how well each model predicts the league's shots on target) and [`results/post_shot_coefficients.csv`](results/post_shot_coefficients.csv) (the models fitted on all the league's shots on target).

## Was it only Juventus?

Juventus conceded few goals because it faced few shots and weak chances, and with StatsBomb's xG its goals were within what chance can explain. Is this how the best defences of other leagues did it too? StatsBomb's open data also has La Liga, the Premier League and Ligue 1 of 2015/16. A seventh set of rules was fixed and committed before any of these results was calculated: see [the rules of this question in PLAN.md](PLAN.md#6g-rules-of-the-question-on-three-more-leagues-fixed-on-2026-12-14-before-any-result-was-calculated) and commit [`aade638`](https://github.com/takakuwa-mamada/juventus-defence-2015-16/commit/aade638881a9dab5963d2bd7fe8a3cfa1fa56767). The data of the three leagues passed the same checks as Serie A, with a few changes ([`results/leagues_checks.csv`](results/leagues_checks.csv)).

**How.** In each league, the best defence is the team that conceded the fewest goals per match. {{tied_best_text}} The goals per match from non-penalty shots are the shots per match × the xG per shot × the goals per xG. So, as in [the fourth question](#why-so-few-shots), each team's gap to the average of its own league splits into three parts that add up to it: fewer shots, weaker chances, and fewer goals than xG. Each part is judged against chance, at {{supported_pct}}: the shots and the xG per shot against {{n_random_sets}} random sets of whole matches of the same league, and the goals with {{n_replays}} replays of the team's shots, as in the first question. A team conceded few goals **in the same way as Juventus** if its fewer shots and its weaker chances are supported and its fewer goals than xG is not.

**The result: {{n_same_way}} of the {{n_other_best}} other teams, {{same_way_teams}}.** {{not_same_way_text}}

{{leagues_table}}

Each cell gives the part in goals per match, the judgement, and the share of the random sets (or of the replays) that were as low. Juventus's fewer shots are supported here, although the first question said that Juventus did not face the fewest shots: that rule asked for first place in the league, and this one asks whether the shots were fewer than chance can explain.

**My expectation: met.** Before the results, I expected that some of the {{n_other_best}} other teams ({{some_low}} to {{some_high}}) conceded few goals in the same way.

**The check.** In each league, StatsBomb's xG adds up to fewer goals than were scored, by a different amount. With every shot's xG matched to its own league, the replays give the same judgement for all five teams.

**Close to the line.** These are {{n_league_tests}} more judgements, each at {{supported_pct}}. With a stricter line that allows for them ({{supported_pct}} ÷ {{n_league_tests}}, about {{league_strict_pct}}), {{league_flips_text}}, so {{n_same_way_strict}} of the {{n_other_best}} other teams would still be the same way. These {{n_label_flips}} labels rest on judgements made at {{supported_pct}}.

![{{n_same_way_cap}} of the {{n_other_best}} other best defences conceded few goals the same way](results/charts/10_leagues.png)

All the results: [`results/leagues_tests.csv`](results/leagues_tests.csv) (the judgements of the five teams, with the check and the exact chances) and [`results/leagues_teams.csv`](results/leagues_teams.csv) (every team of the four leagues, with its parts and ranks).

## The other two charts

![Goals minus xG for every team](results/charts/2_goals_vs_xg.png)

![The replays of Juventus's season](results/charts/3_replays.png)

## So what

> Judge a defence by the quality of the chances it allows, not only by how many shots or goals it concedes.
>
> Before explaining a headline number, break it into its drivers: Juventus's record came from very few shots and the weakest chances in the league, and with StatsBomb's xG, luck is not needed to explain it. With my own xG, the weakest chances hold, but the answer on luck sits on the line. Where the shots on target were going splits that gap into two parts of about the same size, and the goalkeepers' part is within what chance can explain. The few shots came only partly from the opponents having the ball fewer times ({{possession_part_share}} of the gap); the rest came from a lower share of their attacks reaching the final third and fewer shots once there. One level deeper, the weak chances came about half from where the opponents shot and half from how. Two levels deeper, the kinds of shots that I expected to explain most of the how part explain only {{kinds_share}} of it: test an explanation before you tell it. And Juventus was not alone: {{n_same_way}} of the {{n_other_best}} other best defences of the season conceded few goals in the same way.

## How the data was checked

Before any analysis, the data passed all {{n_checks}} checks below ([`results/data_checks.csv`](results/data_checks.csv)). They check StatsBomb's data against itself (for example, the goals in the events add up to the final score of every match) and against the official league table, typed in from two public sources ([`reference/`](reference/)). If a check fails, `run_all.py` stops before the analysis.

{{data_checks_table}}

## Limitations

- **One season, one data provider.** The main xG is StatsBomb's model. My own xG checks the two answers that use it, but its inputs also come from StatsBomb's data, and it is fitted on this one season.
- **"Within chance" is not proof of no luck.** One season is short: the replay would have called the goals "far fewer than xG" only if Juventus had conceded {{far_fewer_max_goals}} or fewer. Likewise, the goalkeeper part would have been supported only if the goalkeepers had let in {{gk_far_fewer_max_goals}} or fewer.
- **The goalkeeper's part and luck cannot be fully separated.** xG measures the chance at the moment of the shot. The post-shot xG adds where each shot on target was going, but not how hard it was struck (see below). StatsBomb's xG also uses the goalkeeper's position, so part of the goalkeeper's positioning may count as weak chances; without it, in my xG, the goals are far fewer than expected, only just. But the goalkeeper's position is also a sign of the situation: a goalkeeper far off the line usually means a one-on-one.
- **Possessions are counted, not timed.** Every possession counts once, however short. This is not the share of time on the ball.
- **Event data only.** The data shows what happened on the ball. It shows where the other players were only when a shot was taken, and not always for every player. So a team counts as in the final third only when it has the ball there.
- **What "how" means.** The how part is everything that is not the place: the pressure on the shooter, the body part, the type of shot, the goalkeeper's position, and small differences of place inside a zone. So it is not only how well Juventus defended. StatsBomb's xG may already use some of the players' positions.
- **A simple model of my own.** In my xG, each input changes the odds of a goal by the same factor wherever the shot is. It is fitted on this season only, so it adds up to about this season's goals, a little more than StatsBomb's xG; this makes "far fewer than my xG" a little more likely.
- **Where a saved shot was going is estimated.** For a saved shot, StatsBomb records where the goalkeeper stopped it, not where it would have crossed the goal line. So the side is carried on along a straight line, and the height is kept as recorded. A shot that dips or curls, or one saved far in front of the goal, is placed less exactly.
- **What the post-shot xG does not know.** The data does not say how hard a shot was struck, or how late it changed direction, for example after a touch off a defender. So these end up in the goalkeeper part.
- **What the goalkeeper makes the shooter do.** A goalkeeper who stands well can make shooters aim wide or shoot within reach. This shows in the shots part, not in the goalkeeper part, so the goalkeeper part can be smaller than all of the goalkeepers' work.
- **{{n_later_tests}} more tests.** The {{n_tests_second}} tests of the second question, the {{n_tests_third}} of the third, the {{n_tests_fourth}} of the fourth, the replay with my xG and the goalkeeper part were each judged at {{supported_pct}}, so the chance that at least one of them comes out positive by luck alone can be up to {{any_later_test_pct}}. Three of the five positive results (where, how and the share of entries: {{where_share}}, {{how_share}} and {{entries_share}} of the random sets were as low) would pass even a stricter rule that allows for the {{n_later_tests}} tests: {{supported_pct}} ÷ {{n_later_tests}}, about {{strict_pct}}. The shots per entry ({{shots_per_entry_share}}) and the far fewer goals than my xG ({{own_replay_share}} of the replays) would not.
- **Kinds, not quality.** The third question counts how often each kind of shot came, compared with the league's shots from the same places. It does not measure whether the shots of one kind were better or worse than usual: weaker headers than usual, for example, end up in the rest. The rest is what the three kinds do not explain, not a cause that was measured.
- **A straight-line model.** It assumes that each kind changes xG by the same amount in every zone, whatever the other kinds are. League-wide, pressure lowers the xG of headers more than that of other shots. The check adds this joint effect and gives the same judgements.
- **Stopped, or not tried.** A low share of entries, or few shots per entry, can mean that Juventus stopped the attacks, or that the opponents chose to sit back and attack less. The data cannot tell these apart.
- **Each team against its own league.** In the question on three more leagues, "fewer shots" and "weaker chances" mean fewer or weaker than in the team's own league, which differ: for example, La Liga had fewer shots per match than Serie A, but a higher xG per shot.
- **Matches missing in Ligue 1.** StatsBomb's open data does not have every match of Ligue 1 2015/16, including one of Paris Saint-Germain's. Every measure is per match.
- **A yes-or-no label.** "The same way as Juventus" needs three judgements, and a part close to the line can change it (see [close to the line](#was-it-only-juventus)). "Within chance" for the goals part does not mean that the goals were the same as the xG: with few shots, the replays spread widely around the xG, so this part is less often supported.
- **Restarts are new possessions.** StatsBomb starts a new possession at every corner, throw-in and free kick, even when the same team had the ball before. So when Juventus's opponents win a corner, they get one more possession, which starts in the final third and so counts as an entry. The number of possessions therefore also depends partly on the defending, and the share of entries partly on the number of set pieces. The check leaves out every possession that started in the final third, and its judgements are the same.

## How to rerun

You need Python `3.12`. The data download is about {{download_gb}}. In Windows PowerShell, from the project folder:

```powershell
py -3.12 -m venv .venv
.venv\Scripts\python -m pip install -r requirements.txt
.venv\Scripts\python run_all.py
```

`run_all.py` runs the steps in [`src/`](src/) in order: it downloads {{n_files}} files from one fixed version (commit) of StatsBomb's open data, checks them, calculates the measures, draws the charts, writes this README and the one-page summaries, and prints the summaries to PDF. The last step needs Microsoft Edge or Google Chrome; without them, it is skipped. A second run gives exactly the same tables, charts and text, byte for byte, and leaves the PDFs as they are. The tests of the key calculations: `.venv\Scripts\python -m pytest`.

This was also checked from a clean start, on Windows, after the three other leagues were added ([DECISIONS.md](DECISIONS.md#d64--2026-12-15--a-second-rerun-from-a-clean-start-and-cut-off-downloads-stopped-m11); the first check, before them, is [here](DECISIONS.md#d51--2026-12-09--a-rerun-from-a-clean-start-and-two-gaps-fixed-m11)): in a fresh clone, with a new virtual environment that has only `requirements.txt` and a new download of the data, every table, chart and text came out the same as in this repository, byte for byte, the PDFs were left as they are, and `git status` showed no change. The check found that a broken connection could leave a cut-off data file. Now a download is checked against the size that the server gives, and every data file against the fingerprints in [`results/data_manifest.csv`](results/data_manifest.csv): if one differs, `run_all.py` stops and names it. If the download stops because of the network, run the same command again: the files that are complete are kept.

## How this was built

The code was written with an AI coding assistant (Claude Code). The question, hypothesis, data checks, chart choices and interpretation are mine. Every decision is logged in [DECISIONS.md](DECISIONS.md), with the options I considered and the reason for my choice.

## Files

| Path | What it is |
|---|---|
| [`run_all.py`](run_all.py) | runs every step, in order |
| [`src/`](src/) | the steps: download, data checks, measures, charts, text, PDFs |
| [`templates/`](templates/) | the text of this README and of the summaries, with a placeholder for every number |
| [`results/`](results/) | the tables and charts written by the steps |
| [`reference/`](reference/) | the official final table, typed in from two public sources |
| [`docs/`](docs/) | the one-page summaries (Markdown and PDF), and a summary of StatsBomb's terms |
| [`tests/`](tests/) | tests of the key calculations |
| [`PLAN.md`](PLAN.md), [`DECISIONS.md`](DECISIONS.md) | the plan, and every decision with its options and reason |

## Data

**Data: StatsBomb.** This project uses StatsBomb's free open data, under the StatsBomb Public Data User Agreement ([my summary of the terms](docs/statsbomb_terms.md)). The raw data is not in this repository: `run_all.py` downloads it.

<img src="{{logo_url}}" alt="StatsBomb" width="240">
