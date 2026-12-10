# Simple Alarm Clock

A Python terminal app with one-time or repeating alarms. Each alert prints a message, plays a short sound, and requests a desktop notification. No web UI, database, or extra Python packages.

## Install and start

1. Install Python 3 if it is not already installed.
2. Download `alarm.py` and `alarm.wav` into the same folder. Keep them together so the sound can play.
3. Open a terminal in that folder and run a command below.

There is no separate activation step, package installation, or account to create.

## Complete command reference

Run the examples from the folder containing `alarm.py`. Choose one scheduling option and optionally add a message.

| Option | What it does | Example value |
| --- | --- | --- |
| `--at HH:MM` | Rings once at the next occurrence of a local clock time. Uses 24-hour format. | `--at 19:30` means 7:30 PM. |
| `--in SECONDS` | Rings once after a delay. | `--in 300` means after 5 minutes. |
| `--every SECONDS` | Rings repeatedly at an interval until you cancel. | `--every 300` means every 5 minutes. |
| `--message "TEXT"` | Sets the terminal and desktop notification message. Works with any scheduling option. | `--message "Drink water"` |
| `--help` or `-h` | Shows instructions and exits without setting an alarm. | `--help` |

Do not combine `--at`, `--in`, and `--every` in one command. Sound and desktop notifications are automatic; they have no separate command.

### macOS or Linux

```bash
# Check that Python is installed
python3 --version

# Ring once after 10 seconds
python3 alarm.py --in 10

# Ring once at 7:30 AM
python3 alarm.py --at 07:30

# Ring once at 7:30 PM
python3 alarm.py --at 19:30

# Ring once at midnight
python3 alarm.py --at 00:00

# Repeat every 5 minutes (300 seconds)
python3 alarm.py --every 300

# One-time delay with your own message
python3 alarm.py --in 10 --message "Time to drink water"

# Clock-time alarm with your own message
python3 alarm.py --at 07:30 --message "Wake up"

# Repeating alarm with your own message
python3 alarm.py --every 1800 --message "Take a short break"

# Show help (both forms do the same thing)
python3 alarm.py --help
python3 alarm.py -h

# Run all automated tests (requires test_alarm.py)
python3 -m unittest -v
```

### Windows

```powershell
# Check that Python is installed
py --version

# Ring once after 10 seconds
py alarm.py --in 10

# Ring once at 7:30 AM
py alarm.py --at 07:30

# Ring once at 7:30 PM
py alarm.py --at 19:30

# Ring once at midnight
py alarm.py --at 00:00

# Repeat every 5 minutes (300 seconds)
py alarm.py --every 300

# One-time delay with your own message
py alarm.py --in 10 --message "Time to drink water"

# Clock-time alarm with your own message
py alarm.py --at 07:30 --message "Wake up"

# Repeating alarm with your own message
py alarm.py --every 1800 --message "Take a short break"

# Show help (both forms do the same thing)
py alarm.py --help
py alarm.py -h

# Run all automated tests (requires test_alarm.py)
py -m unittest -v
```

If your installation uses `python` instead of `python3` or `py`, use that command instead.

Run one alarm command at a time. A one-time alarm exits after its alert; a repeating alarm keeps running until cancelled.

### Stop or change an alarm

Press **Ctrl+C** in the terminal running the alarm. This is a keyboard shortcut, not a command to type. The app prints `Alarm cancelled.` and exits.

To change the time, interval, or message, cancel the current alarm and run a new command. Closing the terminal normally stops the app too. Reopening it does not restore the alarm.

### Duration examples

Both `--in` and `--every` use seconds:

| Duration | Seconds | Ring once | Repeat |
| --- | --- | --- | --- |
| 10 seconds | `10` | `--in 10` | `--every 10` |
| 1 minute | `60` | `--in 60` | `--every 60` |
| 5 minutes | `300` | `--in 300` | `--every 300` |
| 30 minutes | `1800` | `--in 1800` | `--every 1800` |
| 1 hour | `3600` | `--in 3600` | `--every 3600` |

These are command options: put them after `python3 alarm.py` (or `py alarm.py` on Windows).

## Your own message

Use `--message` followed by your text in quotes, as shown in the examples above. Each command can have a different message. The message appears in the terminal and desktop notification. A repeating alarm uses the same message for each repeat. Without `--message`, the default is `Your alarm time has arrived.` Empty messages are rejected.

## Repeating alarms

Use `--every` followed by the interval in seconds:

```bash
python3 alarm.py --every 300    # Every 5 minutes
python3 alarm.py --every 1800   # Every 30 minutes
python3 alarm.py --every 3600   # Every hour
```

The first alarm rings after the full interval. It keeps repeating until you press **Ctrl+C**. For example, starting `--every 300` at 10:00 rings at about 10:05, 10:10, and 10:15. `--in 300` rings just once and exits.

The interval is measured between scheduled ring times. If playing sound or sending notifications takes longer than the interval, missed repeats are skipped so alarms do not pile up. Keep the terminal open and the computer awake; repeats are not saved when the program closes.

## What happens

The app shows the alarm date and time, then waits. Keep the terminal open and the computer awake. Press **Ctrl+C** to cancel.

When the alarm is due, the terminal displays your message, or this default:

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

- Choose exactly one option: `--at`, `--in`, or `--every`.
- `--at` needs a 24-hour time with two digits for each part: `07:30`, not `7:30`.
- A time that has passed, or matches the current minute, means tomorrow.
- `--in` and `--every` need a positive whole number of seconds: `10`, not `10s` or `0`.
- Invalid input shows an error and usage instructions.
- `--message "Your text"` is optional and works with any of the three scheduling options.

## Run the tests

Download `test_alarm.py` alongside `alarm.py`, then run:

```bash
python3 -m unittest -v
```

On Windows, use `py -m unittest -v`.

Tests check input, custom messages, scheduling, waiting, repeat intervals, missed repeats, cancellation, the sound file, native audio/notification selection, and failures without real delays, audio playback, or popups. For a quick real demonstration, run `python3 alarm.py --in 3 --message "Test alarm"` and check the sound, terminal, and desktop.

## Design and limits

The [pre-coding plan](ALARM_CLOCK_PLAN.md) records the requirements and decisions made with AI before implementation. The app uses Python's built-in tools: `argparse` for commands, `datetime` for clock times, and `time` for waiting.

Clock-time alarms use the system clock. Delays use a monotonic clock, which measures elapsed time without being affected by changes to the system clock. The app sleeps for at most one second between checks.

This version has no snooze, saved alarms, daily schedules, background service, or custom sound option. It cannot wake a sleeping computer. System clock changes can affect `--at` alarms, and daylight-saving edge cases are not handled explicitly.

Exit codes: `0` after a one-time alert, `2` for invalid input, and `130` for cancellation.

Native notification references: [Apple notifications](https://developer.apple.com/library/archive/documentation/LanguagesUtilities/Conceptual/MacAutomationScriptingGuide/DisplayNotifications.html), [Linux notify-send](https://manpages.debian.org/trixie/libnotify-bin/notify-send.1.en.html), and [Windows notification balloons](https://learn.microsoft.com/en-us/dotnet/api/system.windows.forms.notifyicon.showballoontip).

Audio references: [Python winsound](https://docs.python.org/3/library/winsound.html) and [Linux paplay](https://manpages.debian.org/trixie/pulseaudio-utils/paplay.1.en.html). The bundled `alarm.wav` is an original generated tone.
