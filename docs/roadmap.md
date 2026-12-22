# OpenPit · A-10C II build plan

**Target for v1.0** · Fly a complete sortie with one DCS PC, a removable front panel and a side-mounted CDU. Use the existing UFC, a working navigation selector, a two-knob HSI, two independent MFCDs and a full CDU. Operate these controls by touch and verify what the aircraft actually did. Keep keyboard and mouse access for everything outside this set.

[Milestones](https://github.com/notthatbreezy/openpit/milestones) · [Work items](https://github.com/notthatbreezy/openpit/issues) · [Hardware and test methods](hardware.md) · [Run record](record.md) · [First live test](bench.md)

## What exists today

The initial prototype at [75e08bc](https://github.com/notthatbreezy/openpit/commit/75e08bc) has a local Python reader, browser demo, single-instrument placement and a partial HSI and ten-row CDU. Synthetic stream tests pass. The installed map loads. Live fidelity, video, input hardware, physical fit and VR alignment are unverified. All seven milestones start open. A successful software demo alone closes none of them.

## Work and purchase sequence

Each row is incremental. Hours include active design, coding, assembly, debugging and test time for one experienced builder. The hardware column includes hands-on tests even where no parts are bought. Dollars are provisional US allowances for parts and retries. See [cost assumptions](hardware.md#cost-assumptions) before adding screens.

| Milestone and required result | Software h | Build/test h | Total h | Parts | Finish after |
|---|---:|---:|---:|---:|---|
| [M1 · Local evidence](https://github.com/notthatbreezy/openpit/milestone/1) | 4–8 | 4–8 | 8–16 | $0 | None |
| [M2 · Seat and display fit](https://github.com/notthatbreezy/openpit/milestone/2) | 2–4 | 8–16 | 10–20 | $0–40 | M1 for live checks |
| [M3 · First working module](https://github.com/notthatbreezy/openpit/milestone/3) | 8–14 | 10–20 | 18–34 | $35–95 | M1 + M2 |
| [M4 · Navigation station](https://github.com/notthatbreezy/openpit/milestone/4) | 12–22 | 10–20 | 22–42 | $20–65 | M1–M3 |
| [M5 · Two working bezels](https://github.com/notthatbreezy/openpit/milestone/5) | 14–28 | 22–42 | 36–70 | $65–185 | M2–M4 |
| [M6 · Data entry](https://github.com/notthatbreezy/openpit/milestone/6) | 10–22 | 20–38 | 30–60 | $45–135 | M1–M4 + agreed monitor layout |
| [M7 · Local release](https://github.com/notthatbreezy/openpit/milestone/7) | 4–8 | 8–16 | 12–24 | $25–75 | M1–M6 |
| **Local v1.0** | **54–106** | **82–160** | **136–266** | **$190–595** | All seven |

**Useful stopping points.** M1–M2 take 18–36 h and answer whether the layout and videos are feasible. M3 takes the cumulative total to 36–70 h for one complete custom panel. At M4 the cumulative 58–112 h delivers a usable navigation station, even if the larger build stops there.

At six hands-on hours per week the base plan takes about **23–45 active weeks**. Reserving another 25% for integration surprises gives **170–333 h**, roughly **29–56 active weeks**. Unattended printing, shipping and calendar breaks extend elapsed time. The ranges are estimates, not delivery dates. Re-estimate remaining tasks with actual hours after M2, M3 and the first MFCD. The second bezel estimate assumes design reuse.

## First two sessions

1. **One hour, no purchases.** Start the demo and live views on separate ports. Confirm which is which. Save a copy of [the run record](record.md) in the ignored local folder. Start a powered, unpaused A-10C II. Photograph or note the cockpit heading, course and bug alongside the browser and local state. Change course through north. Record mismatches before touching any mapping.
2. **Two hours, one display and cardboard.** Finish the baseline observations, trace the existing controller and its clamp envelope, and mock up a single MFCD corner. Check whether both real DCS exports can be displayed in temporary desktop regions. Stop any display order if the two pages or measured area cannot be verified.

## Requirements and decisions

| ID | Requirement | Verification owner |
|---|---|---|
| R01 | Demonstrate the displays offline. In live mode the simulator owns state. Never silently substitute simulated data. | M1-B · synthetic regression and live interruption |
| R02 | Decode by installed control name. Support the A-10C II reference installation first. Validate real angular conventions, glyphs and invalid states. | M1-A/B, M4-A, M6-A |
| R03 | Keep video and telemetry independent. DCS supplies each actual MFCD image. DCS-BIOS supplies gauge and CDU data. | M2-B, M5-A |
| R04 | Mount, align, detach and reconnect individual panels without dismantling the others. Preserve full travel of existing flight controls. | M2-A/C, M3-B, M4-B, M5-C, M6-B |
| R05 | Every commanded function has one input owner. Device connection or mission changes must produce zero unintended cockpit actions. Aircraft feedback drives lamps. | M3-A/B, M5-B/C, M6-A/B, M7-A |
| R06 | Persist calibration across restart and map each display to a measured opening. A screen behind a mask must be legible from the seat. | M4-A/B, M5-A, M6-B |
| R07 | Run the complete baseline on one PC without LAN, new firewall rules or a second simulator. Keep the default Python viewer read-only. | M1-B, M7-A |
| R08 | Tolerate loss of a feed, panel or display. Document recovery, latency and cost to the simulator. | M1-B, M3-A, M5-A, M7-A |
| R09 | A clean checkout, original build notes and a measured parts list reproduce the bench setup. Distribute only authorized assets. | M7-B |

**Architecture.** Keep Python and browser SVG/text for the local viewer. Test display placement against the physical panel before committing to a layout editor. Start with one USB device and separate feedback, using a local serial adapter or HID bindings. Choose firmware after measuring I/O and library support. Consider Rust for a measured bottleneck. Keep the display HTTP API read-only. Test video using native local exports before considering capture or encoding.

**Parallel work.** M2-A may start immediately. M2-B needs the M1-A baseline. After M4, the CDU scan prototype can proceed while the left MFCD is being built. Finish both bezel clearances before committing to the side mount. An integrated milestone requires all previous milestones even when a bench task starts earlier.

## Acceptance backlog

Each linked issue contains the hardware list, executable checks and evidence for one work item. Use GitHub for current status, defects and results. The criteria below summarize the initial plan. When a requirement changes, update its issue, record the reason and revise this plan in the same change.

### M1 · Verify the local cockpit feed

On the DCS PC only. Establish a repeatable comparison against a running A-10C II before using telemetry for hardware decisions.

- [1A · Record a live A-10C II baseline](https://github.com/notthatbreezy/openpit/issues/1) (4–8 h). A filled baseline record and reproduction steps. This is a measurement task. Defects block M1-B until corrected.
- [1B · Correct gauge mappings and prove data loss behavior](https://github.com/notthatbreezy/openpit/issues/2) (4–8 h). Before/after observations, test output and a passing bench record.

### M2 · Fit the cockpit and reuse the UFC

Confirm the dimensions, mounting, display route and VR reach with inexpensive mockups. Keep the existing UFC usable.

- [2A · Mock up sightlines and choose a screen layout](https://github.com/notthatbreezy/openpit/issues/3) (5–10 h). Dimensioned sketch, interference checklist and display allocation. Decide shared versus separate screens.
- [2B · Prove local left and right video export before buying displays](https://github.com/notthatbreezy/openpit/issues/4) (2–4 h). Two viewport dimensions, frame-time comparison and rollback check. No mission files or third-party images in the repo.
- [2C · Mount the existing UFC and validate its bindings](https://github.com/notthatbreezy/openpit/issues/5) (3–6 h). Measured riser dimensions, a completed UFC input sheet and any intentionally omitted functions.

### M3 · Build one working navigation panel

Prove the electrical, firmware and DCS round trip on the Navigation Mode Select Panel (NMSP). Reuse this method for later controls.

- [3A · Prototype a local button, lamp and disconnect cycle](https://github.com/notthatbreezy/openpit/issues/6) (8–14 h). Trace of the 30 cycles, a mouse-driven lamp change and the failure tests.
- [3B · Assemble and qualify the complete NMSP](https://github.com/notthatbreezy/openpit/issues/7) (10–20 h). As-built wiring, parts, firmware revision, channel results and installed reach test.

### M4 · Mount the HSI and two encoders

Make the horizontal situation indicator usable from the seat. Validate gauge math, saved placement, encoder direction and physical fit.

- [4A · Complete HSI indications and reusable screen calibration](https://github.com/notthatbreezy/openpit/issues/8) (12–22 h). Calibration values, counter and flag test results, and a reusable test pattern.
- [4B · Fit the HSI bezel and independent heading and course knobs](https://github.com/notthatbreezy/openpit/issues/9) (10–20 h). Completed HSI checkout sheet, encoder configuration, measured fit and seated run.

### M5 · Integrate both MFCDs

Show both multifunction color displays from DCS and verify each physical bezel independently, then together.

- [5A · Validate both local MFCD viewports at final size](https://github.com/notthatbreezy/openpit/issues/10) (10–18 h). Working dimensions, placement profile without personal paths and measured performance.
- [5B · Build one MFCD bezel and verify its entire input map](https://github.com/notthatbreezy/openpit/issues/11) (14–28 h). Left checkout sheet and a reproducible template for the second bezel.
- [5C · Duplicate the bezel and test left/right isolation](https://github.com/notthatbreezy/openpit/issues/12) (12–24 h). Right sheet, reconnect record, assembled parts count and dual-screen performance run.

### M6 · Install the CDU keypad and screen

Build the control display unit as a removable assembly. Verify every key and the 24 × 10 display in the same session.

- [6A · Qualify CDU rendering and define the keyboard scan map](https://github.com/notthatbreezy/openpit/issues/13) (10–22 h). Glyph and input map, scan test, board layout and display scale.
- [6B · Install and qualify the physical CDU](https://github.com/notthatbreezy/openpit/issues/14) (20–38 h). CDU sheet, typing results and an as-built mounting template.

### M7 · Qualify the local build for v1.0

Rebuild from documented parts, cold boot, fly and recover from faults with all supported hardware installed on a single DCS PC.

- [7A · Exercise the complete local cockpit under load and faults](https://github.com/notthatbreezy/openpit/issues/15) (8–16 h). One integrated run record, hardware revisions, performance data and links to any failures.
- [7B · Publish a reproducible local v1.0 build](https://github.com/notthatbreezy/openpit/issues/16) (4–8 h). Tagged source, release notes, references to acceptance evidence and a reproducible build.

## How a part earns acceptance

Record **bench**, **in sim**, and **installed** separately. A printed faceplate or rendered gauge can pass a bench check. An installed module must also pass its live checks, work from the seat and retain its identity and placement after reconnection. Post a redacted run record with the exact revisions and links to any exceptions. Close a milestone only when all its issues have evidence. Unavailable hardware means pending. No silent waivers.

An unintended command, a stuck control, stale data shown as current, reversed navigation indication, physical interference or an unstable mount blocks the affected milestone. Reproduce, fix and rerun the failed check plus adjacent controls. Cosmetic inaccuracies may be deferred in a linked issue if labels and function remain clear. A new hardware or firmware revision reopens the affected checks.

## Beyond the first release

These independent extensions are excluded from the total. Pick the next one based on use during M7.

| Extension | Additional active hours | Hardware and minimum completion test |
|---|---:|---|
| Second PC | 12–28 for telemetry, then 16–40 for video | Spare PC, wired link and actual displays. Start with read-only relay. Match 20 state changes, disconnect the cable, recover without stale indications, compare video latency and run 60 minutes. Keep single-PC fallback. |
| Flight and engine gauges | 24–60 | Additional measured screen area, bezels and required adjustment knobs. Compare each gauge at low, middle and high values, including flags and power loss. |
| Gear and HUD control panels | 20–50 | Lever, detents, switches, lamps and removable harness. Verify every position and indication, three simulated gear cycles and no command on reconnect. |
| Radios, startup and side consoles | 25–70 per functional group | Physical knobs, switches and readouts as needed. Complete that group's task from cold, change it via cockpit controls, verify feedback and recover after reconnect. |
| Mixed reality refinement | 8–24 | Headset and a compatible passthrough path. Repeat the seat test at all intended eye positions and after recentering. Record occlusion and legibility in motion. |

A full replica, automated voice assistant, custom PCB production and other aircraft require separate estimates. The first release can be completed with ordinary external screens. VR-only variants are useful builds with a different acceptance claim.
