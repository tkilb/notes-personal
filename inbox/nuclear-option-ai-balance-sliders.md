---
uid: c2716a0d-1b64-4740-94a3-4b3712ea52eb
title: nuclear-option-ai-balance-sliders
kind: ""
source: ""
date: ""
tags: []
people: []
related: []
---

# Nuclear Option AI balance sliders

## The idea
Each side has a number of AI planes it tries to keep in the air. Human players push that number down or up.

- **Reduce friendly AI per friendly player:** a human joins *your* team, so your team needs fewer AI.
- **Add friendly AI per enemy player:** a human joins the *other* team, so your team gets more AI to cope.

## The math
Start with the AI limit, subtract for teammates, add for enemies, then round up.

    AI planes = base - (friendly players x 1.0) + (enemy players x 0.6)

## Examples
All use sliders of 1.0 and 0.6, and a made-up base of 8 AI planes.
"You" means your whole team, including you.

| Situation                 | Friendly | Enemy | Math          | Your AI planes |
|---------------------------|---------:|------:|---------------|---------------:|
| Nobody playing            |        0 |     0 | 8             |              8 |
| Solo, you vs AI           |        1 |     0 | 8 - 1         |              7 |
| Four friends vs AI        |        4 |     0 | 8 - 4         |              4 |
| Ten friends vs AI         |       10 |     0 | 8 - 10        |              0 |
| One enemy, no teammates   |        0 |     1 | 8 + 0.6 = 8.6 |              9 |
| Three enemies             |        0 |     3 | 8 + 1.8 = 9.8 |             10 |
| 2 v 2                     |        2 |     2 | 8 - 2 + 1.2   |              8 |
| 4 v 4                     |        4 |     4 | 8 - 4 + 2.4   |              7 |
| Your 2 v their 5          |        2 |     5 | 8 - 2 + 3     |              9 |

## One match, step by step (your team's view)
1. Match starts, empty server: **8** AI.
2. You join: **7** AI. With you, 8 planes on your team.
3. A friend joins you: **6** AI. Still 8 planes total.
4. An enemy player joins: 6.6, rounds up to **7** AI.
5. A second enemy joins: 7.2, rounds up to **8** AI.

## Things to know
- Because 1.0 is a straight swap, teammates don't make your team bigger. Enemy players do.
- The number is a target for spawning. When it drops, planes already flying aren't removed by
  this check; they just aren't replaced until the count falls below the target.
- A team can also run short if it has no spare airframes left.
- The other team has its own sliders, worked out the same way from its point of view.
- Both sliders at 0: player count makes no difference to AI numbers.

## Where this comes from
The formula and rounding were read from the game's code (`FactionHQ.DeployAIAircraft`),
as of 2026-12-22. It isn't officially documented and a game update could change it.
