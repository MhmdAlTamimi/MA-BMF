# MA-BMF: questions, options and answers

The design questions Claude asked Mohammad about MA-BMF, the options, and his answers. Taken from the saved conversation, up to 2026-12-21.

**How to read it**
- **Options:** shortened. The option Claude suggested is marked *(suggested)*.
- **Answer:** Mohammad's own words, sometimes only the relevant part.
- **Decision:** what we agreed.
- Part 1 has the current design. Part 2 has what is still open. Part 3 has older answers and whether they still hold.

## All decisions in one table

| | Question | Decision |
|---|---|---|
| Q1 | Main aim | Give the right value more often than Graphiti and Mem0 |
| Q2 | Where to be better | Mainly on facts that rarely change |
| Q3 | Core idea | A new value should fit the fact's normal speed of change |
| Q4 | What to do when a value comes too soon | Refuse it (decided in Q9) |
| Q5 | How the normal speed is known | Claude's estimate first, then the history |
| Q6 | Whose history | Only the fact's own |
| Q7 | Who detects the conflict | Graphiti, unchanged |
| Q8 | Documents that confirm the stored value | Ignored for now |
| Q9 | When a refused value gets another chance | Never remembered; judged from the beginning if it comes again. **Being reconsidered** |
| Q10 | Form of the estimate | A chance from 0 to 1 that the fact changes within a year |
| Q11 | Threshold | Starts at 0.25, adjusted from the results |
| Q12 | When it works | Fewer false claims, without losing real changes |
| Q13 | How fast the history takes over | Quickly: Claude's estimate counts as much as 1 change |
| Q14 | Which date | The document's date; the upload time only if there is none |
| Q15 | Is this what you mean by MA-BMF? | Yes, for now |

---

# Part 1. The current design (2026-12-21)

### Q1. What should MA-BMF give us when a conflict appears?
- A. The right value: it decides by itself
- B. How likely each explanation is, and why *(suggested)*
- C. Noticing the conflict: it misses none

**Answer:** "I would say both A and C, I really lean into A because of the ability to measure how good we can perform over other framworks [...] B also would partly make sense in terms of the "CONFLICTS" paper that classifies conflicts, but I think the scope of the change would be bigger and part of future work"

**Decision:** A is the main aim. B is future work.

### Q2. Where should MA-BMF be better than the others?
- A. On facts that rarely change, by refusing false claims *(suggested)*
- B. On facts that change often

**Answer:** "yes, it should mainly win on facts that rarely change, but that doesn't mean we disregard the facts that rarely change [...] a user in close-domain using our framework [...] the data is orders in a menu or stock market prices, they change daily, or monthly. [...] maybe it shouldn't change often, and it change daily twice, isn't that a conflict or a red flag?"

**Decision:** A. Facts that change often should still work about as well as in the other systems.

### Q3. Is this the core idea?
> Every kind of fact has a normal speed of change. When a new value arrives, MA-BMF checks whether the change fits that speed. If it fits, the new value is easy to accept. If it comes much too soon, it is a red flag.

**Answer:** "I would say so yes, with caution it might be editer or added a bit or have other factors later on."

**Decision:** Yes. Other factors may be added later.

### Q4. What should MA-BMF do when it raises a red flag?
- A. Keep the old value and wait for later documents *(suggested)*
- B. Accept the new value, with a warning
- C. Refuse the new value

**Answer:** "maybe A is the straightforward and smarter solution. but later we can go with a stricter simpler solution as C?"

**Decision:** A at first. **Changed to C by Q9.**

### Q5. How does MA-BMF know the normal speed of a fact?
- A. Claude estimates it
- B. It learns from the stored history
- C. Both *(suggested)*

**Answer:** "yes both, start with Claude's estimate then correct with history"

**Decision:** C.

### Q6. Whose history should correct the estimate?
- A. Only this fact's own history *(suggested)*
- B. The history of all facts of the same kind
- C. Both

