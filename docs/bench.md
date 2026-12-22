# First A-10C II bench check

Use this for [M1-A](https://github.com/notthatbreezy/openpit/issues/1). Start a copy of the [run record](record.md) and keep unresolved findings open for [M1-B](https://github.com/notthatbreezy/openpit/issues/2).

Start with a powered aircraft on the ground and an unpaused mission. Use the same PC for the browser and DCS. Use a second monitor or a windowed view for comparison. The live dashboard is read-only.

| Check | What to compare |
| --- | --- |
| Connection | The badge should change from No DCS link or Waiting to DCS-BIOS after an aircraft update. |
| Compass | Compare the heading under the top index with the cockpit HSI. Check a second heading after a turn. |
| Selected heading | Move the cockpit heading knob clockwise by 30°. Confirm direction and readout. |
| Selected course | Rotate the course through north. The pointer should cross 359° to 000° in the same direction as the cockpit. |
| Bearing and deviation | With a valid TACAN selected, compare pointer 1 and the side of the deviation bar. Change heading while keeping the course setting fixed. |
| CDU | Change pages and type into the scratchpad. Compare the top and bottom rows, space padding, arrows and degree symbols. |
| Lost updates | If updates stop for two seconds the displayed values should clear. Resume or reconnect and check that they return. |
| Aircraft change | Switch to a different module. A-10C values should disappear. |

If a result differs, record the instrument name and the displayed and expected values at two distinct headings. Use the local `/state` endpoint to distinguish an input mismatch from a drawing error. Redact mission-specific information before sharing anything.

## Troubleshooting

**No DCS link** means the TCP connection to DCS-BIOS is down. Check that DCS is running in a mission, DCS-BIOS is loaded and its configured TCP port matches `--bios-port`.

**Waiting** or **Syncing** means the reader is connected but still needs aircraft metadata or heading updates. A paused mission may stop updates.

**Stale data** means the stream stopped producing complete frames. **Server offline** means the browser cannot reach OpenPit itself.

The demo uses its own browser animation. Reload after changing a running server between demo and live mode.
