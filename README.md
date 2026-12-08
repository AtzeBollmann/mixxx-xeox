# Mixxx XEOX

XEOX is a Linux-oriented Mixxx 2.5.0 variant with an Xbox-compatible
gamepad-to-MIDI bridge and additional Mixxx fixes.

## IMPORTANT – FIRST START: MIDI BRIDGE REQUIRED!

**You MUST start the XEOX MIDI bridge BEFORE starting Mixxx!**

The bridge creates the virtual MIDI device **"XEOX Buttons"**.
Mixxx can only detect the XEOX controller after this virtual MIDI port exists.

**Always use the included launcher:**

`tools/mixxx-xeox.sh`

The launcher:
1. Starts the XEOX MIDI bridge.
2. Waits until the virtual MIDI port is ready.
3. Starts Mixxx.

**Do NOT start Mixxx directly before starting the bridge!**
Otherwise, "XEOX Buttons" will not appear in Mixxx controller settings.

Keep the bridge running while using Mixxx.

## Included changes

- XEOX deck display in the LateNight skin
- XEOX application icon
- Active-deck control through `[XEOX],active_deck`
- Browse table metadata fixes
- Library scanner dialog visibility fix
- FFmpeg negative seek-index protection

The three general Mixxx fixes are included in the main patch.

## Controller mapping

| Controller input | MIDI CC | Function |
|---|---:|---|
| Left stick horizontal | 20 | Crossfader |
| Right stick vertical | 21 | Line-Fader |
| Left trigger | 22 | Left trigger |
| Right trigger | 23 | Right trigger |

Buttons use MIDI notes 60–66.

## Build

1. Obtain the Mixxx 2.5.0 DFSG source matching this patch.
2. Extract the source archive.
3. From the extracted source directory, apply the patch:

   `patch -p1 < /path/to/mixxx-xeox-2.5.0.patch`

4. Copy `res/images/mixxx-xeox.png` from this repository into
   the source tree's `res/images/` directory.
5. Build Mixxx using the official Linux build instructions:
   https://github.com/mixxxdj/mixxx/wiki/Building-Mixxx

## MIDI bridge

The bridge requires Python 3, `evdev`, and `python-rtmidi`.
Install the dependencies using your distribution's package manager
or Python environment.

Start XEOX using `tools/mixxx-xeox.sh`.
The gamepad is selected automatically when exactly one matching
XEOX gamepad is found. `XEOX_INPUT_DEVICE` can override the device path.

The starter supports `MIXXX_BIN` to select a Mixxx executable and
`XEOX_SETTINGS_DIR` to select a separate settings directory.

## License and attribution

Mixxx is free software. Its original license and copyright notices
are included in `COPYING` and `LICENSE`.

This project is an independent community modification and is not
an official Mixxx release. Mixxx trademarks and upstream copyrights
remain with their respective owners.
