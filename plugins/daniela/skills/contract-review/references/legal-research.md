# Legal research

The aim is a small number of verified points, with honest gaps. A false or irrelevant citation is worse than none.

In the commands below, `$S` is `<skill dir>/scripts/a2aj.py`, where `<skill dir>` is the folder that holds this skill's `SKILL.md`. Use its full path.

## Order of work

1. **Which law applies?** Look at where the user lives, where the work or property is, and the governing-law clause. A contract that names another province or country does not necessarily remove local consumer, employment or tenancy protections. Say when this is uncertain.
2. **Does the Act cover this contract?** Check scope before using a right. Ontario's *Consumer Protection Act, 2002*, s. 2, excludes most insurance, investment, real estate and residential tenancy matters. Some employers (banks, airlines, telecoms) are federally regulated, so Ontario employment law does not apply to them.
3. **Statute first.** Start from the "Law to look up" table in the contract type's checklist. Those rows are pointers, not verified law. Retrieve every section you use: `python3 $S law "SO 2002, c 30, Sched A" 7 8`
4. **Then cases**, for serious clauses where a decision would help: `python3 $S search '"termination clause" unenforceable' --courts SCC,ONCA`
5. **Then the web**, for regulator guidance and recent changes. Use it to find leads, then confirm them in the statute or decision itself.

Run independent lookups in parallel. Three or four searches per serious issue is enough. After that, record the gap.

## Before citing a statute

- Read the whole section, including exceptions and thresholds, and any regulation it refers to.
- Confirm it is in force. For any consumer contract, run `python3 $S status 02c30`. If it says the *Consumer Protection Act, 2002* "is repealed on a day to be named", the 2002 Act still applies. If it says the Act was repealed, the checklist rows are out of date: use the *Consumer Protection Act, 2023* (SO 2023, c 23, Sched 1) and say so in the report. The code for another Ontario Act is at the end of its ontario.ca link.
- Check the version date the script prints. Search the web for amendments if the point is important.

## Before citing a case

1. **Read it.** Search snippets are not enough: they may be a losing argument or a quote from another case. Use `case "CITATION" --find REGEX`, then read around the passage and the outcome.
2. **Confirm that the court itself said it**, and that it supports this exact point.
3. **Compare the facts.** Note differences that matter, such as a business tenant rather than a home tenant.
4. **Check its weight.** The Supreme Court of Canada and the Ontario Court of Appeal bind Ontario courts. Other provinces' decisions are persuasive only. Tribunal and small claims decisions do not bind.
5. **Check later treatment.** Run `cites "CITATION"`, read the most recent appeal decisions on the same point, and do one web search for the case name with the current year. Example: after *Waksdale* (2020 ONCA 391), the Court of Appeal ruled on related termination wording in *Baker* (2026 ONCA 568).
6. **Quote briefly, link it**, and explain it in one plain sentence.

`UNVERIFIED` from the script means "could not confirm", not "does not exist". Leave the citation out, or name it only in the gaps section as something to check. `LOOKUP FAILED` means the service was unavailable. Report that as a gap too. If it says 429, the hourly limit was reached: stop using the script, and read statutes on the official sites instead (ontario.ca/laws, laws-lois.justice.gc.ca). If those refuse automated access, record the gap.

## Known gaps: tell the user

A2AJ is free and useful, but incomplete. For Ontario:

- **No Superior Court and no Small Claims Court decisions.** Many contract disputes are decided there.
- **Landlord and Tenant Board decisions start in 2025.**
- **Court of Appeal decisions start in 1998.**
- **Consumer disputes are thin.** Early tests found little on gyms and renovations.
- **No reliable signal that a decision was overturned.** The list of citing cases has the same gaps as above.

Coverage changes. Run `python3 $S coverage` if a gap affects the answer.

Every report must have a "What I could not check" section that states:

- which courts or sources were not searched
- which serious clauses have no verified legal support
- whether later treatment was checked for each case
- anything uncertain about which law applies

Tell the user they can search [CanLII](https://www.canlii.org/) for free, and give them two or three search phrases to paste. Do not scrape CanLII or fetch its pages automatically.

## Wording

- "This term appears to be void under section X", not "this is illegal".
- "The court refused to enforce similar wording in...", not "you would win".
- "I found no decision on this in the sources I could search", not "there is no case law".

## Outside Ontario

- **Rest of Canada:** the script finds statutes from most provinces and territories (`law` works with their citations). It has court decisions from BC and Nova Scotia, and appeal decisions from Newfoundland and Labrador and Yukon. It has no court decisions from Alberta, Saskatchewan, Manitoba, Quebec, New Brunswick or PEI. The script's "binding" labels and its law search are set up for Ontario; use the web to find statute citations. Quebec contract law is based on its Civil Code, so be especially careful there.
- **United States and elsewhere:** this skill has no case database set up. Use official statute and regulator websites, cite only what you have opened, and say that case law was not searched.
