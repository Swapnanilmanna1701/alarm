# Alarm Clock CLI: My 30-Minute Build Plan

## 1. How I understand the problem

I need to build an alarm clock in Python that runs in a terminal. A CLI is a program I control by typing commands. There must be no web UI, React, or database.

I have 30 minutes, so my goal is simple: let someone set one alarm, wait for it, and see a clear alert when it is due.

This document records the requirements, design, and implementation plan before coding. It describes intended behaviour, not a completed or tested application.

## 2. What I learned from reviewing both files

| File | My takeaway |
| --- | --- |
| `README.md` | One alarm, built-in Python tools, input checks, and a terminal alert are a good starting point. Snooze and extra options can wait. |
| `Alarm Clock CLI Requirements and Design.md` | This assumes five hours. Saved alarms, repeat schedules, file locks, seven modules, and different audio tools for each operating system are too much for this exercise. |

I will use the smaller approach. The assignment does not require saving or managing several alarms, so I will leave those out.

## 3. Requirements I will build

1. Set one alarm using a local time in `HH:MM` format, such as `07:30`.
2. Also allow a delay in whole seconds, so the app is easy to demonstrate and test.
3. Require exactly one of these options. Missing, conflicting, or invalid inputs show a helpful error.
4. Print when the alarm will ring, then keep the program running while it waits.
5. When due, print `Alarm!`, attempt one terminal beep, and exit.
6. Let the user cancel with `Ctrl+C` without showing a Python error traceback.
7. Provide usage instructions through `--help`.

### Simple rules

- Use the computer's local time and a 24-hour clock.
- Require exactly `HH:MM`: `07:30` is valid; `7:3`, `25:00`, and `hello` are invalid.
- If the requested time has already passed, or matches the current minute, use tomorrow.
- A delay must be a positive whole number of seconds. Reject `0`, negative numbers, and words.
- The terminal must stay open and the computer must stay awake for an on-time alert.
- The printed message is always the alert. Whether the beep is audible depends on terminal settings.

### Example commands

```bash
# Ring at the next 07:30 in local time
python alarm.py --at 07:30

# Ring after 10 seconds
python alarm.py --in 10

# Show instructions
python alarm.py --help
```

To simplify the original README's duration format, `--in` accepts seconds only: `10`, not `10s` or `10m`.

## 4. Simple design

I will use Python's built-in tools, with nothing extra to install:

| Tool | Purpose |
| --- | --- |
| `argparse` | Read command options and show usage errors. |
| `datetime` | Work out whether a clock-time alarm is today or tomorrow. |
| `time` | Wait briefly between checks and measure elapsed time. |
| `unittest` | Check the important behaviour automatically. |

Only three files are needed:

```text
alarm.py        The application
test_alarm.py   Small automated tests
README.md       How to run it and its limits
```

The program follows this flow:

```text
Read command → Check input → Calculate target → Wait → Alert → Exit
```

I will keep input checking and target-time calculation in small functions so I can test them separately.

For `--at`, I will compare the computer's current date and time with the target. For `--in`, I will use `time.monotonic()`: an elapsed-time clock that is unaffected by someone changing the system clock.

The waiting loop will sleep for at most one second between checks to avoid constantly using the CPU. Tests will use a fake clock and fake sleep, so they finish without real waiting. No threads, background service, or saved data are needed.

## 5. My 30-minute implementation plan

| Time | Work |
| --- | --- |
| 0–5 minutes | Use AI to review the brief, settle the scope, and write this plan. |
| 5–10 minutes | Add command parsing and input validation. |
| 10–20 minutes | Calculate the target, implement waiting, print the alert, and handle cancellation. |
| 20–27 minutes | Run automated checks and demonstrate a short alarm. Fix failures. |
| 27–30 minutes | Write usage examples and limitations. Add snooze only if everything else is finished. |

Optional snooze would let the user type `s` and press Enter to wait another five minutes, or `d` and Enter to dismiss. The core version simply alerts and exits.

## 6. How I will check it works

- **Input:** accept valid times and positive delays; reject bad values, missing options, and both options together.
- **Scheduling:** check a future time today, a past time tomorrow, the current minute, and a date rollover at midnight.
- **Waiting:** with a fake clock, check that it does not alert early and does alert when the target is reached.
- **Manual demo:** run `python alarm.py --in 3` and confirm the printed alert appears after about three seconds.
- **Cancellation:** press `Ctrl+C` while waiting and confirm a clean exit.

The core is done when these checks pass and another person can run the app using the README.

## 7. How AI helped before coding

AI reviewed both supplied documents against the exercise brief and helped reduce the scope from a five-hour design to this 30-minute plan. The main decisions are one alarm, no storage, built-in Python tools, and tests for input and time handling.

I should be able to explain each choice and verify any code AI produces. This document does not claim that code or tests have already been run.

## 8. What I am deliberately leaving out

Multiple alarms, saved alarms, daily repeats, custom sounds, labels, and background execution are outside this build. Snooze is optional.

This is a small interview demonstration, not a dependable wake-up service. It cannot wake a sleeping computer; clock changes can affect `--at` alarms, and daylight-saving edge cases are outside the scope.
