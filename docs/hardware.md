# Physical build and qualification

[Roadmap](roadmap.md) · [Printable run record](record.md) · [Live baseline](bench.md)

Build the first panel on the same PC that runs DCS. The objective is a serviceable, seated simulator setup. The first four purchase decisions depend on measurements. Nominal CAD dimensions and diagonal screen sizes are insufficient.

## Buy in stages

| Step | Required to start | Physical exit condition | Purchase released by the test |
|---|---|---|---|
| M1 · Live feed | Running DCS, DCS-BIOS, current display and a mouse | Actual cockpit readings and failures compared with the local dashboard | No purchases |
| M2 · Geometry | Existing USB UFC with front brackets, scrap, clamps, card, ruler, tape, current or borrowed display | Mounted UFC, measured openings and two independent live MFCD exports. Save the profile rollback steps. | One set of electronics samples and one test display if needed |
| M3 · Navigation controls | One development board, test switch and LED, printer access, basic meter, connectors and hand tools | Mounted seven-button NMSP with toggle and nine tested indicator channels, including a live mode selection | Commit to that controller family and connector pitch |
| M4 · Physical HSI | Two encoders, controller channels, printed ring and an LCD region that fits the measured cutout | Both knobs, masks, counters, needles and flags usable together with calibration retained after a restart | Reuse the mounting pattern and scale profiles |
| M5 · Two MFCDs | Two independently addressable LCD regions and real DCS imagery. Prototype one corner and then the entire left side first. | Two complete bezels with all keys, rockers and selectors verified side by side | Duplicate only after the left assembly passes M5-B |
| M6 · Physical CDU | Dedicated or shared screen region, keyboard, mounting plate and controller | All keys and the live display work together at the seated position, including full throttle travel | Final harness lengths and permanent side mount |
| M7 · Integrated | All modules, supported cabling, final frame, control clearance and recovery instructions | Three cold starts, one hour under load and documented failure recovery | Optional second PC or further panels |

**Evidence levels.** A cardboard pattern is fit evidence. A borrowed screen may prove a viewport. Neither closes a mounted-display issue. The existing UFC is reused as supplied. No replacement CNC panel, custom PCB, second PC or headset purchase is required for v1.0.

## Functional bill of materials

Counts below come from one DCS-BIOS 0.11.8 A-10C map shared by the two aircraft variants. They describe functions. Design the pinout from electrical contacts, including switch returns, encoders, common lines, diodes and LED drivers. A control with multiple positions occupies one logical row.

| Module | Controls and feedback | First prototype | Installed hardware |
|---|---|---|---|
| UFC | 30 mapped input definitions, 1 caution indication | Existing unit and bindings | Front clamps on stiff shelf, USB strain relief. Reconcile real buttons to the map. Verify master-caution reset. Lamp feedback optional on a third-party device. |
| NMSP | 7 momentary keys, 1 maintained switch, 7 key indicators, UHF and FM indicators | One TCN button and one LED | Eight inputs, nine driven indicators, labeled faceplate and service plug. TISL is labeled nonfunctional in this map. Prove its electrical path and record the simulator limitation. |
| HSI | 2 incremental controls, 17 readbacks | One encoder, printed clearance section, calibrated dial | Two knobs with independent shafts, rigid LCD carrier, bezel and a view of the complete dial. Include both bearing pointers, distance and course drums, flags and deviation. |
| Each MFCD | 20 option-select buttons, 5 two-direction rockers and a three-position power selector | One corner, then left bezel | For the pair, 40 buttons, 10 rockers and 2 selectors. With two contacts per rocker and selector that is 64 input contacts before multiplexing. Keep left/right device identities distinct. |
| CDU | 59 two-state inputs, 4 two-direction controls, 10 display lines | One key cluster with a line select and a rocker | 67 switch contacts under the two-contact assumption. A 9 × 8 scan matrix offers 72 sites on 17 row/column lines. Budget diode isolation and separate lighting. Validate the actual switch type before board layout. |

Allow USB leads with slack, labeled removable connectors, fasteners, cable restraint, spare switches, filament, a multimeter and a controller with sufficient **usable** pins. Before ordering boards, check a real pin assignment against the firmware, reserved interfaces and electrical limits. Keep a per-device parts list with supplier, revision, quantity and measured cost. A powered hub is conditional on measured USB and port needs.

### Electrical checks before integration

1. Select one controller and one simple input path for the sample. A USB joystick binding can prove input first. Use a separate feedback path for lights. If serial commands replace bindings, remove duplicates and test the disabled state first.
2. Draw a pin and connector table. Include polarity, common return, signal levels, driver type, LED current limits and USB identity. Verify continuity and isolation with the assembly disconnected. Use manufacturer ratings for the actual parts. Never assume the board can directly drive a bank of illuminated switches.
3. Record measured idle and all-on current for each rail. Check board, driver, hub and supply ratings individually. Use a planning margin of 25% above measured continuous load. Stop integration for an unknown rating, reset, intermittent cable or unexpected heating.
4. Run an input logger before connecting command output. A press and release must each register once. Verify both directions, held states, simultaneous keys and startup switch mismatch. Confirm no command is replayed when the aircraft changes or the cable reconnects.
5. Put connectors where the module can be removed without pulling on adjacent wiring. Identify both ends. Keep vehicle controls and desk adjustments clear at full travel.

