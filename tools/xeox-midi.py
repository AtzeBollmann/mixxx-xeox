import glob
import os
import signal
import select
import sys

from evdev import InputDevice, ecodes
import rtmidi

def find_device():
    configured = os.environ.get("XEOX_INPUT_DEVICE")
    if configured:
        if not os.path.exists(configured):
            raise FileNotFoundError(f"XEOX-Eingabegerät nicht gefunden: {configured}")
        return InputDevice(configured)

    candidates = sorted(glob.glob("/dev/input/by-id/*XEOX*-event-joystick"))
    if not candidates:
        raise FileNotFoundError(
            "Kein XEOX-Controller gefunden. "
            "Setze XEOX_INPUT_DEVICE auf den Event-Gerätepfad."
        )
    if len(candidates) > 1:
        raise RuntimeError(
            "Mehrere XEOX-Controller gefunden. "
            "Bitte XEOX_INPUT_DEVICE ausdrücklich setzen: " + ", ".join(candidates)
        )
    return InputDevice(candidates[0])


device = find_device()
running = True

def stop_handler(signum, frame):
    global running
    running = False

signal.signal(signal.SIGTERM, stop_handler)
signal.signal(signal.SIGINT, stop_handler)

midi = rtmidi.MidiOut()
midi.open_virtual_port("XEOX Buttons")

buttons = {
    ecodes.BTN_START: (60, "START"),
    ecodes.BTN_SOUTH: (61, "A"),
    ecodes.BTN_EAST: (62, "B"),
    ecodes.BTN_TL: (63, "LT"),
    ecodes.BTN_TR: (64, "RT"),
    ecodes.BTN_THUMBL: (65, "L3"),
    ecodes.BTN_THUMBR: (66, "R3"),
}

axes = {
    ecodes.ABS_X: (20, "Crossfader", False),
    ecodes.ABS_RY: (21, "Line-Fader", True),
    ecodes.ABS_Z:  (22, "Linker Trigger", False),
    ecodes.ABS_RZ: (23, "Rechter Trigger", False),
}

last_values = {}

def scale_axis(code, value, invert=False):
    info = device.absinfo(code)
    value = max(info.min, min(info.max, value))
    scaled = round((value - info.min) * 127 / (info.max - info.min))
    if invert:
        scaled = 127 - scaled
    return max(0, min(127, scaled))

print("XEOX MIDI bereit – Tasten und Analogachsen aktiv")
print("Beenden mit Strg+C")

try:
    while running:
        ready, _, _ = select.select([device.fd], [], [], 0.25)
        if not ready:
            continue
        event = device.read_one()
        if event is None:
            continue
        if event.type == ecodes.EV_KEY and event.code in buttons:
            note, name = buttons[event.code]

            if event.value == 1:
                midi.send_message([0x90, note, 127])
                print(f"{name} -> Note {note} ON")
            elif event.value == 0:
                midi.send_message([0x80, note, 0])
                print(f"{name} -> Note {note} OFF")

        elif event.type == ecodes.EV_ABS and event.code in axes:
            cc, name, invert = axes[event.code]
            value = scale_axis(event.code, event.value, invert)

            if last_values.get(cc) != value:
                midi.send_message([0xB0, cc, value])
                last_values[cc] = value

except (KeyboardInterrupt, OSError) as exc:
    if isinstance(exc, OSError) and running:
        print(f"\nXEOX-Eingabefehler: {exc}", file=sys.stderr)

finally:
    device.close()
    midi.close_port()
    print("\nXEOX MIDI beendet.")
