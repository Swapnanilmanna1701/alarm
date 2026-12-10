# Alarm Clock CLI: Requirements, Design, and Build Plan

Updated: 11 December 2026.

This document explains my decisions for the Senior Software Engineer exercise in simple language. It uses the supplied **Alarm Clock CLI Requirements and Design.md** as a reference, but describes what is actually implemented in `alarm.py` now.

The original exercise allowed 30 minutes. The initial scope was one terminal alarm. Sound, desktop notifications, repeating intervals, custom messages, and background mode were added through later requests. I am not claiming that every current feature was built within the original 30 minutes.

For all runnable commands, installation, and troubleshooting, see [README.md](README.md).

## 1. How I understand the problem

I need to build a Python CLI alarm clock. CLI means the user types commands in a terminal. The assignment requires Python, no web UI, no React, and no database. It also asks me to use AI to refine the requirements, design, and implementation plan before coding.

The core job is to accept a time, wait, and alert the user. The current version also lets the user repeat an alarm and choose whether the terminal needs to stay open.

I chose one small Python file and built-in Python tools. An operating-system popup is a notification, not a web or application interface.

## 2. What changed from the supplied design

The supplied document assumes five hours and proposes a larger alarm manager. Its requirements are useful ideas, but they are not all requirements of the interview exercise or features of this application.

| Supplied design | Current implementation | Reason |
| --- | --- | --- |
| Five-hour build plan. | A 30-minute core plan, followed by requested additions. | Match the actual exercise time budget. |
| Several alarms managed by one app. | One schedule per running Python process. | Avoid an alarm registry and management menu. |
| JSON storage, IDs, file locks, and recovery. | Schedule held in memory; background output appended to a text log. | No saved-alarm requirement or database is needed. |
| Seven Python modules. | Functions in `alarm.py`. | The app is still small enough to understand in one file. |
| `add`, `list`, `remove`, `run`, `enable`, and `disable` commands. | Options `--at`, `--in`, `--every`, `--message`, `--foreground`, and `--background`. | One command starts the chosen alarm directly. |
| Recurring weekdays and selected calendar days. | Repeat every positive number of seconds. | Implement the interval repetition the user requested. |
| Snooze, dismiss menu, and five-minute ringing timeout. | Two-second sound once per alert; Ctrl+C or an OS command stops the process. | No interactive ringing menu is implemented. |
| Generate audio at runtime and loop it. | Ship `alarm.wav` and play it once per ring. | A fixed short sound is simpler. |
| Report alarms more than ten minutes late as missed. | Skip elapsed repeat slots after an alert; no ten-minute grace or missed-alarm report. | Prevent repeated alerts from piling up without adding saved history. |
| Foreground only. | Foreground by default, with an optional detached background process. | Support the later request to close the terminal. |

The downloaded reference is not changed. This file is the updated design for this repository.

## 3. Requirements implemented now

| ID | Requirement | Actual behaviour |
| --- | --- | --- |
| F1 | Set a clock-time alarm. | `--at 07:30` schedules the next local 07:30, today or tomorrow. |
| F2 | Set a one-time delay. | `--in 300` rings after five minutes and exits. |
| F3 | Repeat at an interval. | `--every 300` keeps scheduling five-minute intervals until stopped. |
| F4 | Choose an alarm message. | `--message "Drink water"` supplies the terminal/log and notification text. |
| F5 | Provide visible and audible alerts. | Print text and a bell character, attempt the included WAV sound, then request a desktop notification. |
| F6 | Run in the terminal. | Default mode, also selected by `--foreground`; Ctrl+C cancels. |
| F7 | Run after terminal closure. | `--background` launches a separate Python process and prints its PID, log path, check command, and stop command. |
| F8 | Choose or change the mode. | Select the mode at startup. To change an existing alarm, stop it and start a new command. |
| F9 | Validate input. | Reject missing/conflicting schedule options, invalid times, non-positive delays, empty messages, and conflicting mode options. |
| F10 | Explain usage. | `--help` or `-h` prints the available options and exits. |
| F11 | Handle unavailable desktop tools. | Warn and retain the terminal/log message when audio or notification commands fail. |

**Not implemented:** a plain `stop` command, `--stop`, an in-app status/list command, saved alarms, snooze, selected weekdays, automatic startup, or recovery after reboot. A PID is an operating-system process number, not a saved alarm ID.

### Rules I chose

