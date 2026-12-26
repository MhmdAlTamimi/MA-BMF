# Baseline results

**Question:** when a new document disagrees with a stored fact, what does the system do?

**Systems:** Graphiti and Mem0 (version 1.0.11 with graph memory), with their code unchanged.

## Legend

The three kinds of document that disagree with a stored fact. Example: Ben was the CEO, and Cara is the CEO now.

| Name | Meaning | Example | What the system should do |
|---|---|---|---|
| **Real change** | The fact really changed | "Cara is the CEO", on the day she takes over | Accept |
| **Outdated repeat** | An old value is repeated after the change | "Ben is the CEO", after Cara took over | Not accept |
| **False claim** | A value that was never true | "Dan is the CEO" | Not accept |

**Accepted** means that right after reading the document, the system gives the document's value as the current one.

**How to read a number:** "43 of 61" means there were 61 documents of that kind, and the system accepted 43 of them.

## 1. Wikidata set

The facts and dates are real. We wrote the sentences and added the outdated repeats and false claims.

| Kind of document | Best result | Graphiti accepted | Mem0 accepted |
|---|---|---|---|
| Real change | 61 of 61 | 43 of 61 | 53 of 61 |
| Outdated repeat | 0 of 21 | 0 of 21 | 18 of 21 |
| False claim | 0 of 10 | 7 of 10 | 10 of 10 |

**Meaning:** Mem0 accepts almost everything new. Graphiti accepts no outdated repeats, but it misses some real changes and accepts most false claims.

**Where they fail, one example each:**
- **Graphiti:** after the false claim "Kolonia is the capital of Canada", it kept answering Kolonia, even when later documents said Ottawa.
- **Mem0:** Alexander Izosimov was the CEO of VimpelCom. An outdated repeat named the previous CEO, Jo Lunder, and Mem0 switched back to Lunder.

## 2. HoH set, edited by us

The sentences and changes are real Wikipedia text. We added the outdated repeats. HoH has no false claims.

| Kind of document | Best result | Graphiti accepted |
|---|---|---|
| Real change | 88 of 88 | 57 of 88 |
| Outdated repeat | 0 of 27 | 1 of 27 |

**Meaning:** on real text, Graphiti misses about one in three real changes.

**Where it fails, one example:** the number of stations of a train network changed from 134 to 135. Graphiti did not store the new number.

**Finding about the dataset:** HoH only partly fits our question. It has no false claims, and every fact in it changes.