## Before buying screens or cutting the frame

Measure from a fixed reference such as the midpoint of the desk's front edge. Use millimeters and write down the seat setting. Keep the removable riser until you know which openings can share glass.

- **Fit.** Measure the active glass, outer case, stand, controls, port direction, cable bend, faceplate angle and space behind every switch. Add a paper rectangle for the display case behind the cutout. Two holes sharing glass must be coplanar. A switch body cannot occupy the same volume as the LCD.
- **Pixel allocation.** Multiply the opening width in mm by horizontal pixels and divide by measured active width in mm. Repeat for height. For example, a 130 mm opening over a 345 mm wide, 1920-pixel active area uses about 723 pixels across. Verify actual size with a 100 mm scale mark. Include OS scaling and browser zoom in the record.
- **Screen assignment.** Allocate regions for left MFCD, HSI, right MFCD and CDU. They can share monitors where the measurements allow. Confirm simultaneous outputs on the main GPU, orientation, adapters, power and exact x/y origins before ordering another screen. Test with two visibly different MFCD pages.
- **Print trial.** Print a small actual-size section with the thinnest web, largest switch, fastener and one legend. Measure hole fit and plunger return. Record filament, nozzle, layer, orientation and dimensional corrections. Split oversized parts along seams with supported joints. Keep clamping and knob loads off the LCD.
- **VR option.** First try a cardboard opening and a virtual dial. Mark neutral and 50 mm left/right head positions. Check legibility, hand occlusion, recenter and persistence over two sessions. Aim for under 5 mm apparent edge error at center and under 10 mm at the side marks. Record the viewing method. If it drifts or masks cover labels, retain tactile controls and defer optical claims. A physical LCD needs a view through passthrough to be seen in an opaque headset.

## Generate a control-by-control checkout

From the repository root on the DCS PC, run the following once per build. The helper works with DCS closed. It reads local definitions and writes an empty checklist. It never sends commands or starts the simulator.

```sh
python -m openpit.checkout
python -m openpit.checkout --mapping "path/to/A-10C.json" --out local/rev-b.csv
```

The first command creates `local/checkout.csv`. Existing sheets are protected from overwrite. Filter by **Task** or **Panel**. The reference map yields 192 rows, comprising 155 input definitions and 37 readbacks without associated inputs. Counts may change with a different export version. Reconcile any differences before buying parts.

Use **Untested**, **Pass**, **Fail**, **Blocked** or **N/A** in the three result columns. Write a pin or connector ID, observed behavior, revision and evidence reference. A missing required part is Blocked. Use N/A only with a reason such as an unavailable simulator function or the optional third-party lamp. Reconcile changes to the map and keep the original sheet with the matching build. Publish a summarized record with private details removed.

## Repeatable tests

The following are proposed acceptance targets for this build. They are not benchmark results. Adjust a target only by recording the evidence and accepting the change in its issue before closing it.

- **Inputs.** Ten deliberate cycles per fitted control unless the linked issue requires more. Include each direction, neutral and release. Require no duplicate, missed, cross-panel or stuck events. A three-position maintained switch must also be tested across reconnect with the virtual switch initially different.
- **Indications.** Drive both lamp states or compare low, mid and high gauge positions. Change a selection with the mouse and check that hardware follows. Record any unavailable combination and justify the exception. Test an invalid indication independently of a valid zero.
- **Latency.** Film the input and response together at a known frame rate or use timestamps on one clock. For 20 repeated taps measure from actuation to first visible change. Record method, frame resolution and sorted sample 19 as the nearest-rank 95th percentile. Target ≤150 ms for a local switch-to-indicator response. Use a separate 20-change comparison for video, targeting ≤100 ms added delay relative to the local in-game display.
- **Rendering cost.** Use the same warmed, three-minute scene, aircraft, camera, headset mode, refresh rate and graphics settings. Collect three runs each with the extra displays off and on. Compare the medians of each run's 95th-percentile frame time in milliseconds. Target ≤10% increase with no new sustained reprojection. Keep raw measurements local. If missed, reduce the export area, disable one view at a time and repeat.
- **Faults.** Interrupt telemetry, disconnect one device, change aircraft and restart DCS separately on the ground. Record time to clear and time to recover after updates resume. Stale display values must clear within three seconds in the foreground. No old input may be replayed. Confirm unrelated modules keep their settings.
- **Mechanical.** Use the seat and hand position from M2. Repeat a removal and refit, then measure alignment. Target ≤2 mm change and unrestricted control travel. Cable length, retention, screen glare and accessible fasteners are part of the installed test.

## Cost assumptions

The [roadmap](roadmap.md) allows **$190–595** for incremental electronics, prototype prints, modest mounting stock, harnesses and assembly consumables. These are planning allowances, not quotes. They assume existing tools, computer, HOTAS, UFC, printer access, basic lumber and available displays. Add taxes, shipping and major failed builds separately.

If no suitable displays are available, reserve **$150–450** for displays and adapters as a placeholder. That gives **$340–1,045** with those purchases. An optional permanent extrusion frame adds a provisional **$100–300**. Reprice after the actual screen count and cut lengths are known. Dedicated VR software and a second-PC installation are outside the local budget.
