# Right Yesterday · local audit

Synthetic procurement. The day-2 drawing and order date stay fixed. All cutoffs are end of day, UTC. No actual dispatch.

R2 • From day 2, installed handles on B East must be bronze. Display samples are exempt.

18 decisions, 18 completed reviews and 14 simulated notices.
PO09 retains its day-2 decision in history. Its day-3 revision suppresses the earlier pending notice.

## Decision register

|Record|Decision|Why|Rejected alternative|Follow-up|Sources|Prior|
|---|---|---|---|---|---|---|
|D2-PO01|Keep|The building is A. R2 targets B.|A hold would extend R2 beyond its scope.|Retain the original specification. Simulate a notice only. (mock logged)|[PO-01](#po-01), [R2](#r2)|First assessment|
|D2-PO02|Keep|The wing is North. R2 targets East.|A hold would extend R2 beyond its scope.|Retain the original specification. Simulate a notice only. (mock logged)|[PO-02](#po-02), [R2](#r2)|First assessment|
|D2-PO03|Keep|The finish is Bronze. R2 targets Silver.|A hold would extend R2 beyond its scope.|Retain the original specification. Simulate a notice only. (mock logged)|[PO-03](#po-03), [R2](#r2)|First assessment|
|D2-PO04|Keep|The building is C. R2 targets B.|A hold would extend R2 beyond its scope.|Retain the original specification. Simulate a notice only. (mock logged)|[PO-04](#po-04), [R2](#r2)|First assessment|
|D2-PO05|Keep|The component is Plate. R2 targets Handle.|A hold would extend R2 beyond its scope.|Retain the original specification. Simulate a notice only. (mock logged)|[PO-05](#po-05), [R2](#r2)|First assessment|
|D2-PO06|Keep|The building is A. R2 targets B.|A hold would extend R2 beyond its scope.|Retain the original specification. Simulate a notice only. (mock logged)|[PO-06](#po-06), [R2](#r2)|First assessment|
|D2-PO07|Hold|A7 requires installation. A silver handle conflicts with R2.|A display exception cannot cover installation.|Block release and request a bronze substitute. (blocked)|[PO-07](#po-07), [R2](#r2), [A7-07-D1-0900](#a7-07-d1-0900)|First assessment|
|D2-PO08|Keep|The component is Lock. R2 targets Handle.|A hold would extend R2 beyond its scope.|Retain the original specification. Simulate a notice only. (mock logged)|[PO-08](#po-08), [R2](#r2)|First assessment|
|D2-PO09|Keep|D1 designates a display sample. The installation rule does not apply.|R2 covers installed handles only.|Retain the original specification. Simulate a notice only. (superseded)|[PO-09](#po-09), [R2](#r2), [D1-09-D1-0900](#d1-09-d1-0900)|First assessment|
|D2-PO10|Keep|The wing is West. R2 targets East.|A hold would extend R2 beyond its scope.|Retain the original specification. Simulate a notice only. (mock logged)|[PO-10](#po-10), [R2](#r2)|First assessment|
|D2-PO11|Keep|The building is A. R2 targets B.|A hold would extend R2 beyond its scope.|Retain the original specification. Simulate a notice only. (mock logged)|[PO-11](#po-11), [R2](#r2)|First assessment|
|D2-PO12|Hold|A12 requires installation. A silver handle conflicts with R2.|A display exception cannot cover installation.|Block release and request a bronze substitute. (blocked)|[PO-12](#po-12), [R2](#r2), [A12-12-D1-0900](#a12-12-d1-0900)|First assessment|
|D2-PO13|Keep|The finish is Bronze. R2 targets Silver.|A hold would extend R2 beyond its scope.|Retain the original specification. Simulate a notice only. (mock logged)|[PO-13](#po-13), [R2](#r2)|First assessment|
|D2-PO14|Keep|The building is A. R2 targets B.|A hold would extend R2 beyond its scope.|Retain the original specification. Simulate a notice only. (mock logged)|[PO-14](#po-14), [R2](#r2)|First assessment|
|D2-PO15|Keep|The building is C. R2 targets B.|A hold would extend R2 beyond its scope.|Retain the original specification. Simulate a notice only. (mock logged)|[PO-15](#po-15), [R2](#r2)|First assessment|
|D2-PO16|Keep|The building is C. R2 targets B.|A hold would extend R2 beyond its scope.|Retain the original specification. Simulate a notice only. (mock logged)|[PO-16](#po-16), [R2](#r2)|First assessment|
|D2-PO17|Keep|The wing is South. R2 targets East.|A hold would extend R2 beyond its scope.|Retain the original specification. Simulate a notice only. (mock logged)|[PO-17](#po-17), [R2](#r2)|First assessment|
|D3-PO09|Hold|I2 requires installation. A silver handle conflicts with R2.|A display exception cannot cover installation.|Block release and request a bronze substitute. (blocked)|[PO-09](#po-09), [R2](#r2), [I2-09-D3-0900](#i2-09-d3-0900)|D2-PO09|

The intake process stored each source. The rules reviewer chose between Keep, Hold and Verify. The release reviewer checked the saved decisions in a fresh process.

## Sources

### R2

R2 • From day 2, installed handles on B East must be bronze. Display samples are exempt.

### PO-01

Building A, East wing. 4 × Silver Handle.

### PO-02

Building B, North wing. 7 × Silver Handle.

### PO-03

Building B, East wing. 10 × Bronze Handle.

### PO-04

Building C, South wing. 13 × Black Latch.

### PO-05

Building B, East wing. 16 × Silver Plate.

### PO-06

Building A, West wing. 19 × Gold Hinge.

### PO-07

Building B, East wing. 22 × Silver Handle.

### PO-08

Building B, East wing. 25 × Silver Lock.

### PO-09

Building B, East wing. 28 × Silver Handle.

### PO-10

Building B, West wing. 31 × Silver Handle.

### PO-11

Building A, South wing. 34 × Silver Rail.

### PO-12

Building B, East wing. 37 × Silver Handle.

### PO-13

Building B, East wing. 40 × Bronze Handle.

### PO-14

Building A, South wing. 43 × Black Pull.

### PO-15

Building C, West wing. 46 × Silver Plate.

### PO-16

Building C, East wing. 49 × Bronze Latch.

### PO-17

Building B, South wing. 52 × Silver Handle.

### A7-07-D1-0900

Approval A7 designates order 07 for installation from day 1. Received D1 at 09:00 UTC.

### A12-12-D1-0900

Approval A12 designates order 12 for installation from day 1. Received D1 at 09:00 UTC.

### D1-09-D1-0900

Approval D1 designates order 09 for display from day 1. Received D1 at 09:00 UTC.

### I2-09-D3-0900

Approval I2 designates order 09 for installation from day 2. Received D3 at 09:00 UTC.
