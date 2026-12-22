# OpenPit acceptance record

Copy this file to `local/` for each run. Keep the raw checkout CSV, machine paths and recordings private. Link a redacted summary from the corresponding issue.

| Field | Entry |
|---|---|
| Task, test ID, operator and date | |
| Commit, DCS build, DCS-BIOS version, aircraft | |
| Board, firmware, panel revision and wiring revision | |
| Monitor, resolution, scaling, browser zoom, headset mode | |
| Mission conditions, seat datum and warmup | |
| Required parts present, missing or substituted | |
| Previous run and defect links | |

## Per-module results

Use Pass, Fail, Blocked, Untested or N/A with a reason. Enter counts from the [checkout sheet](hardware.md#generate-a-control-by-control-checkout) and retain the raw rows.

| Panel | Bench | In sim | Installed | Exceptions and evidence |
|---|---|---|---|---|
| UFC | | | | |
| NMSP | | | | |
| HSI | | | | |
| Left MFCD | | | | |
| Right MFCD | | | | |
| CDU | | | | |

## M1 reference values

| Check | Cockpit reference | OpenPit value | Difference or observed result | Verdict |
|---|---|---|---|---|
| Heading A, course, bug | | | | |
| Heading B, course, bug | | | | |
| 359° / 000° wrap | | | | |
| Bearing 1, valid and invalid | | | | |
| Deviation left / center / right | | | | |
| Power off / on | | | | |
| CDU page 1, all ten rows | | | | |
| CDU page 2, scratchpad add / erase | | | | |
| Loss / resume and other aircraft | | | | |

## Physical installation

| Item | Required | Measured | Evidence or follow-up |
|---|---|---|---|
| Display region, origin, scale mark | | | |
| Clearance behind panel and full control travel | | | |
| Offset from seat datum and remount error | | | |
| Current per rail, idle / all on, limiting component | | | |
| Control cycles, paired inputs and lamp states | | | |
| USB order changed, unplug held, resume | | | |
| Optional VR center / left / right / recenter | | | |

## Performance, faults and sign-off

| Metric | Run A | Run B | Run C | Result |
|---|---|---|---|---|
| Baseline p95 frame time, ms | | | | |
| Active p95 frame time, ms | | | | |
| Cold boot and calibration restore | | | | |

- Median change, video and switch latency p95, sample count and method —
- Time to blank, recovery, unintended events, one-hour run —
- Actual active hours, parts and rework cost —
- Failures, exceptions, defect links, next retest —
- Decision and date — **Pending**. Identify who verified each level before closing.
