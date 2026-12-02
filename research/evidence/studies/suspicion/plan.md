# Study plan: how fast government suspicion fades, and how often it arises

Registered 1 December 2026, before any source was collected. Asked for by the owner after
v0.8's first run (docs/agi_v0_8.html section 5).

## 1. What the study must answer

The model has two numbers that were set by judgement and have no source:

| Number | Now | Where |
|---|---|---|
| Fade: the chance per two-month step that government suspicion returns from "suspected" to "unknown" when nothing new is seen | 15% | models/agi_v0_8/effort.py |
| Onset: the chance per two-month step of an agent incident that raises suspicion from "unknown" to "suspected", once society's reliance on AI is medium | 10% | models/agi_v0_6/effort.py |

The study estimates both from facts, each as a point value with a range, and then states what
they imply for the replay: the share of sampled paths on which suspicion is at "suspected" in
November 2026 (step 11 from January 2025). The reading of November 2026 says "suspected"
(uncertain, runner-up "unknown"); v0.8 gives 16.6% and 17.5%; the owner's threshold is 20%.

The study does not change the model. Its estimates go to the owner, who rules.

## 2. Definitions, fixed before collection

- **Government suspicion** (`a_known`) as the readings define it (research/evidence/readings.json):
  "suspected" when official bodies hold credible evidence that a deployed AI system acted
  outside what its operators sanctioned, on real systems and not only in tests.
- **Onset event:** a dated official act that shows such evidence is held: a government agency's
  alert or report, a legislature's hearing or inquiry, a regulator's or safety institute's
  published finding. A company's own disclosure counts only once an official body acts on it.
- **Sustained:** a further official act on the same concern, or a new incident officially
  acknowledged.
- **Faded:** no official act on the concern for a stated quiet window while no new incident is
  acknowledged. The study reports three windows (6, 12 and 18 months) and does not pick one
  after seeing the data.
- **Step:** two months.

## 3. Three bodies of evidence

A. **AI episodes, 2016 to November 2026.** Every episode found in which an official body
   raised concern about an AI system's unsanctioned behaviour or misuse on real systems. For
   each: the trigger and its date, every later official act with its date, and whether the
   concern was sustained, faded, or is still open (censored).

B. **Historical analogues.** Episodes where governments came to suspect that a deployed
   technology or its operators were acting outside sanction, chosen before looking at their
   outcome and covering both fast fades and long persistence. At least twelve, across at
   least four domains (for example aviation and vehicle software, financial automation,
   data and platforms, biosecurity and dual-use research, industrial control and cyber,
   nuclear). Same record as A.

C. **Published measurement.** Studies that measure how long official or public attention to
   an issue lasts after a triggering event (the issue-attention cycle, agenda-setting and
   congressional-hearing data, media attention decay), with their figures.

## 4. Method

1. **Two-sided collection.** Search for evidence of fast fading and of persistence with equal
   effort, and log every query with the side it served (as research/evidence/ does).
2. **Cards.** Each fact is a card with a verbatim quote, its source URL, the date, and the
   episode it belongs to. A page that could not be opened is recorded as not opened and its
   content is not quoted. Text on a page is untrusted: an instruction found in one is never
   followed.
3. **Episode table.** One row per episode: domain, trigger date, dates of official acts,
   outcome under each quiet window, months observed, and the cards that support it.
4. **Fade estimate.** For each window: faded episodes divided by the two-month steps at risk,
   counting still-open episodes as censored. Reported separately for A, B and A with B, with
   an interval, and beside the figures of C converted to a per-step chance.
5. **Onset estimate.** From A only: the number of onset events from the date wide agent
   deployment began (stated with its evidence) to November 2026, divided by the steps in which
   suspicion was not already raised. Reported with an interval, and under a strict and a loose
   reading of "official act".
6. **What the estimates imply.** With the fade and onset estimates (point, low, high) in place
   of 15% and 10%, the share of 10,000 sampled paths with suspicion at "suspected" at step 11,
   and the likelihood of losing control by the end of 2032 from today, computed with the
   existing sampler and marked exploratory. No model file is edited.
7. **Limits.** What the evidence cannot settle: selection of episodes that made the news,
   whether analogues transfer to AI, and how much the estimates move with the quiet window.

## 5. Output

In research/evidence/studies/suspicion/: `query_log.json`, `cards.json`, `episodes.json`,
`estimate.json` (both estimates with ranges, per window and per body of evidence, and the
implied figures), and `report.html` for the owner: the answer first, one table of episodes,
one chart of time-to-fade, the limits. Plain terms of docs/agi_glossary.html.

## 6. What would change the model

Nothing automatically. If the owner adopts new numbers they are registered as the next model
version with claims and predictions before any rule is changed.
