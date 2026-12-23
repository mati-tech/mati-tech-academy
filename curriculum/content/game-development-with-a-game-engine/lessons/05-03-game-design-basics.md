---
title: Game design basics
module: 5
position: 3
minutes: 30
objectives:
  - Describe core loops and mechanics
  - Balance difficulty and rewards
  - Run playtests and act on feedback
skills: [game-design-production]
sources:
  - title: "Wikipedia: MDA framework (Mechanics, Dynamics, Aesthetics)"
    url: https://en.wikipedia.org/wiki/MDA_framework
  - title: "Jesse Schell: The Art of Game Design (lens deck)"
    url: https://schellgames.com/art-of-game-design
  - title: "Wikipedia: Flow (psychology)"
    url: https://en.wikipedia.org/wiki/Flow_(psychology)
---

## Why this matters

Code makes a game run; design makes it worth playing. Many technically solid games fail because the core activity isn't satisfying, difficulty spikes frustrate players, or rewards feel meaningless. Basic design thinking, and above all playtesting, turns a working prototype into a game people enjoy.

## Mechanics, dynamics, aesthetics

The **MDA** framework separates:

- **Mechanics**: the rules and actions (jump, shoot, collect, upgrade).
- **Dynamics**: behaviour that emerges when players use mechanics (rushing, hiding, combo chains).
- **Aesthetics**: the emotional experience (challenge, discovery, fantasy, fellowship, expression).

Designers set mechanics; players experience aesthetics. Start from the feeling you want ("tense escapes", "cosy collecting") and choose mechanics that produce it.

## The core loop

The **core loop** is the action players repeat most, with a reward that motivates repeating it: *explore → fight → loot → upgrade → explore harder areas*. Around it sit longer loops (levels, a story, unlocks). If the core loop isn't fun in a grey-box prototype, art won't fix it.

## Difficulty and flow

Players are most engaged in **flow**: challenge matched to skill. Too hard causes anxiety, too easy boredom. Techniques:

- Ramp difficulty gradually, alternating harder sections with easier recovery moments.
- Introduce one new idea at a time, then combine.
- Offer optional challenges (secrets, speedrun times) for skilled players and assist options for others.
- Measure where players fail: if 60% die at one spot, it's probably a spike, not a skill check.

```python
import math

levels = range(1, 11)
def enemy_hp(level, base=20, growth=1.18): return round(base * growth ** (level - 1))
def player_damage(level, base=5, per_upgrade=1.5): return base + per_upgrade * (level - 1)   # one upgrade per level

print("level  enemy HP  player dmg  hits to kill")
for lv in levels:
    hits = math.ceil(enemy_hp(lv) / player_damage(lv))
    print(f"{lv:5} {enemy_hp(lv):9} {player_damage(lv):11.1f} {hits:13}" + ("   <- check this jump" if lv > 1 and hits - math.ceil(enemy_hp(lv - 1) / player_damage(lv - 1)) >= 2 else ""))
```

```text
level  enemy HP  player dmg  hits to kill
    1        20         5.0             4
    2        24         6.5             4
    3        28         8.0             4
    4        33         9.5             4
    5        39        11.0             4
    6        46        12.5             4
    7        54        14.0             4
    8        64        15.5             5
    9        75        17.0             5
   10        89        18.5             5
```

A spreadsheet or small script like this shows the trend before players feel it: hits per enemy stay flat for seven levels, then exponential enemy health starts to outpace linear upgrades. Extend the table and by level 15 an enemy takes 8 hits, so fights drag. That might be intended, or it might be a balance problem worth fixing early.

## Rewards and feedback

- Reward **effort and skill**, not just time.
- Mix **predictable rewards** (coins for every enemy) with **surprises** (rare drops), but avoid manipulative loot-box mechanics.
- Give clear feedback for every action (lesson 4.1) and a sense of progress (bars, unlocks, new abilities).

## Playtesting

Playtesting is the most important design tool.

1. Test **early** with grey-box prototypes, and often.
2. Watch players **without helping**; note where they hesitate, get lost or quit.
3. Ask open questions afterwards ("What was confusing?" "What did you want to do?") rather than "Did you like it?".
4. Look for **patterns** across several testers, not single opinions.
5. Change one thing, then test again.

Players are good at telling you **where** something's wrong, less good at telling you **how** to fix it.

## Common mistakes

- **Designing for yourself only**: you know every trick.
- **Difficulty spikes** discovered only after release.
- **Adding features** instead of improving the core loop.
- **Asking leading questions** in playtests.
- **Ignoring onboarding**: players don't read tutorials; teach through level design.

## Try it

Describe the core loop of a game you'd like to make and one way you'd test whether it's fun in a week.

Possible answer: a top-down roguelite: enter a room → fight enemies with a small set of weapons → pick one of three upgrades → move to the next room; every run ends in death or victory, and permanent unlocks give new weapons. Test: a grey-box prototype with five rooms and four upgrades, played by five people for 15 minutes each, watching whether they choose to start another run.

## Summary

- MDA links rules (mechanics) to emergent play (dynamics) and feelings (aesthetics); design from the feeling you want.
- A satisfying core loop is essential; difficulty should keep players in flow with gradual ramps and recovery moments.
- Reward skill with clear feedback, model balance with numbers, and playtest early and often by watching players.

## Key terms

- **Mechanic:** A rule or action in a game.
- **Core loop:** The main repeated activity and its reward.
- **MDA framework:** Mechanics, dynamics, aesthetics.
- **Flow:** Engagement when challenge matches skill.
- **Difficulty curve:** How challenge changes over a game.
- **Playtest:** Observing people play to find design problems.