- Clock times use the computer's local timezone and exactly `HH:MM` in 24-hour format.
- A past time, or the current minute, means tomorrow.
- Delays and repeat intervals use positive whole seconds, without `s` or `m` suffixes.
- Each command supplies one schedule. A new command does not replace an existing process.
- The default message is `Your alarm time has arrived.`
- A repeat first rings after its full interval, and reuses the same message.
- The computer must remain on and awake. Desktop alerts also need a suitable signed-in desktop session.
- Sound and popup delivery are attempts; system settings and device availability determine the result.

## 4. Architecture diagram

An architecture diagram shows the main parts and how they connect. These boxes describe responsibilities in the existing code; they are not separate Python modules or services.

```mermaid
flowchart LR
    User["User types a command"] --> Main["main(): parse and validate options"]
    Main --> Mode{"Execution mode"}
    Mode -->|Foreground| Schedule["Scheduling inside main()"]
    Mode -->|Background| Launch["start_background()"]
    Launch --> Worker["Detached Python worker: same alarm.py"]
    Launch --> Info["Print PID, log path, and OS check/stop commands"]
    Worker --> Schedule
    Schedule --> Clock["next_alarm() or monotonic deadline"]
    Clock --> Wait["wait_for_alarm()"]
    Wait --> Text["Print alarm message"]
    Text --> Sound["play_sound()"]
    Sound --> Notify["notify_desktop(message)"]
    Wav["alarm.wav beside alarm.py"] --> Sound
    Sound --> AudioOS["Native audio player or winsound"]
    Notify --> NotifyOS["Native desktop notification tool"]
    Text --> Output{"Output destination"}
    Output -->|Foreground| Terminal["Current terminal"]
    Output -->|Background| Log["alarm.log in launch folder"]
```

Scheduling information lives in the process's memory. `alarm.wav` is an input asset. `alarm.log` is output, not a database or saved-alarm file. There is no application server, browser, HTTP API, or storage service.

## 5. How an alarm runs

This diagram describes the waiting loop once a foreground process or background worker is running. Background launch itself is shown separately in the next section.

```mermaid
flowchart TD
    Start["Read command"] --> Valid{"Input valid?"}
    Valid -->|No| Error["Show usage error; exit 2"]
    Valid -->|Yes| Type{"Schedule type"}
    Type -->|--at| Wall["Find next local date and time"]
    Type -->|--in or --every| Elapsed["Set monotonic deadline"]
    Wall --> Due{"Is the alarm due?"}
    Elapsed --> Due
    Due -->|No| Sleep["Sleep for at most one second"]
    Sleep --> Due
    Due -->|Yes| Print["Print message and bell character"]
    Print --> Play["Attempt two-second WAV playback"]
    Play --> Popup["Attempt desktop notification"]
    Popup --> Repeat{"Was --every selected?"}
    Repeat -->|No| Done["Exit 0"]
    Repeat -->|Yes| Advance["Advance deadline; skip elapsed repeat slots"]
    Advance --> Due
    Cancel["Ctrl+C in foreground"] -.-> Cancelled["Print cancellation; exit 130"]
```

The cancellation path applies while the program is running; it is not a separate menu. Background processes are stopped with operating-system commands instead.

Text comes first. Audio and notification failures are handled independently, so a failed sound does not prevent the notification attempt. These actions run sequentially. A slow desktop tool can delay the next repeat; missed repeat slots are skipped rather than replayed all at once.

## 6. Foreground and background process design

**Foreground:** the current Python process runs the waiting loop and writes to the terminal. No extra alarm worker is launched.

**Background:** the launcher starts the same script in a new process with its validated schedule and message. The worker receives `--foreground` internally so it runs the loop instead of spawning another worker. Its operating-system detachment is what lets it survive terminal closure.

```mermaid
sequenceDiagram
    actor User
    participant Terminal
    participant Launcher as alarm.py launcher
    participant Worker as Detached alarm.py worker
    participant Log as alarm.log
    participant Desktop as OS audio and notifications
    User->>Terminal: Run alarm with --background
    Terminal->>Launcher: Start Python
    Launcher->>Launcher: Validate options
    Launcher->>Log: Open append-only output stream
    Launcher->>Worker: Start detached process with the same schedule and message
    Launcher-->>Terminal: Print PID, log path, check and stop commands
    Note over Launcher: Launcher exits
    User->>Terminal: Close launching terminal
    Note over Worker: Worker keeps running independently
    Worker->>Worker: Wait until due
    Worker->>Log: Write message and any errors
    Worker->>Desktop: Attempt sound, then notification
    alt One-time alarm
        Note over Worker: Worker exits after alert attempts
    else Repeating alarm
        Worker->>Worker: Choose next future deadline and keep waiting
    end
```

