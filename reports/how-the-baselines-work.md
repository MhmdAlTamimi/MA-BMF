# How the baselines work

This file explains the data and the two systems behind [baseline-results.md](baseline-results.md).

## 1. Overview

We give a system documents one by one, in date order. Each document states one fact. Sometimes a new document disagrees with a fact that is already stored. We look at what the system then gives as the current value.

One real example is used throughout: **who is the CEO of the company VimpelCom?**

## 2. Words used

| Word | Meaning | Example |
|---|---|---|
| **Fact** | Something that has one value at a time | The CEO of VimpelCom |
| **Value** | The answer for that fact | Jo Lunder |
| **Document** | A dated text that states a value | "Jo Lunder is the chief executive officer of VimpelCom.", 28 June 2001 |
| **Conflict** | A new document gives a different value from the stored one | Stored: Jo Lunder. New: Alexander Izosimov |
| **Label** | What we know about the document and the system does not see | "real change" |

## 3. The data

### Wikidata set

Wikidata is a public database. For each fact, it gives the values and their start and end dates. From these we wrote one sentence per document.

The first four documents about VimpelCom:

| Date | Document | Label |
|---|---|---|
| 28 June 2001 | Jo Lunder is the chief executive officer of VimpelCom. | First value |
| 28 June 2002 | Jo Lunder is the chief executive officer of VimpelCom. | Confirmation |
| 27 October 2003 | Alexander Izosimov is the chief executive officer of VimpelCom. | Real change |
| 12 June 2005 | Jo Lunder is the chief executive officer of VimpelCom. | Outdated repeat |

The system receives only the date and the sentence. We use the label afterwards, to check the result.

The whole set has 317 documents about 54 facts:

| Label | Meaning | Documents | Conflict? |
|---|---|---|---|
| First value | The first time a fact appears | 54 | No |
| Confirmation | Repeats the value that is true now | 171 | No |
| Real change | The value really changed | 61 | Yes |
| Outdated repeat | Repeats an old value after the change | 21 | Yes |
| False claim | A value that was never true | 10 | Yes |

The facts are of seven kinds: CEO, chairperson, head of state, head of government, head coach, capital city and place of birth.

**What we added, how, and why**

Wikidata has only facts and dates. It has no documents and no wrong values, so we had to make them.

| What we added | How | Why |
|---|---|---|
| The sentences | One fixed sentence for each kind of fact, such as "X is the capital of Y." | The systems read text, not database records |
| Confirmations | The true value is repeated on a random date while it is still true, about once every four years | To check that the system does not see a conflict where there is none |
| Outdated repeats | After about 30 in 100 real changes, the old value is repeated 1 month to 3 years later | To check whether the system goes back to an old value |
| False claims | For about 5 in 100 true documents, we add one with a value taken from another fact of the same kind, such as "Kolonia is the capital of Canada." | To check whether the system believes something that was never true |

We chose these amounts ourselves. They do not come from a study of how often real documents are wrong.

### HoH set, edited by us

HoH is a published dataset made from Wikipedia. Each record has a question, an old answer and a new answer, each with its sentence and date.

| Part | Example |
|---|---|
| Question | How many stations do MBTA Commuter Rail trains run to? |
| Old answer | 134 |
| New answer | 135 |

The set has 246 documents about 80 questions, which we picked at random:

| Label | Documents | Where they come from |
|---|---|---|
| First value | 80 | HoH |
| Real change | 88 | HoH |
| Confirmation | 51 | Added by us |
| Outdated repeat | 27 | Added by us |

There are no false claims.

**What we edited, how, and why**

HoH has only the old and the new sentence for each question. It was made for testing answers to questions, not for documents that arrive over time.

| What we edited | How | Why |
|---|---|---|
| Article title | Written in front of each sentence and question | Many sentences do not say what they are about. "Trains run to 135 stations" does not name the train network |
| Confirmations | The newest sentence is copied to some of the later months | Same reason as in the Wikidata set |
| Outdated repeats | After about 30 in 100 real changes, the old sentence is copied to a later month | Same reason as in the Wikidata set |

We did not change the wording of the HoH sentences. We did not add false claims, because then the set would no longer show real Wikipedia changes only.

## 4. Graphiti

Graphiti stores each fact as a link between two things, with a start date and an end date. A fact without an end date is current.

For each new document:

1. **Read.** Claude finds the names and the fact in the sentence.
   Result: *Alexander Izosimov, is CEO of, VimpelCom*. The start date is the document's date, because the sentence gives no other date.
2. **Search.** Graphiti looks for stored facts that are similar to the new one. The main search returns up to 10. No Claude is used here.
   Result: *Jo Lunder is the CEO of VimpelCom* is among them.
3. **Detect the conflict.** Claude receives the new fact and the facts found. It is told to mark an old fact only if both cannot be true.
   Result: Claude marks the Jo Lunder fact as contradicted.
4. **Settle the conflict.** A fixed rule compares the start dates. The fact with the later start date stays current, and the other gets an end date. No Claude is used here.
   Result: Jo Lunder ends on 27 October 2003, and Alexander Izosimov is current.

**One exception.** If the new sentence is exactly the same as a stored one about the same two things, Graphiti skips steps 3 and 4 and changes nothing. This happened with the outdated repeat of 2005: Jo Lunder stayed ended, and Izosimov stayed current.

## 5. Mem0 (version 1.0.11 with graph memory)

Mem0 also stores links between two things, but without start and end dates. Each link is marked as valid or not valid.

For each new document:

1. **Read.** Claude finds the names and the links in the sentence.
   Result: *Alexander Izosimov, chief executive officer of, VimpelCom*.
2. **Search.** Mem0 looks for stored links about similar names. No Claude is used here.
   Result: *Jo Lunder, chief executive officer of, VimpelCom* is found.
3. **Detect and settle the conflict together.** Claude receives the stored links and the new sentence, and chooses which links to remove. It is told to remove links that are contradicted or outdated.
   Result: Claude chooses the Jo Lunder link, and Mem0 marks it as not valid.
4. **Store.** The new link is saved as valid. Nothing checks whether the new document could be wrong.

With the outdated repeat of 2005, Mem0 did the same again: it removed Izosimov and made Jo Lunder valid.

## 6. The difference in conflict handling

| | Graphiti | Mem0 |
|---|---|---|
| Who detects the conflict | Claude | Claude |
| Who decides which value stays | A fixed rule on dates | Claude removes the old one, and the new one is always stored |
| Keeps dates for each fact | Yes | No |
| Asks "could the new document be wrong?" | No | No |

## 7. What we changed

The code of both systems is unchanged. We replaced two parts they depend on:

- **Language model:** Claude Opus 5.5. It reads the sentences and detects the conflicts. By default, both systems use OpenAI models.
- **Embedding model:** `all-MiniLM-L6-v2`, which runs on our computer. It turns a text into numbers so that similar texts can be found in the search step. The default is also from OpenAI.

Mem0 has no place to enter a document date, so we write the date in front of the sentence.

## 8. How we get the result

After each document, we check which value the system gives as current:

- **Wikidata set:** we read it directly from the stored links.
- **HoH set:** we ask the question. The system searches what it stored, and Claude answers from what was found. Claude then compares this answer with the known answers.

If the current value is the one from the new document, we count the document as **accepted**. Accepting is correct for a real change, and wrong for an outdated repeat or a false claim.
