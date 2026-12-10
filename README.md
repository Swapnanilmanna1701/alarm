# Simple Alarm Clock

A small Python command-line app. Set an alarm, choose a message, and run it in your terminal or in the background. When it is due, the app prints your message, attempts to play a short sound, and requests a desktop notification.

There is no web UI, React, database, account, or extra Python package to install.

## 1. Files you need

| File | Purpose | Needed to run? |
| --- | --- | --- |
| `alarm.py` | The whole application. | Yes. |
| `alarm.wav` | The included two-second alarm sound. Keep it beside `alarm.py`. | Needed for audio-file playback; other alerts can still work without it. |
| `README.md` | Setup, commands, and troubleshooting. | No. |
| `ALARM_CLOCK_PLAN.md` | Requirements, design decisions, architecture, and diagrams. | No. |
| `.gitignore` | Keeps generated logs and local files out of new Git commits. | No. |

See [Requirements, design, and diagrams](ALARM_CLOCK_PLAN.md) for how the app works internally.

## 2. Install and try it

1. Install Python 3 if it is not installed already.
2. Download this project, or at least `alarm.py` and `alarm.wav` into the same folder.
3. Open a terminal in that folder.
4. Run one of the examples below.

On macOS or Linux:

```bash
# Check Python
python3 --version

# Try an alarm after three seconds
python3 alarm.py --in 3 --message "Test alarm"
```

On Windows, open PowerShell:

```powershell
# Check Python
py --version

# Try an alarm after three seconds
py alarm.py --in 3 --message "Test alarm"
```

If your installation uses `python` instead of `python3` or `py`, use that command instead. No virtual-environment activation or `pip install` step is required. Linux may need the operating-system audio and notification tools described below.

Run commands from the project folder, or give the full path to `alarm.py`. The app finds `alarm.wav` next to the script, even when started from another folder.

## 3. Every supported option

| Option | Meaning | Example |
| --- | --- | --- |
| `--at HH:MM` | Ring once at a local clock time, in 24-hour format. | `--at 19:30` means 7:30 PM. |
| `--in SECONDS` | Ring once after a delay. | `--in 300` means after five minutes. |
| `--every SECONDS` | Repeat at an interval until stopped. | `--every 300` means every five minutes. |
| `--message "TEXT"` | Choose the text for the terminal and desktop notification. | `--message "Drink water"` |
| `--foreground` | Run in this terminal. This is the default. | `--in 300 --foreground` |
| `--background` | Run separately so the terminal can close. | `--in 300 --background` |
| `--help` or `-h` | Show instructions and exit. | `--help` |

Choose exactly one of `--at`, `--in`, and `--every`. Choose at most one of `--foreground` and `--background`. A message is optional and works with every schedule and mode.

Sound and notifications happen automatically. There is no `--sound`, `--stop`, `--status`, snooze, or saved-alarm command.

## 4. Command examples

Run each example separately. Each command starts a new alarm; it does not replace an existing one.

### macOS or Linux

```bash
# Ring once after 10 seconds
python3 alarm.py --in 10

# Ring once at 7:30 AM
python3 alarm.py --at 07:30

# Ring once at 7:30 PM
python3 alarm.py --at 19:30

# Ring once at midnight
python3 alarm.py --at 00:00

# Repeat every five minutes
python3 alarm.py --every 300

# Custom message with a delay
python3 alarm.py --in 10 --message "Drink water"

# Custom message at a clock time
python3 alarm.py --at 07:30 --message "Wake up"

# Custom message on every repeat
python3 alarm.py --every 1800 --message "Take a break"

# Explicit terminal mode
python3 alarm.py --in 10 --foreground

# One-time background alarm
python3 alarm.py --in 300 --message "Drink water" --background

# Clock-time background alarm
python3 alarm.py --at 07:30 --message "Wake up" --background

# Repeating background alarm
python3 alarm.py --every 300 --message "Drink water" --background

# Help: both commands do the same thing
python3 alarm.py --help
python3 alarm.py -h
```

