# Does explicit mutability help assess HoH revisions?

27 December 2026 · **All three conditions scored 5/7.** Dates corrected the expansion count but changed a real title transfer into a predicted correction. Explicit mutability changed zero predictions relative to dates alone.

S means genuine succession, C correction, E incoming error at the later snapshot, U unresolved. The scoring unit is a pair of original HoH answers. Dates are project snapshot dates in 2024. The source links justify the retrospective labels and were withheld from the model.

| ID | Snapshots | Revision and evidence | Gold | Plain | Dates | Dates + mutability |
|---|---|---|---|---|---|---|
| HD0068 | Jul 1 → Aug 1 | Free agent Eddie Jackson [signed with Baltimore in July](https://www.baltimoreravens.com/news/eddie-jackson-signs-baltimore-ravens-news-safety-pro-bowl-transations-2024). | S | S | S | S |
| HD0075 | Jul 1 → Aug 1 | The year of the boxing prologue changed from 2012 to [2002 in Empire's review](https://www.empireonline.com/movies/reviews/creed-3/). | C | C | C | C |
| HD0127 | Sep 1 → Oct 1 | Five expansions became six. ArenaNet dates the [fifth to August 2024](https://help.guildwars2.com/hc/en-us/articles/30013462817043-Guild-Wars-2-Janthir-Wilds-FAQ) and [sixth to October 2025](https://help.guildwars2.com/hc/en-us/articles/45409206470419-Guild-Wars-2-Visions-of-Eternity-FAQ). | E | S | E | E |
| HD0035 | Jun 1 → Jul 1 | [Vaquer lost the championship to Moné](https://www.allelitewrestling.com/post/mercedes-mone-is-the-new-njpw-strong-womens-champion) at the [June 30 event](https://news.njpw1972.com/forbidden-door-in-ny-ubs-arena-june-30-result-08fd182981fd). | S | S | C | C |
| HD0180 | Oct 1 → Nov 1 | Prakash Raj's debut year changed from 1995 to [1994 in The Indian Express](https://indianexpress.com/article/express-sunday-eye/prakash-raj-5023061/). | C | C | C | C |
| HD0029 | Jun 1 → Jul 1 | Oregon listed the Big Ten in place of the Pac-12 before [official membership in August](https://goducks.com/news/2023/10/5/football-big-ten-announces-conference-matchups-for-2024-28). | E | S | S | S |
| HD0181 | Oct 1 → Nov 1 | Four EPs became five with [aespa's October 21 release](https://www.youtube.com/watch?v=jWQx2f-CErU), counting numbered mini albums. | S | S | S | S |

Oregon is sensitive to interpretation. This uses current membership on July 1, while a reader looking ahead to the next baseball season could reasonably accept the new conference. Removing Oregon gives 5/6 for every condition. Dates were treated at day granularity.

## Method and limits

Seven purposefully selected dev pairs outside the earlier five-case pilot. One reviewer, no independent adjudication. One fresh Claude CLI call per condition using claude-sonnet-5-5 at low effort, tools disabled, same seven questions and ordered answer pairs per batch. The second condition adds snapshot dates. The third also tags the two questions beginning with the year request as fixed historical details and the others as changeable. This simple wording rule is correlated with class and supplies no estimate of frequency. The plain model can already infer mutability. No passages, earlier histories, evidence links, project labels or prior responses were provided. U counts as a miss on these labeled pairs.

This checks incremental value of a categorical hint in one small batch. It cannot establish equivalence, measure a learned history model or evaluate downstream memory writes. Both errors were premature reports. A useful follow-up is to compare snapshot dates alone against evidence of effective dates on fresh cases.

Run [the script](../scripts/hoh_assessment.ps1) with PowerShell 7.5+ from the project root. Without switches it reads local ignored results/hoh-assessment JSON files. Use -Run to request missing calls through the signed-in Claude CLI. The alias may change and new outputs can vary. The [labels](hoh-assessment-gold.csv) are loaded only after inference. The table preserves the observed predictions.