**Answer:** "I think I would say A but we need to make sure for later we have it as future work as both maybe its beneficial."

**Decision:** A now. C is on the later list.

### Q7. Who should notice the conflict?
- A. Graphiti, as it does now
- B. A simple rule of our own: for a fact with one value at a time, any different value is a conflict *(suggested)*

**Answer:** "I would say we start simply with grpahiti since we can measure our performance against baseline"

**Decision:** A. Mohammad added later: "my idea was to compare scientifically not to stick to something, so graphiti we measure them, and we do our own changes then compare". So Graphiti is something to compare with, and MA-BMF may change any step later.

### Q8. What should a confirmation change?
A confirmation is a document that repeats the stored value.
- A. When the value was last known to be true *(suggested)*
- B. How many times it was confirmed
- C. Both

**Answer:** "I think we skip this for now, we assume we skip confirmations. and put for things to check for"

**Decision:** Ignored for now, on the later list.

### Q9. When does the waiting after a red flag end?
- A. When a second document gives the same new value *(suggested)*
- B. Never: the new value is refused

**Answer:** "I think B for now and we let A for later because it might complicate stuff regarding storing the fact and its belief for each fact etc."

**Decision:** B. Nothing about refused values is kept. **Being reconsidered, see Part 2.**

### Q10. In what form do we write down the normal speed?
- A. A time between changes, for example "every 5 years" *(suggested)*
- B. A score between 0 and 1

**Answer:** "a percent of how often this fact might change in next year for example from 0 to 1?"

**Decision:** Mohammad's own option: the chance, from 0 to 1, that this kind of fact changes within the next year.

### Q11. How high should the threshold be?
- A. Low, for example 0.05 *(suggested)*
- B. In the middle, 0.50

**Answer:** "we can start with 0.5 or 0.25 then lower or change based on results, its a parametrr", and "I would call it a threshold not a cutoff right?"

**Decision:** Start at 0.25. It is adjusted on the dev half only. The word is "threshold".

### Q12. What result would make you say "MA-BMF works"?
- A. Fewer false claims, and about the same real changes as Graphiti *(suggested)*
- B. More real changes accepted
- C. Better on both

**Answer:** "it would be great if we did better in both, but if we better in one thing, like A, then fine we can optimize latrer"

**Decision:** A. Better on both would be good but is not required.

### Q13. How quickly should the history correct Claude's estimate?
- A. Slowly: the estimate counts as much as 10 years of history *(suggested)*
- B. Quickly: as much as 1 or 2 years

**Answers**
1. "the "10 years" I think should be the acual number of changes not the timestamp or vice versa?" The strength was then written as a number of changes, starting with 2.
2. "I think we should do it vice versa then, its better to rely on the history, because that is our premise"

**Decision:** Claude's estimate counts as much as **1 change**, so the history takes over sooner.

### Q14. Which date does MA-BMF use?
- A. The date that comes with the document *(suggested)*
- B. The upload time

**Answer:** first "I would say upload honestly, just that its easier now", then "Can we do both somehow?", then "yes, agree" to the combined rule.

**Decision:** The document's date first, and the upload time only if there is none. Every document in our dataset has a date, so the second part is not in the code yet.

### Q15. Is this what you mean by MA-BMF?
> Every fact has a normal speed of change. MA-BMF starts with Claude's estimate of that speed and soon relies mainly on the fact's own history. When a new value comes much too soon, it refuses it. Otherwise, it accepts it.

**Answer:** "yes, this is currently what I mean by MA-BMF, though we might change it later or edit."

**Decision:** Yes. The code was then changed to match.

---

# Part 2. Raised after the code change, still open (2026-12-21)

### A. The current formula, or the sigmoid with weights?
- Keep the current formula for the first run *(suggested)*
- Go back to the sigmoid with weights

**Answer so far:** "I thought we gonna stick to the sigmoid function to a belief state it outputs and we have the weights for the variables like history". After seeing the formula, Mohammad discussed its inputs but did not choose.

