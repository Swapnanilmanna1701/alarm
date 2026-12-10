"""One-time or repeating alarms, in the terminal or background."""

import argparse
from datetime import datetime, timedelta
from html import escape
import os
from pathlib import Path
import re
import shutil
import subprocess
import sys
import time


def parse_time(value):
    if re.fullmatch(r"[0-9]{2}:[0-9]{2}", value):
        try:
            return datetime.strptime(value, "%H:%M").time()
        except ValueError:
            pass
    raise argparse.ArgumentTypeError("use HH:MM in 24-hour time, such as 07:30")


def parse_seconds(value):
    try:
        seconds = int(value)
        if seconds > 0:
            return seconds
    except ValueError:
        pass
    raise argparse.ArgumentTypeError("use a positive whole number of seconds, such as 10")


def next_alarm(alarm_time, now):
    target = datetime.combine(now.date(), alarm_time)
    if target <= now:
        target += timedelta(days=1)
    return target


def wait_for_alarm(seconds_left):
    remaining = seconds_left()
    while remaining > 0:
        time.sleep(min(1, remaining))
        remaining = seconds_left()


def play_sound():
    sound = Path(__file__).resolve().with_name("alarm.wav")
    try:
        if not sound.is_file():
            raise FileNotFoundError(sound)
        if sys.platform == "win32":
            import winsound

            winsound.PlaySound(str(sound), winsound.SND_FILENAME | winsound.SND_NODEFAULT)
            return
        if sys.platform == "darwin":
            player = "afplay"
        elif sys.platform.startswith("linux"):
            player = shutil.which("paplay") or shutil.which("aplay")
        else:
            player = None
        if not player:
            raise OSError("No audio player available")
        subprocess.run([player, str(sound)], check=True, timeout=10, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
    except (OSError, RuntimeError, subprocess.SubprocessError):
        print("Alarm sound unavailable; check speakers, alarm.wav, and audio setup in README.md.", file=sys.stderr)


def notify_desktop(message):
    if sys.platform == "darwin":
        command = ["osascript", "-e", 'display notification (system attribute "ALARM_CLOCK_MESSAGE") with title "Alarm Clock"']
    elif sys.platform.startswith("linux"):
        command = ["notify-send", "--", "Alarm Clock", escape(message)]
    elif sys.platform == "win32":
        command = ["powershell.exe", "-NoProfile", "-NonInteractive", "-Command", """
$ErrorActionPreference = 'Stop'
Add-Type -AssemblyName System.Windows.Forms, System.Drawing
$notification = New-Object System.Windows.Forms.NotifyIcon
try {
    $notification.Icon = [System.Drawing.SystemIcons]::Information
    $notification.Visible = $true
    $notification.ShowBalloonTip(5000, 'Alarm Clock', $env:ALARM_CLOCK_MESSAGE, [System.Windows.Forms.ToolTipIcon]::Info)
    # Keep the tray icon alive briefly so Windows can display the notification.
    Start-Sleep -Seconds 5
} finally {
    $notification.Dispose()
}
"""]
    else:
        print("Desktop notifications are not supported on this system; see the terminal alert.", file=sys.stderr)
        return

    try:
        # Pass user text as data so quotes and script syntax remain literal text.
        env = dict(os.environ, ALARM_CLOCK_MESSAGE=message)
        subprocess.run(command, env=env, check=True, timeout=15, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
    except (OSError, subprocess.SubprocessError):
        print("Desktop notification unavailable; see the terminal alert. Check notification setup in README.md.", file=sys.stderr)


def start_background(args):
    command = [sys.executable, str(Path(__file__).resolve()), "--foreground", f"--message={args.message}"]
    if args.at is not None:
        command += ["--at", args.at.strftime("%H:%M")]
    elif args.every is not None:
        command += ["--every", str(args.every)]
    else:
        command += ["--in", str(args.seconds)]

    if sys.platform == "win32":
        detach = {"creationflags": subprocess.DETACHED_PROCESS | subprocess.CREATE_NEW_PROCESS_GROUP}
    else:
        detach = {"start_new_session": True}
    log_path = Path("alarm.log").resolve()
    try:
        with log_path.open("a", encoding="utf-8") as log:
            process = subprocess.Popen(
                command, stdin=subprocess.DEVNULL, stdout=log, stderr=subprocess.STDOUT,
                env=dict(os.environ, PYTHONIOENCODING="utf-8"), **detach,
            )
    except OSError as error:
        print(f"Could not start background alarm: {error}", file=sys.stderr)
        return 1

    print(f"Background alarm started. Process ID: {process.pid}")
    print(f"Output is saved to: {log_path}")
    print("You can close this terminal. Keep your computer on, awake, and signed in.")
    if sys.platform == "win32":
        print(f'Check: tasklist /FI "PID eq {process.pid}"')
        print(f"Stop: taskkill /PID {process.pid} /T /F")
    else:
        print(f"Check: ps -p {process.pid} -o pid=,command=")
        print(f"Stop: kill -TERM -- -{process.pid}")
    return 0


def main(argv=None):
    parser = argparse.ArgumentParser(description="Set a one-time or repeating alarm in the terminal or background.")
    options = parser.add_mutually_exclusive_group(required=True)
    options.add_argument("--at", type=parse_time, metavar="HH:MM", help="next occurrence in local time")
    options.add_argument("--in", dest="seconds", type=parse_seconds, metavar="SECONDS", help="ring after this many seconds")
    options.add_argument("--every", type=parse_seconds, metavar="SECONDS", help="repeat at this interval until Ctrl+C")
    parser.add_argument("--message", default="Your alarm time has arrived.", metavar="TEXT", help="message to display when the alarm rings")
    modes = parser.add_mutually_exclusive_group()
    modes.add_argument("--background", action="store_true", help="run independently of the terminal; write output to alarm.log")
    modes.add_argument("--foreground", dest="background", action="store_false", help="run in this terminal (default)")
    parser.set_defaults(background=False)
    args = parser.parse_args(argv)
    if not args.message.strip():
        parser.error("--message cannot be empty")

    try:
        if args.at is not None:
            target = next_alarm(args.at, datetime.now())
            seconds_left = lambda: (target - datetime.now()).total_seconds()
        else:
            seconds = args.every or args.seconds
            target = datetime.now() + timedelta(seconds=seconds)
            deadline = time.monotonic() + seconds
            seconds_left = lambda: deadline - time.monotonic()

        if args.background:
            return start_background(args)

        print(f"Alarm set for {target:%Y-%m-%d %H:%M:%S} (local time).", flush=True)
        print("Keep your computer awake. To cancel in terminal mode, press Ctrl+C.", flush=True)
        if args.every is not None:
            print(f"Repeating every {args.every} seconds.", flush=True)
        while True:
            wait_for_alarm(seconds_left)
            print(f"\aAlarm! {args.message}", flush=True)
            play_sound()
            notify_desktop(args.message)
            if args.every is None:
                return 0

            now = time.monotonic()
            deadline += args.every
            # Skip missed intervals so slow audio or notifications never cause a burst of alarms.
            if deadline <= now:
                missed = int((now - deadline) // args.every) + 1
                deadline += missed * args.every
            target = datetime.now() + timedelta(seconds=deadline - now)
            print(f"Next alarm at {target:%Y-%m-%d %H:%M:%S} (local time).", flush=True)
    except OverflowError:
        parser.error("delay is too large; choose a shorter number of seconds")
    except KeyboardInterrupt:
        print("\nAlarm cancelled.")
        return 130


if __name__ == "__main__":
    raise SystemExit(main())