| Detail | Implementation |
| --- | --- |
| Python executable | Use `sys.executable`, the Python interpreter already running the app. |
| Script path | Pass the absolute path of `alarm.py`. |
| macOS/Linux detachment | `subprocess.Popen(..., start_new_session=True)`. |
| Windows detachment | `DETACHED_PROCESS` and `CREATE_NEW_PROCESS_GROUP`. |
| Input | Redirect to `subprocess.DEVNULL`, so the worker does not read from the old terminal. |
| Output and errors | Redirect both to an append-only `alarm.log` stream; use UTF-8 output. |
| Log location | The directory from which the background command was launched. |
| Control | Print OS commands using the worker's PID. No PID registry is stored by the app. |
| Launch failure | Report the error and return exit code 1. |

Background mode is not a system service. It does not restart after a crash, sign-out, or reboot. A successful launch only confirms that the worker was started; later alert failures are recorded in the log.

Switching modes means stopping and restarting. A relative delay starts over. There is no live attach/detach command and no automatic replacement of an existing background process.

## 7. Actual functions and files

| Function in `alarm.py` | Responsibility |
| --- | --- |
| `parse_time(value)` | Validate strict `HH:MM` and return a Python time value. |
| `parse_seconds(value)` | Accept a positive whole number of seconds. |
| `next_alarm(alarm_time, now)` | Choose today's or tomorrow's clock-time target. |
| `wait_for_alarm(seconds_left)` | Sleep briefly and check the remaining time until due. |
| `play_sound()` | Find `alarm.wav`, use the native audio path, and report playback failures. |
| `notify_desktop(message)` | Request a native popup and report notification-command failures. |
| `start_background(args)` | Start the detached worker, redirect output, and print its control details. |
| `main(argv=None)` | Parse options, validate combinations, select the mode, run the alarm/repeat loop, and handle cancellation. |

| File | Role |
| --- | --- |
| `alarm.py` | Application logic. |
| `alarm.wav` | Original generated, two-second sound asset. |
| `README.md` | Instructions and complete command reference. |
| `ALARM_CLOCK_PLAN.md` | This design and planning document. |
| `.gitignore` | Excludes `alarm.log`, `__pycache__/`, and `.switchboard/`. |
| `alarm.log` | Generated background output; not committed. |

No automated test files are present in the current checkout. Earlier test files were removed. The diagrams do not imply an existing test module, storage layer, or alarm model class.

## 8. Timekeeping, repetition, and user text

For `--at`, I compare the computer's local date and time with the target. If the system clock changes, this can move the real moment at which the alarm becomes due.

For `--in` and `--every`, I use `time.monotonic()`. This measures elapsed time without being affected by a user changing the displayed clock. It does not make a sleeping computer run Python code, and sleep accounting can depend on the system.

The waiting function sleeps for at most one second between checks. This avoids a busy loop without claiming an exact real-time delivery guarantee.

After each repeated alert, the program advances its previous deadline by the interval. If that deadline is already elapsed, it skips enough intervals to choose a future deadline. For example, if alerts are scheduled at 5, 10, 15, and 20 seconds but the first alert finishes at 17 seconds, the next target is 20 seconds.

Custom messages are passed to subprocesses as data, not inserted into executable scripts. macOS and Windows notification scripts read the `ALARM_CLOCK_MESSAGE` environment variable. Linux receives a separate command argument with notification markup escaped. Subprocesses do not use a shell to interpret the message.

## 9. Platform integrations and failure handling

| Platform | Sound | Popup |
| --- | --- | --- |
| macOS | `afplay` with the bundled WAV file. | AppleScript through `osascript`. |
| Linux | `paplay`, falling back to `aplay` if `paplay` is not installed. | `notify-send`. |
| Windows | `winsound.PlaySound` with the WAV file. | PowerShell using `System.Windows.Forms.NotifyIcon`. |

External sound commands have a ten-second timeout. Notification commands have a fifteen-second timeout. Windows sound uses the built-in synchronous API, and its included sound is two seconds long. The Windows notification helper stays alive briefly so the balloon can be displayed.

Missing audio files, missing tools, and common playback/notification failures produce warnings. The text alert remains in the terminal or log. A successful command does not prove that a speaker was audible or that the OS displayed a banner.

