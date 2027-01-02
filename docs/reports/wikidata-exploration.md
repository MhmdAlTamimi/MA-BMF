# Wikidata exploration

We checked whether the recorded histories support both outcomes before cleaning. The audit includes capitals, which were excluded from the final study.

## Answer

- **Predicting whether a value stays unchanged is feasible** for CEO, head coach and chairperson, with 373 to 1,390 five-year cases each. Head of state and head of government have only 82 and 74, so their separate results will be uncertain.
- **Capital is not usable.** One country of 42 has a capital with a recorded end that covers the proposed cutoff.
- **This data can hardly tell persistence and validity apart.** They differ only when a value is replaced and then returns. That happens in 0 of 3,068 one-year cases, 10 of 2,697 three-year cases and 12 of 2,341 five-year cases.
- **The usable cases are not a representative sample.** A holder counts only if an end date is recorded, which leaves out people still in office. See [Bias](#bias).

For the final numbers see the [data summary](wikidata-cases.md). Run `python -m src.datasets.wikidata.explore --details` to reproduce the audit tables. Omit `--details` for one line.

<details>
<summary>Source, audit tables, examples and sampling limits</summary>

## Source

Six files downloaded from the Wikidata query service on 14 December 2026 using the queries included in the snapshot. They hold 60,921 rows, and each file's count matches the plan. The query limits what we can see:

- **A start date is required.** Statements without one are missing, and the files cannot show how many. A period with nobody recorded may therefore have had a holder.
- **A missing end is allowed**, and its reason is not saved. The person may still be in office, or nobody entered the end.
- **Countries only** for head of state, capital and head of government: items whose best-ranked type is exactly "country" (Q6256).
- **Deprecated statements are left out.** The rank of the others, their references and their statement IDs were not saved. We cannot tell a repeated statement from one statement with two dates, and there are no confirmation dates.
- **Labels** for head coach and chairperson were fetched for 1,500 entities each. We use labels only for display.

## Rows

Each cell gives the full file, then in brackets the rows that can touch 2000–2025. A row without an end can touch any year after its start.

| | CEO | Head coach | Head of state | Capital | Chairperson | Head of government |
|---|---:|---:|---:|---:|---:|---:|
| Rows | 7,388 (6,455) | 15,186 (12,894) | 957 (594) | 95 (40) | 36,052 (23,368) | 1,243 (762) |
| Entities | 5,037 (4,750) | 3,971 (3,775) | 196 (194) | 42 (37) | 16,602 (14,325) | 185 (182) |
| Exact duplicates | 1 (1) | 0 (0) | 0 (0) | 0 (0) | 12 (2) | 1 (0) |
| Unknown person or place | 52 (46) | 3 (2) | 0 (0) | 0 (0) | 118 (75) | 1 (1) |
| Unreadable start | 1 (0) | 0 (0) | 0 (0) | 2 (0) | 1 (0) | 0 (0) |
| Unreadable end | 0 (0) | 0 (0) | 0 (0) | 2 (0) | 2 (2) | 0 (0) |
| End before start | 4 (2) | 7 (7) | 0 (0) | 0 (0) | 12 (4) | 0 (0) |
| End after the download day | 9 (9) | 3 (3) | 0 (0) | 0 (0) | 42 (36) | 0 (0) |
| No end | 4,513 (4,315) | 3,402 (2,979) | 207 (190) | 39 (38) | 13,998 (13,297) | 195 (172) |
| No end, started before 2000 | 318 (318) | 46 (46) | 14 (14) | 35 (35) | 1,557 (1,557) | 2 (2) |
| Start known to the day | 2,295 (2,072) | 9,684 (8,472) | 906 (564) | 36 (24) | 14,559 (11,025) | 1,204 (729) |
| Start known to the month | 1,215 (1,137) | 903 (836) | 10 (10) | 5 (2) | 2,255 (1,804) | 11 (10) |
| Start known to the year | 3,868 (3,237) | 4,599 (3,586) | 41 (20) | 53 (14) | 18,946 (10,265) | 28 (23) |
| Start known to the decade | 9 (8) | 0 (0) | 0 (0) | 1 (0) | 287 (270) | 0 (0) |
| Start known to the century | 1 (1) | 0 (0) | 0 (0) | 0 (0) | 5 (4) | 0 (0) |
| End known to the day | 865 (755) | 7,668 (6,807) | 709 (384) | 16 (2) | 7,202 (4,183) | 1,021 (569) |
| End known to the month | 419 (373) | 807 (741) | 3 (3) | 2 (0) | 1,179 (816) | 5 (4) |
| End known to the year | 1,589 (1,011) | 3,309 (2,367) | 38 (17) | 38 (0) | 13,630 (5,054) | 22 (17) |
| End known to the decade | 2 (1) | 0 (0) | 0 (0) | 0 (0) | 38 (15) | 0 (0) |
| End known to the century | 0 (0) | 0 (0) | 0 (0) | 0 (0) | 5 (3) | 0 (0) |
| First start year | 15 (15) | 1882 (1912) | 1396 (1949) | 710 (1122) | 199 (199) | 1789 (1971) |
| Last start year | 2029 (2025) | 2027 (2025) | 2026 (2025) | 2026 (2019) | 2027 (2025) | 2026 (2025) |

- **Unknown person or place:** Wikidata's "unknown value". Somebody held the position, but not who.
- **Unreadable:** a year before year 1 or with more than four digits, such as `202022-10-22`. First and last start years leave these out.
- **End before start:** reversed whatever the missing month or day is. Comparing the stored dates directly is misleading. It would flag 19 head coach rows instead of 7 (checked once), because "2015" is stored as `2015-01-01`.
- **End after the download day:** a planned or false end. The broadcaster MBC (Q482607) has CEO rows ending in 2999.
- **No end, started before 2000:** these rows count for 2000–2025 only because their end is missing.
- **Decade and century** follow [Wikidata's date rules](https://www.wikidata.org/wiki/Help:Dates): 2010–2019 and 1801–1900.

## Histories

A history is all records of one entity for one property, after dropping exact duplicates. Entities with a row that cannot be placed in time are left out: 4 for CEO, 7 for head coach, 1 for capital and 13 for chairperson. The brackets use only records that can touch 2000–2025.

| | CEO | Head coach | Head of state | Capital | Chairperson | Head of government |
|---|---:|---:|---:|---:|---:|---:|
| Histories | 5,033 (4,747) | 3,964 (3,768) | 196 (194) | 41 (37) | 16,589 (14,316) | 185 (182) |
| One record | 3,982 (3,823) | 1,603 (1,523) | 53 (61) | 18 (35) | 12,006 (10,887) | 36 (33) |
| Several records, one value | 9 (8) | 31 (22) | 1 (0) | 0 (1) | 42 (28) | 0 (0) |
| Several values | 1,042 (916) | 2,330 (2,223) | 142 (133) | 23 (1) | 4,541 (3,401) | 149 (149) |
| Same value in more than one record | 48 (37) | 544 (460) | 30 (15) | 4 (1) | 546 (257) | 45 (31) |
| Same value, overlapping records | 1 (1) | 4 (4) | 1 (0) | 1 (0) | 14 (7) | 0 (0) |
| Certain gap | 235 (173) | 1,670 (1,556) | 53 (33) | 3 (0) | 1,504 (816) | 55 (43) |
| Order of two values unclear | 115 (101) | 238 (208) | 7 (4) | 2 (0) | 420 (266) | 2 (2) |
| Two values overlap 1–31 days | 9 (5) | 132 (109) | 2 (1) | 2 (0) | 81 (39) | 9 (6) |
| Two values overlap over 31 days | 30 (25) | 123 (109) | 12 (6) | 3 (0) | 184 (104) | 5 (4) |
| No end, then another value starts | 92 (90) | 106 (100) | 8 (6) | 2 (0) | 427 (361) | 7 (6) |
| Possible return only | 6 (6) | 11 (11) | 0 (0) | 2 (0) | 28 (18) | 0 (1) |
| Documented return | 26 (18) | 441 (384) | 24 (13) | 2 (0) | 372 (155) | 41 (27) |

Every row counts histories, out of the first row. **One record**, **several records, one value** and **several values** exclude each other and add up to all histories. The other flags can occur together.

- **Same value, overlapping records:** probably one term entered twice, such as the LinkedIn CEO Ryan Roslansky with start 2020-06-01 and start June 2020. These are not returns.
- **Certain gap:** more than a day with nobody recorded, whatever the exact dates are. Checked up to the first record without an end.
- **Order unclear:** two values whose start dates could be the same day.
- **Overlap:** days that two different values certainly share. We treat up to 31 days as a handover and more as two holders at once.
- **No end, then another value starts:** the first person may have left or may share the position.
- **Documented return:** Alice, Bob, Alice in a clear order, with an end for Bob's record, and Alice's earlier term over no later than 31 days after Bob starts. **Possible return only** has that order but fails another condition.

## Usable cases

All cutoffs and targets are on 31 December. On that day a year is enough: someone who started in 2012 has started, and someone who ended in 2013 has not left yet. We assume that an end known only as "2012" was not on 31 December itself.

### Cutoff

Entities with one certain holder at the cutoff and both outcomes known five years later:

| Cutoff | CEO | Head coach | Head of state | Capital | Chairperson | Head of government | All |
|---|---:|---:|---:|---:|---:|---:|---:|
| 2005 | 370 | 215 | 83 | 1 | 1,441 | 61 | 2,171 |
| 2008 | 398 | 251 | 81 | 1 | 1,465 | 63 | 2,259 |
| 2010 | 416 | 293 | 78 | 1 | 1,467 | 69 | 2,324 |
| **2012** | **421** | **373** | **82** | **1** | **1,390** | **74** | **2,341** |
| 2014 | 367 | 418 | 76 | 1 | 1,227 | 73 | 2,162 |
| 2016 | 307 | 503 | 66 | 1 | 915 | 74 | 1,866 |
| 2018 | 201 | 595 | 42 | 1 | 552 | 50 | 1,441 |
| 2020 | 51 | 231 | 9 | 1 | 157 | 16 | 465 |

The command prints every year. 2012 has the most cases. Later cutoffs lose cases because more people were still in office when the data was downloaded.

### Who held the position on 31 December 2012

| | CEO | Head coach | Head of state | Capital | Chairperson | Head of government |
|---|---:|---:|---:|---:|---:|---:|
| One holder | 603 | 600 | 98 | 1 | 2,012 | 84 |
| No end recorded | 986 | 204 | 25 | 35 | 3,164 | 4 |
| Several possible holders | 49 | 44 | 4 | 0 | 212 | 1 |
| Nobody recorded | 3,392 | 3,116 | 69 | 5 | 11,192 | 96 |
| Unknown person or coarse date | 3 | 0 | 0 | 0 | 9 | 0 |
| A row cannot be placed in time | 4 | 7 | 0 | 1 | 13 | 0 |

Each entity is counted once. Only **one holder** can start a case: one person whose recorded start and end cover the day, with no possible rival. A rival can be an earlier record without an end.

### Outcomes from 31 December 2012

| Property | Years | One holder | Both known | Stayed | Changed | Returned | Changed, target unknown | Endpoint only | Uncertain |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| CEO | 1 | 603 | 566 | 537 | 29 | 0 | 10 | 0 | 27 |
| CEO | 3 | 603 | 492 | 402 | 89 | 1 | 41 | 1 | 69 |
| CEO | 5 | 603 | 421 | 288 | 132 | 1 | 90 | 1 | 91 |
| Head coach | 1 | 600 | 462 | 388 | 74 | 0 | 11 | 0 | 127 |
| Head coach | 3 | 600 | 397 | 220 | 169 | 8 | 35 | 2 | 166 |
| Head coach | 5 | 600 | 373 | 133 | 234 | 6 | 84 | 2 | 141 |
| Head of state | 1 | 98 | 93 | 86 | 7 | 0 | 5 | 0 | 0 |
| Head of state | 3 | 98 | 89 | 61 | 28 | 0 | 9 | 0 | 0 |
| Head of state | 5 | 98 | 82 | 38 | 44 | 0 | 16 | 0 | 0 |
| Chairperson | 1 | 2,012 | 1,867 | 1,651 | 216 | 0 | 38 | 2 | 105 |
| Chairperson | 3 | 2,012 | 1,639 | 1,119 | 519 | 1 | 182 | 4 | 187 |
| Chairperson | 5 | 2,012 | 1,390 | 733 | 652 | 5 | 370 | 3 | 249 |
| Head of government | 1 | 84 | 79 | 62 | 17 | 0 | 2 | 0 | 3 |
| Head of government | 3 | 84 | 79 | 38 | 41 | 0 | 5 | 0 | 0 |
| Head of government | 5 | 84 | 74 | 26 | 48 | 0 | 10 | 0 | 0 |

Capital has one case, which stayed. Take Alice as the holder at the cutoff:

| Column | Persistence | Validity | Meaning |
|---|---:|---:|---|
| Stayed | 1 | 1 | Her records cover the whole period without a break, and nobody else starts |
| Changed | 0 | 0 | Another known person is the one holder at the target |
| Returned | 0 | 1 | Another known person held the position, and Alice is back at the target |
| Changed, target unknown | 0 | Unknown | Another known person took over, but the holder at the target is not certain |
| Endpoint only | Unknown | 1 | Alice at both ends, unclear in between |
| Uncertain | Unknown | Unknown | Mostly: Alice's end is recorded and nobody is recorded at the target |

**Both known** adds stayed, changed and returned.

The 31-day handover limit does not affect these cases: limits of 0, 1, 31 and 92 days gave the same "both known" counts (checked once). A separate recount using only years agreed on the holder in 2012 and validity in 2017 for all 25,674 entities it covered (checked once).

### Training years

One-year intervals that ended in 2000–2012, for estimating how often each property changes. The last two columns hide every date after the cutoff, as the plan asks.

| Property | No change | Change | Not known | No change, later dates hidden | Change, later dates hidden |
|---|---:|---:|---:|---:|---:|
| CEO | 5,252 | 339 | 202 | 2,033 | 337 |
| Head coach | 2,883 | 547 | 492 | 1,346 | 546 |
| Head of state | 1,024 | 107 | 10 | 447 | 107 |
| Capital | 18 | 1 | 0 | 5 | 1 |
| Chairperson | 18,984 | 2,515 | 859 | 9,969 | 2,515 |
| Head of government | 692 | 151 | 2 | 391 | 151 |

Hiding later dates turns everyone in office at the cutoff into a record without an end. Their earlier years in office then become unknown. Leaving capital aside, this removes 43% to 61% of the years without a change and almost no changes, so the estimated chance of change would come out far too high. See the first question below.

## Real histories

Dates are as stored, with their precision in brackets.

A return. In 2015 a three-month CEO sits between two terms of Ivo Lukačovič:

```
Seznam.cz (Q3490485), CEO
  Ivo Lukačovič (Q6099130): 2000-01-01 (year) to 2015-03-01 (month)
  Pavel Zima (Q37800486): 2015-03-01 (month) to 2015-06-01 (month)
  Ivo Lukačovič (Q6099130): 2015-06-01 (month) to 2019-02-01 (month)
  Pavel Zima (Q37800486): 2019-02-01 (month) to 2019-06-01 (month)
  Pavel Zima (Q37800486): 2023-07-08 (day) to no end
```

A return known only by years. After five years Charles Peytavie is back, so validity is 1 and persistence is 0:

```
Société d'études scientifiques de l'Aude (Q3487872), chairperson
  no label (Q138335807): 2002-01-01 (year) to 2004-01-01 (year)
  no label (Q138333351): 2005-01-01 (year) to 2008-01-01 (year)
  Charles Peytavie (Q96145305): 2009-01-01 (year) to 2013-01-01 (year)
  no label (Q33178897): 2013-01-01 (year) to 2016-01-01 (year)
  Charles Peytavie (Q96145305): 2017-01-01 (year) to 2023-01-01 (year)
  Françoise Viala (Q118132088): 2023-01-01 (year) to no end
```

A gap. Nobody is recorded from September 2022 to January 2025:

```
Hatayspor (Q1110567), head coach
  Ömer Erdoğan (Q297471): 2020-08-11 (day) to 2022-05-23 (day)
  Serkan Özbalta (Q110713858): 2022-07-01 (day) to 2022-09-17 (day)
  Murat Şahin (Q646042): 2025-01-14 (day) to 2025-08-18 (day)
  Bekir İrtegün (Q815037): 2026-01-09 (day) to no end
```

Two possible holders, both without an end:

```
The Left in the European Parliament - GUE/NGL (Q753711), chairperson
  Alonso José Puerta (Q2839273): 1995-01-06 (day) to 1999-07-19 (day)
  Francis Wurtz (Q568949): 1999-10-13 (day) to 2009-07-13 (day)
  Lothar Bisky (Q71018): 2009-07-14 (day) to 2012-03-14 (day)
  Gabriele Zimmer (Q77771): 2012-03-15 (day) to 2019-07-01 (day)
  Martin Schirdewan (Q17124693): 2019-07-02 (day) to no end
  Manon Aubry (Q59601214): 2019-07-18 (day) to no end
```

Why capital is unusable. The current capital has no end, so it never counts as certain:

```
United States (Q30), capital
  New York City (Q60): 1785-01-11 (day) to 1790-12-05 (day)
  Philadelphia (Q1345): 1790-12-06 (day) to 1800-05-14 (day)
  Washington, D.C. (Q61): 1800-11-17 (day) to no end
```

## Bias

- **People still in office are left out.** At the cutoff, a holder without an end is not certain. That excludes 986 of 1,589 CEOs with a single possible holder, and 3,164 of 5,176 chairpersons, 204 of 804 head coaches, 25 of 123 heads of state and 4 of 88 heads of government. Long terms are missed most, so stability is understated.
- **Known changes are left out.** At five years, 90 of 223 known CEO changes and 370 of 1,027 chairperson changes have no certain holder at the target. In 80 and 301 of these, the later holder has no end. No case that stayed is lost this way, so stability is overstated.
- **Departures without a recorded successor are left out.** This is nearly all of "uncertain": 88 of 91 for CEO, 135 of 141 for head coach and 241 of 249 for chairperson at five years.
- **Short interim terms may be missing.** A missing interim looks like an uninterrupted term.
- **Coverage depends on who edits Wikidata.** Most CEO, head coach and chairperson entities have nobody recorded in 2012, and heads of state and government have much better dates than CEOs and chairpersons.

The first loss hides stability and the next two hide change. The files cannot show which is larger, so results will describe well-documented positions, not all positions.

</details>
