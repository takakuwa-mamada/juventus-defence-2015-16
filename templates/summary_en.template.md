# Why did Juventus concede so few goals?

Serie A 2015/16 · Masaki Takakuwa · Data: StatsBomb

**Question.** Juventus conceded only {{juve_goals_total}} goals in {{matches_per_team}} league matches, the fewest of the {{n_teams}} teams. Why?

**Hypothesis**, written before the analysis: they allowed the fewest and the weakest chances, and their goals conceded were about what xG predicted. So the reason was how they defended, not their goalkeeper or luck. *(xG, expected goals: for each shot, the chance that it becomes a goal, from StatsBomb's model.)*

**What the data shows** (all {{n_matches}} matches; the rules were fixed before the results)

- **The weakest chances: supported.** The average shot against Juventus had a {{juve_xg_per_shot_pct}} chance of going in, the lowest of the {{n_teams}} teams, also with my own xG.
- **The fewest chances: not supported, but close.** {{juve_shots_per_match}} shots per match, the {{juve_shots_rank}} fewest. {{fewest_shots_team}} faced {{shots_gap_text}} fewer all season, but more dangerous ones ({{fewest_shots_xg_per_shot_pct}} per shot).
- **Goals about what xG predicted: consistent, but it depends on the xG.** {{juve_goals_from_shots}} goals from non-penalty shots, against {{juve_xg}} xG. In {{n_replays}} replays of the season, {{replay_share}} ended with as few goals or fewer: within what chance can explain. With my own xG, which leaves out the goalkeeper's position, it is {{own_replay_share}}: under {{far_fewer_pct}}, so far fewer than expected, but only just.
- **Possession explains part.** Counted per 100 opponent possessions, Juventus is {{juve_shots_per_100_rank}} on shots and {{juve_xg_per_100_rank}} on xG.
- **One level deeper: where and how, about half each.** The opponents shot from worse places than the league's average ({{where_points}} points below {{league_xg_per_shot_pct}}) and, from the same places, their shots were still weaker ({{how_points}} less). Both parts were the lowest of the {{n_teams}} teams and unlikely to be chance. More defenders in the way do not explain it ({{defenders_rank}} of {{n_teams}}).

<img src="../results/charts/1_chances.png" alt="Shots conceded and the quality of the chances, for every team" width="410" align="top"> <img src="../results/charts/4_where_how.png" alt="From the league's xG per shot to Juventus's, in two steps: where and how" width="410" align="top">

**So what.** Judge a defence by the quality of the chances it allows, not only by how many shots or goals it concedes. Before explaining a headline number, break it into its drivers: Juventus's record came from very few shots and the weakest chances in the league, and with StatsBomb's xG, luck is not needed to explain it.

**How it was checked.** Before the analysis, the data passed all {{n_checks}} checks (for example, the goals add up to every final score).

**Limits.** One season and one data provider. "Within chance" is not proof of no luck. Event data shows where the other players were only when a shot was taken. The how part is everything that is not the place, not only how Juventus defended; headers, pressure and the kind of the last pass explain only {{kinds_share}} of it (I expected {{kinds_expected_pct}} or more).

Code, data checks and every decision: [github.com/takakuwa-mamada/juventus-defence-2015-16](https://github.com/takakuwa-mamada/juventus-defence-2015-16). The code was written with an AI coding assistant (Claude Code); the question, hypothesis, data checks, chart choices and interpretation are mine.

<img src="{{logo_url}}" alt="StatsBomb" width="140">