### Windows PowerShell

```powershell
# Ring once after 10 seconds
py alarm.py --in 10

# Ring once at 7:30 AM, 7:30 PM, or midnight
py alarm.py --at 07:30
py alarm.py --at 19:30
py alarm.py --at 00:00

# Repeat every five minutes
py alarm.py --every 300

# Custom messages for each schedule type
py alarm.py --in 10 --message "Drink water"
py alarm.py --at 07:30 --message "Wake up"
py alarm.py --every 1800 --message "Take a break"

# Explicit terminal mode
py alarm.py --in 10 --foreground

# Background examples for each schedule type
py alarm.py --in 300 --message "Drink water" --background
py alarm.py --at 07:30 --message "Wake up" --background
py alarm.py --every 300 --message "Drink water" --background

# Help
py alarm.py --help
py alarm.py -h
```

## 5. Time, intervals, and messages

### Clock times

The app uses your computer's **local timezone** and the **24-hour time format**. These are different things: the timezone tells it which local clock to use; the format tells it how to read your input.

| Input | Meaning |
| --- | --- |
| `07:30` | 7:30 AM. |
| `19:30` | 7:30 PM. |
| `00:00` | Midnight. |

If the requested time has passed, or matches the current minute, it schedules tomorrow. `--at` rings once; it is not a daily schedule. There is no AM/PM input, date option, or timezone selector.

### Durations

Both `--in` and `--every` accept positive whole seconds.

| Duration | Seconds | Once | Repeatedly |
| --- | --- | --- | --- |
| 10 seconds | `10` | `--in 10` | `--every 10` |
| 1 minute | `60` | `--in 60` | `--every 60` |
| 5 minutes | `300` | `--in 300` | `--every 300` |
| 30 minutes | `1800` | `--in 1800` | `--every 1800` |
| 1 hour | `3600` | `--in 3600` | `--every 3600` |

A repeating alarm first rings after the full interval. Starting `--every 300` at 10:00 schedules approximately 10:05, 10:10, and 10:15. The sound plays once at each ring; it is not a continuous siren.

If sound or notification delivery takes longer than the interval, the app skips missed repeats and waits for the next future scheduled time. This avoids a burst of late alarms. Very short intervals may therefore ring less often than requested.

**Background mode does not automatically mean repeating.** Use `--every ... --background` for a repeating background alarm. `--in ... --background` still rings only once.

### Messages

Put messages containing spaces in quotes: `--message "Take a break"`. Every separate alarm command can have its own message. A repeating alarm uses the same message on every repeat.

Without `--message`, the default is `Your alarm time has arrived.` Empty or all-whitespace messages are rejected. To change a running alarm's message, stop it and start a new command.

## 6. Foreground and background modes

| Behaviour | Foreground: default or `--foreground` | Background: `--background` |
| --- | --- | --- |
| Where it runs | In your current terminal session. | In a separate process. |
| Can you close the terminal? | Normally no: closing it stops the app. | Yes. |
| Where messages and errors appear | In the terminal. | In `alarm.log`. |
| How to stop | Press **Ctrl+C**. | Run the printed operating-system stop command. |
| Does it survive a reboot? | No. | No. |

Background launch prints a **process ID**, also called a **PID**: the number the operating system uses to identify that running process. It also prints the full log path and the exact check and stop commands. Save these details.

The launcher returns to the prompt while the worker waits. Scheduling begins when the new worker starts. The worker uses the same alarm code; this mode does not install a service or an operating-system scheduled task.

### Switch modes or change an alarm

Stop the existing alarm, then start it again with the other mode, time, interval, or message. This starts a new alarm; it does not move or resume the existing process. Delays start counting again.

Starting a foreground alarm does not stop a background alarm. Reopening a terminal does not restore a stopped alarm. Keep your computer **on, awake, and signed in** for either mode.

## 7. Stop or check an alarm

### Foreground

Press **Ctrl+C** in the terminal running the alarm. Do not type the words `Ctrl+C`. The app prints `Alarm cancelled.` and exits. This also stops a repeating foreground alarm.

