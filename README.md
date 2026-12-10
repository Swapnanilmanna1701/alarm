# Simple Alarm Clock

A Python terminal app that sets one alarm, prints a message, plays a short sound, and requests a desktop notification, then exits. No web UI, database, or extra Python packages.

## Install and start

1. Install Python 3 if it is not already installed.
2. Download `alarm.py` and `alarm.wav` into the same folder. Keep them together so the sound can play.
3. Open a terminal in that folder and run a command below.

There is no separate activation step, package installation, or account to create.

### macOS or Linux

```bash
# Try an alarm after 10 seconds
python3 alarm.py --in 10

# Set an alarm for the next 07:30 in local time
python3 alarm.py --at 07:30

# Show help
python3 alarm.py --help
```

### Windows

```powershell
py alarm.py --in 10
py alarm.py --at 07:30
py alarm.py --help
```

If your installation uses `python` instead of `python3` or `py`, use that command instead.

## What happens

The app shows the alarm date and time, then waits. Keep the terminal open and the computer awake. Press **Ctrl+C** to cancel.

When the alarm is due, the terminal displays:

```text
Alarm! Your alarm time has arrived.
```

It sends one terminal beep, plays the included two-second alarm sound once, then asks your operating system to show a desktop notification titled **Alarm Clock**. There is no phone notification.

### Alarm sound

Sound plays automatically; use the same commands as before. Keep `alarm.wav` next to `alarm.py`, turn up your speaker/headphone volume, and make sure your computer is not muted.

| System | Audio playback |
| --- | --- |
| macOS | Uses the built-in `afplay` command. |
| Windows | Uses Python's built-in `winsound` module. |
| Linux | Uses `paplay`, or `aplay` if `paplay` is not installed. On Debian/Ubuntu these are in `pulseaudio-utils` and `alsa-utils`, respectively. |

The sound stops by itself after two seconds. There is no repeating siren or extra activation step. If the sound file, player, or audio device is unavailable, the app prints a warning and continues with the terminal alert and desktop notification. External audio players have a ten-second timeout. The terminal beep also depends on your terminal settings.

### Desktop notification setup

| System | How it works | What you need |
| --- | --- | --- |
| macOS | Uses the built-in `osascript` command to request a notification. | Allow notifications for the sending app if macOS asks. Check notification settings if banners do not appear. |
| Linux | Uses `notify-send`. | A running graphical desktop with notifications enabled and `notify-send` installed. On Debian/Ubuntu, the package is `libnotify-bin`. |
| Windows | Uses built-in Windows PowerShell to show a notification balloon. | A signed-in desktop session with notifications enabled. The app stays open for about five extra seconds to let the notification appear. |

Run the same alarm commands as before; there is nothing new to activate. If the notification command is missing or fails, the app prints a short warning and still gives the terminal alert. Commands are limited to 15 seconds so a stuck notification tool cannot keep the app running indefinitely.

Focus/Do Not Disturb or notification permissions may hide a popup even when the command succeeds. Desktop notifications are not guaranteed in SSH sessions, containers, or computers without a graphical desktop.

## Input rules

- Choose exactly one option: `--at` or `--in`.
- `--at` needs a 24-hour time with two digits for each part: `07:30`, not `7:30`.
- A time that has passed, or matches the current minute, means tomorrow.
- `--in` needs a positive whole number of seconds: `10`, not `10s` or `0`.
- Invalid input shows an error and usage instructions.

## Run the tests

Download `test_alarm.py` alongside `alarm.py`, then run:

```bash
python3 -m unittest -v
```

On Windows, use `py -m unittest -v`.

Tests check input, scheduling, waiting, the alert, cancellation, the sound file, native audio/notification selection, and failures without real delays, audio playback, or popups. For a quick real demonstration, run `python3 alarm.py --in 3` and check the sound, terminal, and desktop.

## Design and limits

The [pre-coding plan](ALARM_CLOCK_PLAN.md) records the requirements and decisions made with AI before implementation. The app uses Python's built-in tools: `argparse` for commands, `datetime` for clock times, and `time` for waiting.

Clock-time alarms use the system clock. Delays use a monotonic clock, which measures elapsed time without being affected by changes to the system clock. The app sleeps for at most one second between checks.

This version has no snooze, saved alarms, repeats, background service, or custom sound option. It cannot wake a sleeping computer. System clock changes can affect `--at` alarms, and daylight-saving edge cases are not handled explicitly.

Exit codes: `0` after an alert, `2` for invalid input, and `130` for cancellation.

Native notification references: [Apple notifications](https://developer.apple.com/library/archive/documentation/LanguagesUtilities/Conceptual/MacAutomationScriptingGuide/DisplayNotifications.html), [Linux notify-send](https://manpages.debian.org/trixie/libnotify-bin/notify-send.1.en.html), and [Windows notification balloons](https://learn.microsoft.com/en-us/dotnet/api/system.windows.forms.notifyicon.showballoontip).

Audio references: [Python winsound](https://docs.python.org/3/library/winsound.html) and [Linux paplay](https://manpages.debian.org/trixie/pulseaudio-utils/paplay.1.en.html). The bundled `alarm.wav` is an original generated tone.
