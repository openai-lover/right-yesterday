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

## Where these decisions came from

Every row came from the assessment conversation retrieved after a restart of Meko Local. Each decision matches both the input record and a separate saved assessment. The review table reflects the last valid checkpoint before a deliberately incorrect test write.

|Decision|Meko message ID|
|---|---|
|D2-PO01|09f6ba5fe1eb33af227dd7fec453f3a6|
|D2-PO02|9daba06568d1ba397e5607cfd1a02576|
|D2-PO03|d394d995ea827283294142f481f83115|
|D2-PO04|2dfeb559a6ed62e19c959e6009d59335|
|D2-PO05|17ea4930178871a7e4893c97eb844f6a|
|D2-PO06|69a4db32a0d109d6acc2d1fff69616b9|
|D2-PO07|1501750979d3b82c7e1b58a4a50e2357|
|D2-PO08|1173464675afec3db2c229b257850736|
|D2-PO09|de5f3f26f0c6da3256ce6ca6c042a559|
|D2-PO10|190d112b3f99bf6d6c3515f4d728327a|
|D2-PO11|57b7ace54b95239bb29ffe6547e53058|
|D2-PO12|0d3fe9434fdf5bab4d2ad0f1b5418255|
|D2-PO13|ccf9dc49f8da943d1b23e49007570937|
|D2-PO14|226d33fb044bb9fbf9eee9fdf4479ff9|
|D2-PO15|61a172f5e33b5e4673e25a761cc9c039|
|D2-PO16|c32eb7f1562e9abd2ee57dbb1c2d2b59|
|D2-PO17|8d8671b45bdd8e537f0aae6430bc3a25|
|D3-PO09|4cce23a2965948716109481f1abdd184|

[Full evidence](rejoin.ndjson) · [Recovery experiment](proof.html)