### Background on macOS or Linux

Use the commands printed at launch. In this example, replace `12345` with your actual PID:

```bash
# Check that this is still your alarm process
ps -p 12345 -o pid=,command=

# Stop the background alarm and its audio/notification child processes
kill -TERM -- -12345
```

Keep the minus sign before the PID in the stop command. It targets the separate process group created for that alarm. Check the command line before stopping it: it should point to your `alarm.py`. The worker may show `--foreground` because it uses the normal waiting loop inside its already-detached process.

### Background on Windows PowerShell

```powershell
# Check the process; replace 12345 with your PID
tasklist /FI "PID eq 12345"

# Confirm the command line belongs to your alarm
Get-CimInstance Win32_Process -Filter "ProcessId = 12345" | Select-Object ProcessId, CommandLine

# Stop the alarm and its child processes
taskkill /PID 12345 /T /F
```

The operating system may reuse a PID after an alarm exits, so check before stopping it. If no such process exists, that alarm may already have finished.

**Typing `stop` or running `python3 alarm.py --stop` will not stop an alarm.** Neither command has been implemented. Background alarms are stopped using their printed PID-based commands, which can be run from another terminal.

## 8. Background logs

`alarm.log` is created in the folder where you run the background command, which may differ from the folder containing `alarm.py`. The launcher prints its absolute path.

Read it from that folder:

```bash
# macOS or Linux
cat alarm.log
```

```powershell
# Windows PowerShell
Get-Content .\alarm.log
```

Each launch appends to the file. Background alarms started in the same folder share it, so messages can be mixed. The log has no automatic size limit or rotation. It contains output and errors, not saved schedules, and cannot restore alarms after a restart.

In background mode the terminal bell character is written to the log; it is not an audible terminal alert. Sound-file playback and desktop notifications are the user-facing alerts in this mode. If both fail, the message is still recorded in the log.

## 9. Sound and desktop notifications

When due, the app performs these steps in order:

1. Prints `Alarm!` and your message, with a terminal bell character.
2. Attempts to play the included two-second `alarm.wav` once.
3. Requests a desktop notification titled **Alarm Clock**, containing your message.
4. Exits for a one-time alarm, or schedules the next repeat.

| System | Sound | Desktop notification |
| --- | --- | --- |
| macOS | Built-in `afplay`. | Built-in `osascript`. |
| Windows | Python's built-in `winsound`. | Windows PowerShell and a notification balloon. |
| Linux | `paplay`, or `aplay` when `paplay` is not installed. | `notify-send`. |

On Debian/Ubuntu, the relevant packages are `pulseaudio-utils` for `paplay`, `alsa-utils` for `aplay`, and `libnotify-bin` for `notify-send`. Other distributions may use different package names.

Keep `alarm.wav` beside `alarm.py`, check your output device, and unmute the speakers or headphones. Enable notifications for the sending application and check Focus/Do Not Disturb settings. There is no custom-sound option or volume control in the app.

A failed audio or notification command produces a warning and does not remove the printed/logged alarm message. External audio commands have a ten-second timeout; notification commands have a fifteen-second timeout. Windows notifications keep their helper alive for about five seconds. A popup can be hidden by system settings even when its command succeeds.

Notifications and sound are not guaranteed on a server, in a container, over SSH, or after signing out of the desktop. There are no phone notifications, email alerts, or web UI.

## 10. Invalid input and troubleshooting

