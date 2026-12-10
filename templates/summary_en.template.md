# Why did Juventus concede so few goals?

Serie A 2015/16 · Masaki Takakuwa · Data: StatsBomb

**The answer: Juventus faced few shots, and those shots were hard to score from.** They conceded only {{juve_goals_total}} goals in {{matches_per_team}} league matches, the fewest of the {{n_teams}} teams ({{second_goals_team}} were next, with {{second_goals_total}}). They faced the {{juve_shots_rank}} fewest shots, and the least likely to go in: with StatsBomb's xG, these two are almost the whole story.

*xG (expected goals): the chance that a shot becomes a goal. Added up, it gives the goals to expect.*

- **About as few shots as {{fewest_shots_team}}, and the hardest to score from.** Juventus faced {{juve_shots_per_match}} shots a match; {{fewest_shots_team}}, with the fewest, faced {{fewest_shots_per_match}}. A shot against Juventus had a {{juve_xg_per_shot_pct}} chance of going in on average, the lowest of the {{n_teams}} teams ({{fewest_shots_team}} {{fewest_shots_xg_per_shot_pct}}, league average {{league_xg_per_shot_pct}}), also with an xG model of my own.
- **Was it luck? It depends on the xG.** From non-penalty shots, Juventus conceded {{juve_goals_from_shots}} goals, against {{juve_xg}} expected with StatsBomb's xG. In {{n_replays}} replays of the season, where each shot goes in with the chance its xG gives, {{replay_share}} ended with {{juve_goals_from_shots}} or fewer: within what chance can explain. With my own xG, which leaves out where the goalkeeper stood, {{own_juve_xg}} were expected, and only {{own_replay_share}} of the replays ended that low: just under the {{far_fewer_pct}} line for "far fewer".
- **Why so few shots? Fewer attacks are only {{possession_part_share}} of the answer.** Juventus's opponents had the ball {{juve_possessions_per_match}} times a match, the fewest in the league (average {{league_possessions_per_match}}). The rest: fewer of their attacks reached the final third ({{juve_entry_share}}, against {{league_entry_share}}), and fewer of those ended in a shot ({{juve_shots_per_entry}} shots each, against {{league_shots_per_entry}}). Both were lower than chance can explain.
- **Why so hard to score from? Half of it was where the shots came from.** From the same distances and angles, the league's shots had a {{juve_place_xg_per_shot_pct}} chance of going in on average, {{where_points}} percentage points below the average of {{league_xg_per_shot_pct}}. The shots against Juventus were another {{how_points}} points lower. Both gaps were the largest of the {{n_teams}} teams, and unlikely to be chance.
- **And from the same places? Mostly still unknown.** No more defenders stood between the ball and the goal than for the league's shots from the same places (Juventus were {{defenders_rank}} of {{n_teams}}, counting from the most). Headers, pressure on the shooter and the kind of the last pass explain only {{kinds_share}} of it; before the results, I expected {{kinds_expected_pct}} or more.

<img src="../results/charts/1_chances.png" alt="Shots conceded and the quality of the chances, for every team" width="410" align="top"> <img src="../results/charts/4_where_how.png" alt="From the league's xG per shot to Juventus's, in two steps: where and how" width="410" align="top">

**How it was checked.** The hypothesis and its rules were on GitHub before any result was calculated. One part failed: Juventus faced the {{juve_shots_rank}} fewest shots, not the fewest. The data of all {{n_matches}} matches passed all {{n_checks}} checks.

**Limits.** One season, one data provider. Players without the ball are seen only when a shot is taken. "Harder to score from the same places" covers everything but the place, such as where the goalkeeper stood.

Code, data checks and every decision: [github.com/takakuwa-mamada/juventus-defence-2015-16](https://github.com/takakuwa-mamada/juventus-defence-2015-16). The code was written with an AI coding assistant (Claude Code); the question, hypothesis, data checks, chart choices and interpretation are mine.

<img src="{{logo_url}}" alt="StatsBomb" width="140">
