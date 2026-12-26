# MA-BMF, first version

From our discussion on 2026-12-21. It may still change. The code follows it, but it has not been run on the full dataset yet.

**Changed on 2026-12-26: simple model.** The belief now uses only Claude's estimate and the time since the last accepted change; the fact's own history (step 2 below and the strength setting) was dropped. See the new calculation at the end and NOTES.md, decision log.

Questions raised after this page was written are still open: the current formula or the sigmoid with weights, what to count as a past change, and whether to remember refused values. They are in `ma-bmf-questions-and-answers.md`, Part 2.

## The problem

A system stores facts from documents. A new document gives a different value. Did the fact really change, or is the document wrong? Graphiti and Mem0 usually accept the newer value and do not ask this question.

## The idea

Every fact has a normal speed of change. A stock price changes daily, a CEO every few years, a capital city almost never. MA-BMF checks whether a new value fits the normal speed of that fact. If it comes much too soon, MA-BMF refuses it.

**Where it should be better:** on facts that rarely change, by refusing false claims. On facts that change often, it should do about the same as the others.

## How it works

1. **Detect.** Graphiti compares the new fact with the stored facts and detects a conflict. We do not change this step.
2. **Estimate the normal speed.** Claude gives the chance, from 0 to 1, that this kind of fact changes within a year. The fact's own history then corrects this number, and soon counts more than Claude's estimate, because the history is what MA-BMF is built on.
3. **Calculate the chance of a change so far.** The longer the time since the last accepted change, the higher the chance.
4. **Decide.** If the chance reaches the threshold, the new value is accepted. Otherwise it is refused and the old value stays.

## Two examples

The documents and dates are from our Wikidata set. Claude's estimates here are invented to show the calculation. The threshold is 0.25.

| | CEO of VimpelCom | Capital of Canada |
|---|---|---|
| Stored value | Jo Lunder, June 2001 | Ottawa, February 2000 |
| New value | Alexander Izosimov, October 2003 | Kolonia, October 2000 |
| Claude's estimate for one year | 0.20 | 0.001 |
| Time since the stored value was accepted | 2.3 years | 0.7 years |
| Chance of a change in that time | 0.29 | 0.0007 |
| Decision | Accept | Refuse |
| Correct? | Yes, a real change | Yes, a false claim |

With a threshold of 0.50, the CEO change would be refused, so we start with 0.25. This shows how much depends on the threshold.

**With Claude's real estimate the CEO example comes out differently.** Claude's real estimate for a CEO is 0.13, not 0.20. The chance is then 0.22, below 0.25, so this real change is refused. The capital example does not change: Claude's real estimate is 0.01, which also refuses Kolonia.

## Settings to adjust

| Setting | Start value | Meaning |
|---|---|---|
| Threshold | 0.25 | The lowest chance at which a new value is accepted |
| Strength of Claude's estimate | 1 change | How much history is needed before it counts as much as Claude's estimate. For a CEO, about 5 years |

## Which date is used

The date that comes with the document. If there is none, the upload time.

## When we say it works

It accepts fewer false claims than Graphiti (7 of 10) without losing real changes (43 of 61). Doing better on both would be good but is not required.

## Known limits

- It cannot catch a false claim that arrives at a normal time.
- It refuses real changes that come unusually fast.
- If the first stored value is wrong, it may keep refusing the correct one.
- A conflict that Graphiti does not detect never reaches it.
- Many old, undated documents uploaded at once look like very fast changes.

## Later

- Wait for a second document instead of refusing at once
- Use documents that confirm the stored value
- Use the history of similar facts as well
- Detect more conflicts than Graphiti does
- Facts that change daily or monthly, where a chance per year is too rough. A possible solution: Claude picks a period that fits the fact (a day, a year, ten years) and gives the chance within it
- Name the type of conflict, as in the CONFLICTS paper

## The calculation

Now (simple model, 2026-12-26):
- Claude's estimate as a speed: `speed = -ln(1 - estimate)`
- Chance of a change so far: `1 - e^(-speed x years since the last accepted change)`

Before (first version, 2026-12-21, run on dev on 2026-12-23):
- Corrected speed: `s = (1 + accepted changes) / (1 / speed + years since the first document)`
- Chance of a change so far: `1 - e^(-s x years since the last accepted change)`

## Different from the proposal

The speed is a chance per year instead of a general score. The belief uses this formula instead of the weighted one. Only the fact's own history is used. Refused values are not kept.
