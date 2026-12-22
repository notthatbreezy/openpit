# OpenPit

Build a DCS cockpit one instrument at a time. OpenPit draws an A-10C II horizontal situation indicator (HSI) and the control display unit (CDU) text in a browser. Try the panel with simulated data, then compare it with a live DCS-BIOS feed on the same PC.

[Build plan and estimates](docs/roadmap.md) · [Hardware and checkout](docs/hardware.md) · [GitHub milestones](https://github.com/notthatbreezy/openpit/milestones) · [First live run](https://github.com/notthatbreezy/openpit/issues/1)

![OpenPit demo showing the compass, course pointer, heading bug and ten-row CDU](docs/panel.png)

## Try the demo

From the repository root, with Python 3.11 or newer and a recent desktop browser, run

```sh
python -m openpit
```

Open [the panel](http://127.0.0.1:8765/). Use `py` or `python3` if that is your Python launcher. No packages, build step, simulator or internet connection are required. Press Ctrl+C in the terminal to stop.

* **Panel** shows both instruments. Pause the turn or move the heading slider, then adjust the course and heading bug. The sample CDU page and needle motion are synthetic.
* **[HSI](http://127.0.0.1:8765/?view=hsi)** and **[CDU](http://127.0.0.1:8765/?view=cdu)** give each instrument a separate view. Drag it over the panel opening and adjust Size. Position and scale are saved per instrument in that browser for the current port.
* Use the fullscreen button, then press **H** to hide or restore setup controls. Double-click also restores them. Demo and lost-signal indicators stay visible. For exact physical placement, calibrate after entering fullscreen.

## Try live data on the DCS PC

Install [DCS-Skunkworks DCS-BIOS](https://github.com/DCS-Skunkworks/dcs-bios) and check that its local TCP server is enabled. Stop the demo first or choose a different HTTP port.

```sh
python -m openpit --live
```

Load an A-10C II or A-10C mission and open [the panel](http://127.0.0.1:8765/). The server reads the aircraft definitions from the installed DCS-BIOS JSON, so gauge addresses can vary across releases. The default map is `~/Saved Games/DCS/Scripts/DCS-BIOS/doc/json/A-10C.json`. For a custom install, pass the matching file.

```sh
python -m openpit --live --mapping "path/to/A-10C.json" --bios-port 7778 --port 8765
```

Both connections use IPv4 loopback. OpenPit reads DCS-BIOS TCP and serves the bundled dashboard and a read-only JSON snapshot at `/state`. It sends no aircraft commands and makes no edits to DCS. A disconnected feed reconnects automatically. Stale or incompatible data blanks the display instead of falling back to the demo.

### Validation status

This is an experimental simulator display. The tests cover synthetic TCP traffic, including fragmented writes and disconnects. Live HSI angle conventions, flag polarity and CDU character coverage still need confirmation against a running cockpit. See the [in-sim checks](docs/bench.md).

The HSI shows heading, selected course, heading bug, deviation and bearing pointer 1. The cyan pointer and amber bug are drawn over the compass rose. The CDU repeats up to ten rows of 24 characters. Physical inputs, MFCD video capture, a second PC and exact gauge replicas are outside this first build.

## Development

For a physical build, run `python -m openpit.checkout` with the installed A-10C.json. This creates a local CSV for bench, simulator and installed tests. See the [parts list and test methods](docs/hardware.md) and [acceptance record](docs/record.md).

```sh
python -m unittest discover -v
```

- `openpit/bios.py` handles [DCS-BIOS frames](https://github.com/DCS-Skunkworks/dcs-bios/blob/main/Scripts/DCS-BIOS/doc/developerguide.adoc) and aircraft-specific decoding.
- `openpit/__main__.py` runs the loopback server and reconnecting reader.
- `openpit/web/` contains the SVG instrument, CDU and browser-side demo.
- `tests/` uses synthetic data and temporary local ports.

Contributions are welcome. Include repeatable checks and the DCS-BIOS version for interface changes. Please keep purchased CAD, game assets, credentials, private flight recordings and machine-specific paths out of contributions.

## License

[MIT](LICENSE). Independent simulation project. DCS World and DCS-BIOS are separate projects and are not bundled.