| Problem | Meaning or action |
| --- | --- |
| `python3` or `py` is not found | Install Python, or use the Python command available on your system. |
| Python cannot find `alarm.py` | Open the project folder in the terminal or give the full script path. |
| No scheduling option | Supply one of `--at`, `--in`, or `--every`. |
| `--at 7:30`, `--at 25:00`, or `--at 07:30PM` | Use exactly `HH:MM` in 24-hour format, for example `07:30`. |
| `--in 0`, `--every -5`, `--in 1.5`, or `--in 10m` | Use a positive whole number of seconds. |
| Two scheduling options, or both mode options | Pick one schedule and one mode. |
| `--message ""` | Supply a non-empty message or omit the option. |
| `Could not start background alarm` | Read the error; check write access to the current folder and availability of the Python executable. |
| `Alarm sound unavailable` | Check `alarm.wav`, your audio device, and the audio tool for your system. |
| `Desktop notification unavailable` | Check the notification tool and desktop session; read the log in background mode. |
| A background alarm rings only once | Use `--every`, not `--in` or `--at`, to loop. |
| Alarm is silent after closing the terminal | Make sure it was started with `--background`; check `alarm.log`, sound, and notification settings. |
| Alarm did not ring while the computer slept | The app cannot wake a sleeping computer. |

## 11. Validation and test status

The current repository contains **no automated test files**. Earlier test files were removed; the README does not assume they are still included.

If tests are restored or new `test_*.py` files are added, run:

```bash
python3 -m unittest -v
```

On Windows:

```powershell
py -m unittest -v
```

`Ran 0 tests` followed by `OK` does not mean the app was tested.

For a manual check, run the three-second example first. Then try a repeating alarm with an interval long enough for sound and notifications to finish, cancel it, and try a background alarm after closing its launching terminal. Verify the actual sound, notification, and log on your own machine.

Earlier development checks confirmed that a background worker on this Mac wrote its alarm after the launching terminal closed. Real speaker playback and desktop popups could not be verified in the execution environment. Windows and Linux integration paths were checked with mocks, not physical machines.

## 12. Files to keep in Git

Commit the application and documentation: `alarm.py`, `alarm.wav`, `README.md`, `ALARM_CLOCK_PLAN.md`, and `.gitignore`. Include maintained test files if you add them.

Do not commit these generated files:

| Path | Why it stays local |
| --- | --- |
| `__pycache__/` | Python recreates compiled cache files automatically. |
| `.switchboard/` | Local coding-session coordination data; the alarm does not need it. |
| `alarm.log` | Runtime output, including your alarm messages. |

These paths are already in `.gitignore`. Ignoring a path does not untrack an older committed copy. If `__pycache__/` is still tracked in another checkout, remove it from tracking while keeping it on disk:

```bash
git rm -r --cached -- __pycache__
```

That command is only needed for an already-tracked directory. Commit the resulting removal as part of normal Git work.

## 13. Limits and exit codes

The app runs one schedule per process. You can start more than one process, but there is no shared alarm list, saved schedule store, or command to stop all alarms.

It has no snooze, daily/weekday calendar schedules, automatic startup, restart after reboot, or continuous ringing. Background mode survives terminal closure, not power loss or computer sleep. Clock changes can affect `--at`; daylight-saving edge cases are not handled explicitly. Timing is best effort and depends on the operating system.

| Exit code | Meaning |
| --- | --- |
| `0` | One-time alarm completed, help displayed, or background worker was launched. |
| `1` | Background startup failed. |
| `2` | Invalid command or input. |
| `130` | Ctrl+C cancellation. |

A successful background launch does not confirm later sound or notification delivery. Stopping it with an operating-system command uses the operating system's termination behaviour, not the Ctrl+C exit path.

## 14. Design references

The [design and architecture document](ALARM_CLOCK_PLAN.md) explains the actual functions, process flow, and choices. Its original 30-minute core plan is kept separate from features added later.

Platform references: [Python subprocess](https://docs.python.org/3/library/subprocess.html), [Python winsound](https://docs.python.org/3/library/winsound.html), [Apple notifications](https://developer.apple.com/library/archive/documentation/LanguagesUtilities/Conceptual/MacAutomationScriptingGuide/DisplayNotifications.html), [Linux paplay](https://manpages.debian.org/trixie/pulseaudio-utils/paplay.1.en.html), [Linux notify-send](https://manpages.debian.org/trixie/libnotify-bin/notify-send.1.en.html), and [Windows notification balloons](https://learn.microsoft.com/en-us/dotnet/api/system.windows.forms.notifyicon.showballoontip).
