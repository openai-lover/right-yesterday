# Two minutes with order 09

Open [read.html](read.html) before the film or the explanation. Choose one file. If assigned a letter, use the highlighted button on [A](read.html#A), [B](read.html#B) or [C](read.html#C). This is local work. Please leave names, account details and real orders out of the note.

## What to do

The clock starts when you open the file. Read the Day 4 decision, the purchase order and drawing R2. The review date can change. The purchase stays on Day 2. Select any date to see the reason and the alternative the reviewer rejected.

Every inbox includes two approvals from other orders. Read the order number before assigning a role. Click a role button inside a document to assign it. Click the same button to release it, or assign the role to another page. Two roles cannot use the same page. They ask about different kinds of evidence. A page can help explain why something was excluded even if that page did not determine the result.

Write the reason in your own words. Which dates mattered? What alternative did the reviewer rule out? Select **Finish and check** before 120 seconds. The note and its evidence lock together. After the deadline the tool keeps the unfinished note and marks it expired. It never assigns a human comprehension score.

## Separate exercise after the lock

The optional replay is untimed. Consider one page at a time. Start again from the original file for every question and imagine just that page was missing. Set a decision on each card, then compare it with a local recalculation. Your first note remains unchanged. Your practice choices never go into its report.

The replay keeps the drawing, order and purchase date fixed. It looks at the latest applicable approvals available by the end of Day 4. A contradiction, an incomplete approval or the absence of any applicable approval requires verification. An attached copy can resolve a missing page of the same document with the same purpose. A display sample is exempt. Installation requires bronze.

The program computes the alternatives from the preserved input. It compares each resulting input with the saved order list, drawing and approvals from all nine earlier service runs. It ignores the case title alone. When there is an exact counterpart, the card shows its real Meko message and separate PostgreSQL row. Other cards explicitly identify the result as a local calculation. The replay does not start a service or send a message.

## What the record can show

- First exposure is a voluntary claim. An unchecked box, a second opening in the same tab or missing session storage marks practice. New tabs, cleared history and previous reading elsewhere can defeat the marker. Exclude anyone who already saw the film or answers from a first-reading comparison.
- The initial purchase and drawing panels are expanded at elapsed time zero. Opening timestamps only record a display event. The tab clock uses the larger of wall time and a monotonic clock and never decreases. A hidden tab still consumes time. At 120000 ms the record expires. A delayed wakeup can exceed 120 seconds, while the displayed total is capped at 120.000. Reloading discards the note.
- The person may save an optional local version 2 JSON report. It contains the note, opened sources and dates, two role selections in prompt order, background transitions, elapsed time, case and source references. Text is limited to 520 UTF-16 units. The page has no upload or dispatch action. No reports were collected for the software tests.
- After the lock the page loads a local answer file. The first reading bundle contains the actual decisions and their reasons, as required to explain a trace. A reader with access to the folder can inspect the answer source. It is an explanatory tool, with no claim of examination security.
- A file letter, input digest, checkpoint and actual message ID identify the history. A document ID or short decision label alone can have different meanings in different runs. Only the last decision for the requested order in the matching file is in scope.
- The purchase is synthetic. The attachment flag represents a signed copy in the exercise. The program does not authenticate real signatures. A date cutoff is a filter over a stored history, with no claim of access isolation between days.

## Recheck locally

Use Python 3.12 with assertions enabled. These commands read the stored evidence only. The Node command is optional and uses Node 22 or newer.

~~~sh
python -B reader-ledger.py
python -B reader-validation.py
node reader-tests.js
~~~

The optional command below checks a voluntarily saved report from this revision in its original folder. It rejects older report formats, so keep older files with their original verifier.

~~~sh
python -B reader-ledger.py --check my-local-report.json
~~~

It checks file identity, source and checkpoint, verdict, elapsed time, display fields and the two selected roles. It does not authenticate the reader or the elapsed time and cannot judge an explanation. A participant can alter local data.

## How to review a note

Assess the note before looking at the guide. Keep three observations separate.

1. Does the note connect the order and drawing to the purpose of the handles?
2. Does it distinguish what the buyer knew from what was effective on the purchase date?
3. Does it justify the current action and rule out a plausible alternative?

Use supported, missing or unclear for each observation. A clear paraphrase is enough. Record the two document roles, the time, expired attempts and practice separately. Keep independent reviewers’ judgments if they disagree. The app has no participant results and provides no comparison of human speed across layouts.