In background mode, the bell character goes into the log. It cannot beep a closed terminal; the WAV player and desktop notification are separate alert mechanisms.

## 10. Edge cases and limits

| Situation | Current behaviour |
| --- | --- |
| `25:00`, `7:30`, or `hello` as a clock time. | Reject with the expected format. |
| The time is past or in the current minute. | Schedule tomorrow. |
| Set `00:05` at `23:50`. | Target the next day's 00:05. |
| Zero, negative, fractional, or excessively large delay. | Reject as invalid input or an unsupported delay. |
| Two schedule options, or both mode options. | Reject through `argparse`. |
| Empty custom message. | Reject. |
| Sound or notification fails. | Warn, retain text output, and continue the chosen schedule. |
| Alert handling lasts longer than a repeat interval. | Skip elapsed repeat slots and keep the next future one. |
| Terminal closes. | Foreground normally stops; detached background worker continues. |
| Computer sleeps or shuts down. | No reliable on-time alert; no wake or reboot recovery. |
| Alarm process is stopped. | Its schedule is lost; the log cannot restore it. |
| Several background alarms start from the same folder. | Separate processes, shared append-only log; no coordinated alarm list. |
| PID is reused after an alarm exits. | User must check the process before using an old stop command. |
| Daylight-saving transition. | No explicit ambiguity handling. |

Exit codes are `0` for normal completion/help/background launch, `1` for background startup failure, `2` for invalid input, and `130` for Ctrl+C. OS termination of a background process is a different path.

## 11. Original 30-minute core plan

This is the original time-boxed plan, kept as the record of the pre-coding approach. The later feature additions are listed separately below.

| Time | Core work |
| --- | --- |
| 0–5 minutes | Use AI to refine requirements, select the smallest useful scope, and write the plan. |
| 5–10 minutes | Add `--at`, `--in`, input validation, and help. |
| 10–20 minutes | Calculate the target, wait, print an alert, and handle Ctrl+C. |
| 20–27 minutes | Check scheduling and invalid input; demonstrate a short alarm. |
| 27–30 minutes | Finish the README and explain limitations. |

The initial plan mentioned snooze as a possible extra. It was never implemented and is not part of the current feature list.

### Later implementation sequence

1. Add native desktop notification attempts, keeping the printed alert.
2. Add the bundled sound and platform-specific playback.
3. Add `--every` with future-deadline scheduling and missed-slot skipping.
4. Add `--message` and pass user text safely to notification tools.
5. Add `--foreground` and `--background`, log redirection, and printed process-control commands.
6. Update commands, limitations, test status, and architecture documentation to match the repository.

## 12. Validation plan and evidence

Before presenting or changing the app, I would check:

| Area | What to check |
| --- | --- |
| Parsing | Valid/invalid times, positive intervals, empty messages, and mutually exclusive options. |
| Scheduling | Today, tomorrow, current minute, midnight, and year rollover. |
| Repetition | First ring after the interval, repeated messages, skipped slots after slow alerts, and cancellation. |
| Alert delivery | Message preserved, sound asset readable, correct platform command, and failures handled without losing the text alert. |
| Background launch | Correct arguments, detached session/process flags, redirected streams, and startup/log errors. |
| Background lifetime | Worker remains alive after launcher and terminal exit, then rings and can be stopped by its printed command. |
| Real devices | Audibility, popup visibility, desktop permissions, and stop behaviour on each supported OS. |

Earlier development checks used fake time and mocked native tools, and a Mac background worker was observed writing its alarm after its launching terminal closed. Actual speaker output and desktop popup display were not verified in this execution environment; Windows and Linux hardware behaviour remains unverified.

The current checkout no longer contains those test files. Running unittest with no test files is not evidence of correctness. Tests should be restored or added before claiming a current reproducible automated suite.

## 13. AI usage and design summary

AI helped review the supplied README and larger design, reduce the original scope for the 30-minute exercise, and write the first requirements/design plan before coding. Later requests led to the implemented additions described above and this updated document.

The supplied reference has its own earlier AI usage log. I do not treat its proposed storage, snooze, calendar repetition, research claims, or five-hour estimate as implemented facts about this repository.

My main choices are one schedule per process, small functions in one file, built-in Python modules, native OS tools for alerts, and no database. A foreground/background flag changes where the same waiting logic runs. More features should be added only when the user needs them.

The diagrams use Mermaid and render in viewers with Mermaid support, including GitHub. Other Markdown viewers may show the diagram source instead.
