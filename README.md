# Right Yesterday

[Try the two-minute case](https://openai-lover.github.io/right-yesterday/read.html) · [Explore the evidence](https://openai-lover.github.io/right-yesterday/room.html) · [Watch the 2:13 walkthrough](https://openai-lover.github.io/right-yesterday/watch.html)

A buyer keeps an order for 28 silver handles. A later reviewer blocks it. Reconstruct what each person could know without overwriting the first decision.

**First visit:** try the case before watching the film. To skip the timer, open the evidence room. Select an approval history, finish set, order and review date. Follow the recorded message to its source, then export an audit of that decision.

**Offline:** extract the full ZIP. Open `read.html`, `room.html` or `watch.html` directly. The player includes English captions, six chapter links and a searchable transcript. No sign-in or database is required to inspect recorded results. Running the original experiment requires the separate setup below.

## Start with a single decision

Open [read.html](read.html) in a browser. Choose a file and explain the buyer’s decision to the next reviewer. You have two minutes to pair documents with their specific roles and write a note. The displayed decision and the reasons in the record are part of the task.

The note locks before you can compare your reasoning and try the optional untimed exercise. The tool checks two document roles. A human reader must assess your explanation. We have no participant results. Please leave names and real order information out of the local file.

[Reading protocol](reader-method.md) · [Original message references](reader-origins.txt) · [Role and timing checks](reader-controls.txt) · [Browser checks](reader-browser.txt) · [Input and date checks](reader-negative.txt)

### Explore without a timer

After extracting the folder, open [the review desk](room.html) locally. Try order 09. Compare days 2 and 4 without changing the purchase date. Toggle the finish set, choose a different approval history, then expand the call sequence. The eight steps trace one decision within a longer recorded run. Timestamps and identifiers come from the archived clients. Stage names are reconstructed from their call order. The separate restart trial appears only where the inputs match. Exploring before the timed exercise counts as practice in the same browser tab when session storage is available.

The desk indexes 918 dated positions across 18 controlled histories and 17 orders. There are 322 decision messages. Many positions reuse a decision. These are repeated synthetic scenarios. The exercise's two-minute limit is a design target with no measured human completion rate.

### Check the evidence offline

Keep the folder intact. From that folder, use Python 3.12 with assertions enabled and Node 22 or newer. No package installation or database connection is needed. The first command runs eight checks covering the exercise, the two-panel experiment, the new decision index and sample exports. For the second command, substitute the path of a JSON file saved with the review desk.

~~~sh
python -B verify-release.py
node audit-file.js "my-review.json"
~~~

The comparison checks the parsed fields against this revision and the byte digests of four source files. It cannot authenticate the author, the time of a review or the archive itself. Keep the original line endings. Earlier browser reports in this folder describe the versions used in those experiments.

If you prefer a local web server, run **python -B serve.py --open**. The root opens the reading exercise. Use **/room.html** for untimed review or **/index.html** for the original worksheet at the same address. Stop the server with Ctrl+C. Static copies support reading and exports. The worksheet’s optional simulation requires the loopback server.

To check just the original reading data, run the following subset.

~~~sh
python -B reader-ledger.py
python -B reader-validation.py
node reader-tests.js
~~~

<details>
<summary>After your reading, open the walkthrough, evidence and reproduction instructions</summary>

## Reading the results

The three cases use different approval histories for the same purchase. The exercise removes one record at a time, holding the other records, purchase date and drawing constant. For two of eight calculations, the retained inputs match an earlier trial exactly apart from the case title. Those two cards show the actual stored Meko message and the separate PostgreSQL row. The other six cards show only a local calculation. All eight use the saved data without connecting to a running service.

The review date filters a complete stored history. The date check compares each full decision with results from inputs restricted to records received by then and in force on the purchase date. An injected approval received tomorrow leaves all 54 current review dates unchanged. Comparing the next day with and without that approval changes order 09 in 26 date groups. These are offline Python checks, including a fifth day. They do not show that future documents were physically inaccessible.

The original 161 distinct decision messages contained 23 different value objects. The later 322 had 28. A message count includes reused decisions across fixed synthetic histories. The checker binds a file to its source and its recorded decision. The policy function expects the supplied schema and does not support arbitrary external orders or signature authentication.

## Where context changed the result

Open [the finish test](policy-review.html) after the first reading. One gold order changes from Keep to Verify to Hold. Each card gives the reason and next action first. Expand it for the source text, the rejected alternative, the captured message ID and the PostgreSQL result. The histories table links to the actual records. Each record shows which purchase day the reviewer assessed and which evidence date the reviewer used.

The earlier restart experiment covers 459 dated positions. These come from one list of 17 purchases replayed under nine approval histories on three dates. The 153 initial decisions needed eight revisions. Copying the initial state on every date would agree 445 times, but would miss 14 later blocks across seven histories of the same order. This measures response to evidence changes within this case. It cannot estimate a buyer’s error rate.

### What we fixed

The original implementation treated Silver as the only finish in scope. It let Gold and Black pass even on installed B East handles, and the reason shown for Bronze wrongly suggested that R2 targeted Silver. We kept the old code and evidence intact. The revised rule applies the drawing to the recorded non-bronze finishes. A missing or unlisted finish triggers a request for specification. This last precaution is our own policy. A missing field in the data structure is outside the schema. An absent finish is encoded as an empty string. A document marked as attached is synthetic evidence, without signature authentication.

For the contrast panel, we replaced the finish on order 07 with Black, on 09 with Gold and on 12 with a blank. The calendar, quantity, rule and approvals are identical within each pair. The panel is a regression test written after discovering the defect. It is not a held-out benchmark or a second industry.

- Both panels ran again in one private session with three Meko clients per history and a separate PostgreSQL server. All 918 comparisons agreed across 322 decision versions, with 18 acknowledgments. This session creates zero mock notices. Earlier restart tests are separate.
- On the 81 edited positions, the old code applied offline to the same contrast inputs differs from the revised result 68 times. These are 27 holds on 07, seven holds and seven verification requests on 09, and 27 requests on 12. The other 13 positions retain the display clearance. Under the revised rule, only 12 changes status between the two panels. The other 378 positions in each panel retain their original status.
- The [grid](policy-grid.csv) separates the original measured status, a day-2 baseline for those original inputs, the previous implementation on each row’s inputs, an independent policy reading, the current PostgreSQL status and the current Meko message. Open the [captured runs](policy-runs.ndjson) at the specified line. For the gold recovery case use line 18. Messages, comparison rows, source digest and acknowledgment are linked inside each run.
- The [sequence](policy-sequence.csv) contains 592 measured application calls. The role, tool and elapsed microseconds were logged by the client. The stage and message associations follow the program order in each run. This is an application trace. It omits setup, protocol handshakes and SQL time. No hosted Portal capture or model-token measurement was collected.
- [Independent checks](policy-checks.txt) cover both archives, the day-2 baseline, a fixed outcome matrix for order 09, date-specific source selection, prior links, digest consistency, read-back receipts, replay of both versions and 20 altered copies. These checks test internal consistency, without proving authorship or real-user utility.

### Offline verification

Keep the original bundle unchanged. In a fresh copy with Python 3.12 and assertions enabled, run these two commands. They require only the standard library. They check all rows and rebuild the English page and the two CSV files in memory before comparing bytes.

~~~sh
python -B policy-audit.py
python -B policy-page.py
~~~

### Capture the current version in a separate lab

Use the disposable Linux environment, verified Meko binaries and local PostgreSQL 16 described below. Use a fresh copy with the current pipeline.py, audit_pg.sql and the included old postgres.ndjson, which serves as the fixed historical input. Run this block only with a new, isolated, unprivileged test home and loopback as the sole interface. It replaces derived files in that working copy. A new run changes service timestamps and message IDs.

~~~sh
set -eu
umask 077
export MEKO_CALL_HOME=false YB_DISABLE_CALLHOME=1 MEKO_UPDATE_CHANNEL=off
export OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 GOMAXPROCS=1 GOMEMLIMIT=128MiB
export MEKO_HOME="$(mktemp -d)"
python3 -B policy-session.py > policy-runs.ndjson
python3 -B policy-audit.py --build > policy-checks.txt
python3 -B policy-page.py --build
python3 -B policy-audit.py
python3 -B policy-page.py
~~~

### Version boundary for the older experiments below

For reading the saved evidence, the five historical verifiers import policy_original.py. For rerunning any **earlier service or simulation commands below**, first use another disposable copy and restore the old program and SQL in that copy only. The older rationale text and restart experiments belong to that version. Do not combine their regenerated files with the current experiment.

~~~sh
cp policy_original.py pipeline.py
cp policy-original.sql audit_pg.sql
~~~

## Start with order 09

Open [walk.html](walk.html) as a local file in the unpacked folder. It accompanies the [133-second demonstration](demo.mp4) with [English captions](demo.vtt). The browser reads earlier Meko Local and PostgreSQL evidence. It does not restart the services. Use the expandable source panel under each step to inspect the archived messages and tool responses.

- The display exception for order 09 was stored in memory. Calls 8 and 9 find it and retrieve the evidence bundle. Purchase day and drawing stay fixed.
- At 32 seconds the standard case includes a signed installation approval on Day 3. At 39 seconds the alternate case has only a cover sheet. The alternate review changes to Hold when the attachment is recovered on Day 4.
- At 66 seconds the buyer updates the same memory after a SQL comparison. After restart the next client finds zero active memory hits, one shared lesson and the same original source artifact.
- At 93 seconds make a judgment on the actual synthetic source documents. Keep and Verify show different reasons to reconsider. Hold matches the saved decision. No answer is sent or retained. The recorded selection is automated.
- At 108 seconds inspect the checkpoint. A separate queue audit at 115 seconds concerns 17 orders. The final screen returns to the signed source for order 09 at 127 seconds.

The review uses synthetic documents. The decision rule is deterministic and both memory texts are authored. These interactions measure no human performance. The independent two-minute reader exercise remains available separately. Run **python -B walk_check.py** to verify the evidence snapshot, action timeline and video metadata.

## First look

Open [field.html](field.html). The display sample on day 2, the installation instruction received on day 3 and the original purchase refer to the same handles. Click **Missing attachment** and **Recover signed copy**. Move back one day to check that the earlier record did not change. Pick any order to open its sources. Every displayed result links the current Meko decision to an independent SQL comparison. **Restart test** opens a capture from two real local services. The web viewer never initiates a dispatch.

The [133-second walkthrough](demo.mp4) covers the correction, restart and a new decision on order 09. [Captions](demo.vtt) are included. All data is synthetic. This project includes an illustrated comparison, a local evidence browser and Python experiments developed with Codex assistance.

## Read the new checks without a server

Use Python 3.12 with assertions enabled in a disposable working copy. The commands rebuild viewer data from the captures. Keep the original archive unchanged.

~~~sh
python -B postgres_check.py
python -B trace_check.py
~~~

[View the correction](trail.html) or inspect the [tool log](operations.md). Five rule-based clients share a Meko Local datapack. An assessor finds the buyer’s day 2 memory. An editor compares three dated decisions with source approvals checked by PostgreSQL. A signed day 4 attachment permits correction. The buyer updates and promotes the memory after the editor confirms the changed text. After Meko restarts a fresh reviewer finds the corrected lesson in knowledge and checks the original. A fifth role verifies the checkpoint.

The two candidate reminders are authored. The application checks which one is supported. Local embedding and reranking run inside the official service. No generative model API is called. The additional capture covers 46 successful application MCP calls, including 24 conversation writes and 19 decision versions. Client times exclude protocol handshakes, local identity checks, setup probes and separate SQL processing. Authenticated transport headers and local credentials are excluded. Role labels distinguish clients, without claiming access isolation.

## Reproduce the PostgreSQL experiments

Use the dedicated isolated Linux environment described under **Reproduce with the official service**. Set the same local-only environment flags. These experiments were captured under UID 65534 with Python 3.12, Meko Local 1.20261215.0 and PostgreSQL 16.16. Each service check requires an unprivileged account. Put the server and client binaries for PostgreSQL 16 on PATH, including initdb, pg_ctl and psql. Use the same Linux account and an English C.UTF-8 locale. The [package list](release-hashes.json) records our Ubuntu builds. Binaries are not bundled. No existing database, cloud service or system-level installation is needed.

~~~sh
export MEKO_CALL_HOME=false YB_DISABLE_CALLHOME=1 MEKO_UPDATE_CHANNEL=off
export OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 GOMAXPROCS=1 GOMEMLIMIT=128MiB
export MEKO_HOME="$(mktemp -d)"
python3 -B bridge.py all > postgres.ndjson
python3 -B postgres_check.py
export MEKO_HOME="$(mktemp -d)"
python3 -B record_calls.py > tool-record.json
python3 -B trace_check.py
~~~

Each experiment creates a private temporary cluster under /tmp with peer authentication, no TCP listener and fsync on. The harness stops its private services. Retain or dispose of each MEKO_HOME as local test data. The [historical SQL rules](policy-original.sql) evaluate document scope, receipt and effective dates, signatures and unresolved conflicts. In each of nine independent cases the Meko service and the database were restarted. Two database writers reach a common advisory barrier. A unique key protects simulated notices. A held order cannot enter the queue. We check the result again after a retry and put it back in a Meko artifact for a separate reader. See the [459 dated comparisons](postgres.ndjson). This is an application integration of Meko Local with a separate PostgreSQL server. Hosted AMP is untested.

## Earlier practice exercise

The [earlier interface](judge.html) compares three layouts using a repeated approval pattern. Reserve it for practice after the independent reading. Each round has six questions and five relevant source records. The original local JSON format is specific to these three practice layouts.

Each route rotates the decision trace, chronological list and transcript across three renamed cases. The underlying approval pattern is the same. Compare first-round success separately to reduce practice effects. Report timeouts, failures and missing data before computing any median. Unverified local reports are informal observations. The exercise records no name and sends no information. Automated checks of layouts and scoring do not measure human performance.

The local report contains fixed answer choices, elapsed times and record opens. If volunteers independently choose to share all three JSON reports, a reviewer can check consistency and calculate a summary locally. Run the command alongside the same postgres.ndjson revision used by the browser.

~~~sh
python -B reader_audit.py reading-route-A.json reading-route-B.json reading-route-C.json
~~~

The checker recalculates expected answers and source order for each assignment, verifies the cutoffs and referenced Meko messages, separates first exposure from repeated rounds and suppresses times when there are no passing rounds. It never verifies participant identity. The included reader-check.txt documents only scripted controls.

## Earlier control set



A buyer cleared a purchase of silver handles yesterday. An approval arriving today makes a shipment unsafe to release. Can a new reviewer justify both the original decision and the hold, even if the first reviewer went offline?

The order date stays fixed on day 2. Day 1 approval D1 marked order 09 as display samples. Drawing R2 only requires bronze for installed handles. Approval I2 was effective on day 2 and received on day 3. It identifies installation use. The later information changes the current recommendation without rewriting the earlier record.

## See the result

Open [index.html](index.html) with its neighboring files in a current browser. This is an interactive replay of **Meko Local 1.20261215.0** records, including the source data returned over MCP. No account or service is needed to read it.

1. Select **Day 2** and **Day 3**. Open the D1 and I2 source links under order 09. A source has separate effective and receipt dates. Open the rejected alternative.
2. Select **Remove attachment** to see Verify block release. **Recover** reveals the signed copy on day 4. Return to day 3 to hide that copy again.
3. Select Standard, then **Meko handoff**. Inspect the five measured processes, especially steps 3 and 4 across the server restart. Expand the IDs. Choose **Verify & inspect artifact** to recompute SHA-256 in the browser and export the exact payload bytes. The first checkpoint is reconstructed from the archived prefix and checked against the captured digest. The remaining records are assembled from the captured payloads. A digest match checks consistency within the archive. It does not authenticate the author.
4. Compare the [audit](audit.md), [archive](verification.json), [cutoff table](cutoff.json) and [test results](meko-tests.txt). **Export case** includes every cutoff for that scenario. Cutoffs are a reasoning tool and do not restrict access to the full archive.

The browser remembers the selected archive case, day, order, tab and recovery step locally. Reopening the same file or loopback origin resumes that view when storage is available. Changing the server port creates a new origin. The **Verify server restart** button opens the actual captured post-restart checkpoint. Browser preferences are separate from the Meko service restart. The browser never relaunches Meko.

The [133-second film](demo.mp4) has [English captions](demo.vtt). The records are synthetic. There is no dispatch integration or personal data in the fixtures.

## Reproduce without a service

Use a fresh working copy with Python 3.12 and SQLite. Keep assertions enabled. The first command regenerates the audit and the viewer data from verification.json.

```text
python -B verify.py
python -B boundaries.py
python -B run.py
python -B contract.py
python -B meko_local.py test
python -B serve.py --open
```

The server listens on a temporary loopback port. Close it with Ctrl+C. Windows reviewers can run Run.cmd. Open /index.html at the displayed address. The What if control validates three fields and runs a local calculation in the server process. Change the receipt day, effective day or approval contents. The viewer labels the result as a local simulation and disables the Meko archive control until another recorded scenario is selected. The server has no operation that sends a notification or starts Meko.

The independent boundary suite checks 459 order outcomes, 192 combinations of the changed approval and nine altered evidence bundles. The local SQLite suite restarts processes and changes input ordering. The MCP fixture tests protocol failures. These are separate from the Linux service run.

## Reproduce with the official service

Use a dedicated, unprivileged Linux x86-64 environment with Python 3.12 and a verified [Meko 1.20261215.0 release](https://github.com/yugabyte/meko/releases/tag/meko-v1.20261215.0). The tested archive was meko-1.20261215.0-linux-x64.tar.gz. Its SHA-256 was fbc0fabc6de2c15aef7924df9595a8d022907346328f4a7d838c8152f9c02a84. Keep the extracted release structure intact with its bin directory on PATH. Run in a fresh, private copy of the project with no existing Meko instance or linked cloud workspace.

The harness requires an isolated network namespace with loopback as its only interface, no routes, and a non-root account. The test namespace confined both the server and all clients. The code rejects an unknown cloud state or a catalog with more than one datapack. Do not reuse a working user's home directory or run the test with optimized Python flags.

```sh
umask 077
export MEKO_HOME="$(mktemp -d)"
export MEKO_CALL_HOME=false YB_DISABLE_CALLHOME=1 MEKO_UPDATE_CHANNEL=off
export OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 GOMAXPROCS=1 GOMEMLIMIT=128MiB
python3 -B run_meko.py probe
python3 -B run_meko.py evidence > fresh.ndjson
python3 -B verify.py fresh.ndjson
python3 -B boundaries.py
```

The first command using Meko starts a disposable server, inspects the local catalog and stops the server. The evidence command starts its own server, runs all nine cases and closes it. It leaves test data in MEKO_HOME. Keep that directory private. No bearer tokens belong in the archive. The verifier replaces working copies of the evidence and audit. Retain the original captured bundle independently.

## What Meko does

In the sequential trial, three deterministic software agents use Meko as their sole cross-process record of case contents. The coordinator passes artifact handles, a session label and a case identifier. The case identifier seeds only the intake role. No language model or remote inference service participates.

- **Intake** stores the order lines, approvals and rule with artifact_put. It checks artifact_get and records a conversation turn.
- **Assessment** fetches the original bundle, appends a decision with evidence, alternative and next action for each line, then stores a complete assessment artifact. The process exits with code 72 after persisting the record.
- **Review** reads the linked artifacts and recalculates each decision. It suppresses superseded versions, stores a checkpoint after one simulated notice and exits with code 73.
- The coordinator stops and restarts meko serve. A fresh reviewer opens the same conversation, follows the stored assessment and checkpoint handles, and handles only outstanding reviews. A final process repeats review. A stable message seed and an existing review set prevent duplicate turns and duplicate mock entries. The run compares conversation_get and every returned artifact. The server restart was controlled. The two worker exits were deliberate failures.
- The [offline verifier](verify.py) projects the recovered records into an in-memory SQLite view to generate the audit. This database was never a recovery source for the Linux workers.

At the late cutoff the standard case contains 17 orders and 18 decision versions. One revision supersedes a decision. Fourteen entries qualify for simulated notices and three are held. In the nine independent scenarios, 45 worker executions produced 161 decision versions and 128 simulated notices, with zero added by the repeat passes.

## Limits and measurement

The three navigation views use the same records. [Scripted Chrome measurements](comparison.json) rotate the view order three times and open four known references per view. They measure browser automation and the position of the link, including the depth of the scrollable region. They cannot measure human search speed. Timed review is a voluntary six-question exercise local to the page. A reconstructed chronological transcript represents source intake, not an actual chat between humans.

The first experiment was sequential. A separate synchronized trial below covers two reviewers. Real dispatch, host power loss and human performance remain unmeasured. A mock checkpoint demonstrates replay behavior only. The experiment cannot prove exactly-once delivery to an external service. All scenarios, application code, diagrams implicit in the UI and captions were prepared for this challenge with Codex assistance. Meko is used under its own [upstream terms](https://github.com/yugabyte/meko). Its binaries and data directory are not bundled.


## Return with only the run label

Open [Trace & recovery](proof.html). Select **Read the proof** for day-specific evidence. Select **Race two readers** for the parallel recovery experiment. Select **Reject a bad record** to see why even a validly encoded, stored record still needs a decision check.

In a second isolated run, we restart Meko immediately after the first reviewer checkpoint. The two replacement workers receive an opaque run label and the local service environment. They receive no case number, decision list, artifact handles or local answer file. Each uses the three conversation identities to locate intake and assessment artifacts, check every saved message against the original records and validate the ordered review prefix. A barrier requires both workers to finish reading before either writes. A deterministic message seed makes both report the same final acknowledgment. A third worker repeats the review. Each rebuilds the full decision set for validation. This is a correctness experiment, with no claim of reduced computation.

For each case, the negative test then saves a deliberately inconsistent mock notice list to this disposable context. One valid action is replaced with a notice for held order 07. The stored object has a valid content digest. The new worker refuses it before writing another message. This experiment ends with the invalid test message present, and a new run uses a fresh run label. The [trace audit](trace-audit.md) is built from the last valid assessment conversation and checkpoint. It includes the original IDs of the Meko messages. The output is a local projection of the returned messages. No live orders were submitted.

Use the same Linux isolation and environment as above, with a fresh private home. Preserve the original run separately.

~~~sh
export MEKO_HOME="$(mktemp -d)"
python3 -B cold_rejoin.py full > rejoin.ndjson
python3 -B crosscheck.py
~~~

The second command can also run on Windows with the saved [Meko records](rejoin.ndjson). It verifies all 161 decision versions against the separate sequential run, rebuilds the standard audit and proof-data.js, and rejects five changed evidence bundles. Nine parallel tests and nine repeat reads converge on one final checkpoint per case, with nine incorrect test entries refused. These results apply to two identical deterministic readers. They do not establish general conflict resolution or exactly-once delivery to an external service.

## Teach a reminder and return after restart

Open [Shared knowledge](recall.html). We used a separate, disposable local datapack with only synthetic text. The intake agent saved five authored reminders with memory_add. The assessment role checked the exact text and scope of each result using memory_search. The intake role then called memory_promote. Once the local server restarted the review agent retrieved the guidance from knowledgebase_search and reopened original source artifacts. The packaged embedding and reranking models ran offline. The procurement rules decide the outcome independently of any retrieval score. The [test archive](recall.json) contains the reminder, question, ranks, reference, source digest, measured call time and decision for each example.

Use the same isolated service setup with a new private home and the packaged models available next to the executable.

~~~sh
export MEKO_HOME="$(mktemp -d)"
python3 -B recall.py > recall.json
python3 -B recall_check.py
~~~

On the five fixed questions the intended reminder ranked first in both stages. These five questions are authored examples, not an independent benchmark. The service check waits for the context engine after HTTP health becomes available. The trace audit and parallel experiment can still run without semantic retrieval. This five-question experiment uses the Local storage engine. Separate PostgreSQL checks appear above. Cloud synchronization is off.

</details>
