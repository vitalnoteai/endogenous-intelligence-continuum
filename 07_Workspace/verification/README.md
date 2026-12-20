# Vector Cut interface verification

**19 December 2026** · [Interactive preview](../preview/index.html) · [Original](../reference/EIC-Reference.html) · [All comparison hashes](comparisons.csv)

**100 of 100 PNG pairs were byte-identical** in Chromium 145.0.7632.6 on Windows. This covers the offline interface at 24 viewport sizes. Results below are for the demonstration. See the [separate learning and live browser tests](../LEARNING.md) for the current implementation.

| Representative preview | Matched states | Pairs |
| --- | --- | ---: |
| [Desktop result, 1440 × 900](1440x900-result.png) | Prompt, navigation, context, all five Working stages, pause, Result, edited model, validation and export | 13 |
| [Tablet prompt, 1024 × 768](1024x768-prompt.png) | Same sequence with the drawer | 13 |
| [Phone pause, 390 × 844](390x844-paused.png) | Same sequence plus separate source and conversation views | 15 |
| [Narrow validation, 320 × 690](320x690-validation.png) | Same phone sequence | 15 |
| Widths 1101, 1100, 1099, 801, 800, 799 at 820 px high | Prompt, navigation, Working at model construction, pause and Result | 30 |
| Both sides of the 1680, 1230, 960, 420, 395, 374 and 362 px layout changes at 821 px high | Prompt | 14 |

Each page loaded offline in a fresh context at native zoom and device scale 1. The script waited for all three font faces and image decoding, used the same clock and inputs, and compared unmasked screenshots. CSS animations and transitions were settled for still captures. Separate computed-style checks covered normal and reduced-motion durations for controls, drawer, progress, spinner and toast. This does not measure every animation frame or establish rendering parity on other browser engines or physical devices.

## Interaction checks

- **Run lifecycle** passed keyboard search, Escape, Enter, automatic progression, pause, manual view selection, resume, reload to paused work, stop, return to the prompt, result and history restoration.
- **Controls** passed rotation by arrow key, zoom, exploded assembly and view reset. The 320 px touch test reached and activated all 14 ribbon controls, switched panes and opened and closed navigation. Audio used the browser's speech-unavailable fallback. Audible playback was not tested.
- **Inputs and exports** passed rejection of malformed input, a new 24-row profile, comparison of each exported hourly row and source reading, Markdown and model PNG checks.
- **Original defects** reproduced six failed CSV picker actions and four failed suggested commands with `id is not a function`. The reference test supplied data directly to the file input after recording the picker failures. In the preview, all ten actions worked through their controls. A separate check verified isolation of the two files' saved sessions.

The model, conversation and validation output agreed on each 24-hour check at 20% reserve and 90% efficiency.

| Input | Demand | Capacity | Available | Margin |
| --- | ---: | ---: | ---: | ---: |
| Sample, auto-size | 12.00 kWh | 18 kWh | 12.96 kWh | +0.96 kWh |
| Sample, changed capacity | 12.00 kWh | 15 kWh | 10.80 kWh | −1.20 kWh |
| Independently generated CSV, auto-size | 15.60 kWh | 24 kWh | 17.28 kWh | +1.68 kWh |

The extra CSV exercises the same calculator with different data. It provides no evidence of general intelligence or cross-domain transfer.

## Reproduce

From the repository root, use Python 3.10 or later with Playwright for Python and its Chromium build. The recorded run used Python 3.14 and Playwright 1.58.0. If needed, install them in a virtual environment using `python -m pip install playwright==1.58.0` and `python -m playwright install chromium`. Opening the preview itself needs only a browser.

```sh
python -B 07_Workspace/tests/visual.py
python -B 07_Workspace/tests/visual.py --exact
python -B 07_Workspace/tests/interactions.py
python -B 07_Workspace/tests/interactions.py 07_Workspace/reference/EIC-Reference.html --expect-source-defects
```

The [visual test](../tests/visual.py) writes both PNG sets and a CSV to a temporary directory printed on startup. Use `--out` to choose a location outside the release tree. Compare the two captures within each run, since platform rendering may change the hashes.

The first command reports visual changes for review. The second optionally audits this initial reproduction for exact assets, geometry, motion and screenshots. Use the mode appropriate to the work. When workflows change, adapt the scripted actions and compare equivalent states. The [interaction test](../tests/interactions.py) fails on unexpected exceptions. The last command specifically checks for the ten known failures in the unmodified handoff.
