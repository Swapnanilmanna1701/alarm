"""One alarm, one terminal, no extra packages."""

import argparse
from datetime import datetime, timedelta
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


def notify_desktop():
    if sys.platform == "darwin":
        command = ["osascript", "-e", 'display notification "Your alarm time has arrived." with title "Alarm Clock"']
    elif sys.platform.startswith("linux"):
        command = ["notify-send", "Alarm Clock", "Your alarm time has arrived."]
    elif sys.platform == "win32":
        command = ["powershell.exe", "-NoProfile", "-NonInteractive", "-Command", """
$ErrorActionPreference = 'Stop'
Add-Type -AssemblyName System.Windows.Forms, System.Drawing
$notification = New-Object System.Windows.Forms.NotifyIcon
try {
    $notification.Icon = [System.Drawing.SystemIcons]::Information
    $notification.Visible = $true
    $notification.ShowBalloonTip(5000, 'Alarm Clock', 'Your alarm time has arrived.', [System.Windows.Forms.ToolTipIcon]::Info)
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
        subprocess.run(command, check=True, timeout=15, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
    except (OSError, subprocess.SubprocessError):
        print("Desktop notification unavailable; see the terminal alert. Check notification setup in README.md.", file=sys.stderr)


def main(argv=None):
    parser = argparse.ArgumentParser(description="Set one alarm. Keep this terminal open.")
    options = parser.add_mutually_exclusive_group(required=True)
    options.add_argument("--at", type=parse_time, metavar="HH:MM", help="next occurrence in local time")
    options.add_argument("--in", dest="seconds", type=parse_seconds, metavar="SECONDS", help="ring after this many seconds")
    args = parser.parse_args(argv)

    try:
        if args.at is not None:
            target = next_alarm(args.at, datetime.now())
            seconds_left = lambda: (target - datetime.now()).total_seconds()
        else:
            target = datetime.now() + timedelta(seconds=args.seconds)
            deadline = time.monotonic() + args.seconds
            seconds_left = lambda: deadline - time.monotonic()

        print(f"Alarm set for {target:%Y-%m-%d %H:%M:%S} (local time).", flush=True)
        print("Keep this terminal open and your computer awake. Press Ctrl+C to cancel.", flush=True)
        wait_for_alarm(seconds_left)
        print("\aAlarm! Your alarm time has arrived.", flush=True)
        play_sound()
        notify_desktop()
        return 0
    except OverflowError:
        parser.error("delay is too large; choose a shorter number of seconds")
    except KeyboardInterrupt:
        print("\nAlarm cancelled.")
        return 130


if __name__ == "__main__":
    raise SystemExit(main())
