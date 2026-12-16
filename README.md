# SUMMIT — Forerunner 255 watch face

A monochrome, retro-inspired Garmin Connect IQ watch face for the standard Forerunner 255 (260 × 260 MIP), with a local interactive layout editor.

## Features
- Large bold 24-hour clock, serif date and metrics, segmented battery indicator.
- Steps, Body Battery, recovery time and heart rate.
- Daily cumulative step timeline, with 15-minute samples and a goal marker.
- Shenzhen daily weather icon and minimum/maximum Celsius temperatures via Open-Meteo, using fixed city coordinates and the phone connection. Requests are attempted hourly by the background service; unavailable data is shown as a placeholder.
- Drag-and-drop HTML layout editor, pixel coordinates, typography controls, undo/redo and JSON import/export.

## Build and install (Windows)
1. Install Garmin Connect IQ SDK, Java, and Python with Pillow 6.x (e.g. Python 3.7).
2. Run `python scripts/generate_fonts.py` to generate local bitmap assets from your installed Arial Black and Georgia Bold fonts. These generated assets are deliberately excluded from the public repository pending redistribution permission.
3. Configure the SDK through SDK Manager. Generate a private developer signing key as required by Connect IQ; the build script can generate one with Git for Windows OpenSSL.
4. Run `powershell -NoProfile -ExecutionPolicy Bypass -File scripts/build.ps1` from the project root.
5. Copy `bin/SummitTimeline.prg` to the watch's `GARMIN/Apps` folder over USB, disconnect and select SUMMIT.

The scripts include optional machine-specific fallback paths; configure Java with `-JavaExe` where necessary. Never publish signing keys.

## Layout editor
Open `designer/index.html` in a modern browser. Adjust the preview and export JSON. Applying that layout to the watch currently requires editing the Monkey C drawing code and rebuilding; the editor is not an automatic compiler. Browser preview fonts and device bitmaps may differ.

## Data and validation
Weather retrieval and initial step sampling have been observed on a real FR255. The V5 build compiled successfully. Continuous all-day background sampling, power consumption and every weather condition remain to be verified. The timeline does not reconstruct steps before installation or invent samples across gaps longer than 30 minutes. Weather requires phone connectivity and API availability. No personal fitness records are included in this repository.

## Development notes
The original timeline unit tests and rendering tests are included; the historical test results predate V5 and are not a guarantee of current firmware behavior. The style_v2–v5 scripts are historical migrations, not commands to run sequentially on the current version.

## Attribution and licensing
Independent personal project, not affiliated with Garmin. Weather data: Open-Meteo (https://open-meteo.com/). No source-code license has been selected yet. Installed system fonts remain subject to their respective licenses.
