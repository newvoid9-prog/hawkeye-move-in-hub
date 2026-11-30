# A/B test plan: Hawkeye Move-In Hub

Written and committed **November 30, 2026, before any data was collected.** This is later than the November 9 plan deadline in the Deliverable 3 handout. I am not backdating anything: the commit timestamp is the honest record, and the lateness is reported in the final report's problem log.

## Page and the one element being changed

- **Page:** the roommate finder guide, which targets my main query, `university of iowa roommate finder`.
  - Version A (current): https://newvoid9-prog.github.io/hawkeye-move-in-hub/roommate-finder.html
  - Version B (variant): https://newvoid9-prog.github.io/hawkeye-move-in-hub/roommate-finder-b.html
- **Element:** the opening paragraph under the headline (the lede). Everything else on the page is identical: headline, sections, table, FAQ, links.
  - **A, problem-first:** "Most admitted Hawkeyes have to name a roommate before they have met anyone in their class. Here is where to look, how to vet a match, and how to decide if random is the better bet."
  - **B, answer-first:** "The short answer: find people on your class Instagram pages, vet them with the 12 questions below and one video call, then make it official with a mutual request in the University Housing roommate search. If no one clicks, going random is a safe choice."
- **Protecting rankings:** version B has `<meta name="robots" content="noindex, follow">` and a canonical tag pointing to version A. It is not in the navigation or `sitemap.xml`.

## Hypothesis

Visitors shown version B will rate themselves **more likely to use the page's advice** than visitors shown version A.

**Why:** someone who searches "roommate finder" wants a way to find a roommate, not a description of the problem they already have. Version A spends its first sentence restating the problem and only promises answers. Version B gives the actual path in the first two sentences, which matches the "answer the real question first" principle from the GEO session and how people skim search results. This could turn out wrong: the rest of the page is identical and long, so a visitor that reads the whole page may rate both versions the same, or may find B's compressed summary less trustworthy than A's framing.

## Model, persona, prompt and assignment

- **Model:** Claude Haiku 5.5 (`claude-haiku-5-5`), called through the Claude Code command-line tool (version 2.1.183) in print mode. The same model and settings are used for every trial. Tools are turned off, no user or project settings are loaded, the system prompt is fixed ("You are a helpful assistant."), and no session is saved, so **every trial is a fresh conversation with no memory of earlier trials.** The tool still adds the account email and today's date as background context; this is identical in every trial.
- **Persona and task:** the exact prompt is in `ab-test/prompt.txt`. The visitor is an admitted fall-2027 Iowa student who needs a roommate and arrived from a Google search for "university of iowa roommate finder."
- **Page shown:** the full visible text of the page (`ab-test/page_A.txt` or `ab-test/page_B.txt`), extracted the same way for both versions and pasted into the prompt where `{PAGE}` appears. The two files differ in exactly one line, the lede.
- **Assignment:** decided **before** running anything. `ab-test/assignments.csv` lists trials 1 to 100. Exactly 50 are A and 50 are B, shuffled by Python's random number generator with seed 20261130. It is committed with this plan.
- **Runner:** `ab-test/run_trials.py` runs the trials in that order and appends every raw output to `ab-test/results.jsonl` before anything is parsed.

## Primary outcome

The visitor's answer to one fixed question: "on a scale from 1 (definitely not) to 7 (definitely yes), how likely are you to use this page's advice to find your roommate?" It is read from the `Rating:` line. A reply with no valid rating is kept in the raw data, counted and reported. It is never re-run or replaced.

## Sample size and timing

**100 trials (50 per version).** All 100 will be collected before anything is compared. I will not stop early or add trials. Expected completion: November 30 to December 1, 2026.

## Comparison and what counts as support

- I will compare the **mean rating of B against A** with a two-sided Welch's t-test at α = 0.05. A Mann-Whitney U test is reported as a check, since ratings are on a 1-to-7 scale.
- I will also report the share of each version rating 6 or 7 as a description, not a second test.
- **Support for the hypothesis:** B's mean is higher than A's and p < 0.05.
- If p ≥ 0.05, the result is reported as no detectable difference, whichever way the means point.