**Note:** Claude replaced the sigmoid as a result of Q10 to Q13, but never asked about it directly.

### B. Count accepted changes, or all arrived values?
- Accepted: only changes MA-BMF accepted *(suggested, if it can correct a wrong refusal)*
- Arrived: every different value that arrives

**Answer so far:** first "I think it should be arrived because if it is accepted and it didn't accept anything it will be stuck in a loop". Later he agreed with accepted "if MABMF can fix that", and said that arrived has a gap: a batch of changes on one fact would change it.

**Note:** counting only accepted changes was in the calculation on the design page, but was never asked as its own question. The same loop was found on 2026-12-14 and solved differently then (see Part 3). Claude should have said so.

### C. Remember refused values?
- Remember a refused value, and raise its belief when a later document repeats it *(suggested)*
- Keep Q9 as it is

**Answer:** not given yet. If yes, the next question is how much a second document should raise the belief.

### D. Ask Claude "how many times a year" instead of a chance from 0 to 1?
Suggested by Claude for facts that change daily, such as stock prices.

**Answer:** "changing that questions to the count, it just doesn't make sense to be a mutability question."

**Decision:** No. The question stays a chance from 0 to 1. For daily facts, a period that fits the fact (a day, a year, ten years) was suggested for later.

### E. Start the full run on the dev half?
**Answer:** not given yet.

---

# Part 3. Older answers, and whether they still hold

From the proposal (2026-11-21) and the first MA-BMF code (2026-12-13 and 14). Only questions about the method are listed, not those about writing the proposal, tools or data.

| Question | Options | Answer | Now |
|---|---|---|---|
| Which facts should it cover? | Facts with one value at a time *(suggested)* / all facts / not decided | All facts, keep general | The code handles 7 declared kinds of facts, each with one value at a time |
| What should the belief use? | Mutability / time gap / repeated sources / source reliability | Mutability, time gap, and "How many times this fact changed" | Still holds |
| What happens to the two claims? | Report the belief only *(suggested)* / also pick a current value | Report belief only | Replaced by Q1: it decides |
| Who matches a new claim to a stored fact? | Our own match *(suggested)* / the framework's search / both | Framework's search only | Still holds (Q7) |
| How is the belief computed? | Options in words *(suggested)* / words only / original formulas | "a simplified logstic regression [...] to output a value or probability between 0 and 1 is fine" | Open (Part 2, A) |
| Which time gap? | Both *(suggested)* / since the last change / since the value was last seen | Both | Only since the last change, because confirmations are skipped (Q8) |
| How is mutability refined? | Weighted mix of estimate and history *(suggested)* / let the regression combine them | Weighted mix | Same idea, new formula (Q5, Q13) |
| How many thresholds? | One *(suggested)* / two | One | Still holds |
| Which thresholds are reported? | Many plus one main *(suggested)* / the same plus a new research question / 0.5 only | "3 different thresholds maybe 0.25, 0.5 and 0.75" | To decide when we plan the experiments |
| How are the sigmoid's weights set? | Tuned on dev data / starting values with written reasons / given by the team | Starting values with written reasons | Not used now (Part 2, A) |
| Which framework is it built on? | Graphiti *(suggested)* / Graphiti and Mem0 / Mem0 | Graphiti | Still holds |
| How are facts grouped? | Declare the relation types *(suggested)* / our own grouping / leave as is | Declare the relation types | Still holds |
| What does Claude see for the estimate? | The kind of fact only *(suggested)* / kind and name / try both | The kind of fact only | Still holds |
| How are past changes counted? | By belief, plus changes a document states *(suggested)* / by belief only / accepted plus stated / accepted only | "Can you explain more the issue", then "Lets go with these options" (recorded as the suggested one) | Replaced by accepted only; open again (Part 2, B) |
| The first results refused most real changes. What next? | Tune and test a new input / tune only / pause and discuss | Pause and discuss | Led to the discussion in Part 1 |
