import argparse
from contextlib import redirect_stderr, redirect_stdout
from datetime import datetime, time
import io
from pathlib import Path
import subprocess
import unittest
import wave
from unittest.mock import Mock, call, patch

import alarm


class AlarmTests(unittest.TestCase):
    def test_time_input(self):
        self.assertEqual(alarm.parse_time("07:30"), time(7, 30))
        self.assertEqual(alarm.parse_time("00:00"), time(0, 0))
        self.assertEqual(alarm.parse_time("23:59"), time(23, 59))
        for value in ("25:00", "12:60", "7:3", "7:30", "hello", "07:30 "):
            with self.subTest(value=value), self.assertRaises(argparse.ArgumentTypeError):
                alarm.parse_time(value)

    def test_delay_input(self):
        self.assertEqual(alarm.parse_seconds("10"), 10)
        for value in ("0", "-1", "1.5", "10s", "hello"):
            with self.subTest(value=value), self.assertRaises(argparse.ArgumentTypeError):
                alarm.parse_seconds(value)

    def test_today_tomorrow_and_date_rollover(self):
        cases = [
            ("2026-12-10T06:00:00", "07:30", "2026-12-10T07:30:00"),
            ("2026-12-10T08:00:00", "07:30", "2026-12-11T07:30:00"),
            ("2026-12-10T07:30:00", "07:30", "2026-12-11T07:30:00"),
            ("2026-12-10T07:30:45", "07:30", "2026-12-11T07:30:00"),
            ("2026-12-31T23:50:00", "00:05", "2027-01-01T00:05:00"),
        ]
        for now, requested, expected in cases:
            with self.subTest(now=now):
                target = alarm.next_alarm(alarm.parse_time(requested), datetime.fromisoformat(now))
                self.assertEqual(target, datetime.fromisoformat(expected))

    def test_wait_checks_until_due_and_sleeps_at_most_one_second(self):
        remaining = Mock(side_effect=[2.5, 1.5, 0.5, 0])
        with patch("alarm.time.sleep") as sleep:
            alarm.wait_for_alarm(remaining)
        self.assertEqual(sleep.call_args_list, [call(1), call(1), call(0.5)])
        self.assertEqual(remaining.call_count, 4)

    def test_overdue_alarm_does_not_sleep(self):
        with patch("alarm.time.sleep") as sleep:
            alarm.wait_for_alarm(lambda: -2)
        sleep.assert_not_called()

    def test_relative_alarm_prints_message_and_bell(self):
        output = io.StringIO()
        with redirect_stdout(output), patch("alarm.time.monotonic", side_effect=[100, 100, 101]), patch("alarm.time.sleep") as sleep, patch("alarm.notify_desktop") as notify, patch("alarm.play_sound") as sound:
            self.assertEqual(alarm.main(["--in", "1"]), 0)
        sleep.assert_called_once_with(1)
        notify.assert_called_once_with("Your alarm time has arrived.")
        sound.assert_called_once_with()
        self.assertIn("Alarm set for", output.getvalue())
        self.assertIn("\aAlarm!", output.getvalue())

    def test_cli_rejects_missing_conflicting_and_invalid_options(self):
        cases = [[], ["--at", "07:30", "--in", "10"], ["--at", "25:00"], ["--in", "0"], ["--in", "9" * 100]]
        cases += [["--every", value] for value in ("0", "-1", "1.5", "hello", "9" * 100)]
        cases += [["--every", "5", "--in", "10"], ["--every", "5", "--at", "07:30"]]
        cases += [["--in", "1", "--message", value] for value in ("", "   ", "\n")]
        cases += [["--in", "1", "--message"]]
        for args in cases:
            with self.subTest(args=args), redirect_stderr(io.StringIO()), self.assertRaises(SystemExit) as error:
                alarm.main(args)
            self.assertEqual(error.exception.code, 2)

    def test_cancel_exits_without_ringing(self):
        output = io.StringIO()
        with redirect_stdout(output), patch("alarm.time.sleep", side_effect=KeyboardInterrupt), patch("alarm.notify_desktop") as notify, patch("alarm.play_sound") as sound:
            self.assertEqual(alarm.main(["--in", "10"]), 130)
        notify.assert_not_called()
        sound.assert_not_called()
        self.assertIn("Alarm cancelled.", output.getvalue())
        self.assertNotIn("\a", output.getvalue())

    def test_repeating_alarm_keeps_interval_skips_missed_rings_and_cancels(self):
        for alert_duration, expected in ((2, [5, 10]), (12, [5, 20])):
            elapsed = 0
            rings = []

            def sleep(seconds):
                nonlocal elapsed
                if len(rings) == 2:
                    raise KeyboardInterrupt
                elapsed += seconds

            def sound():
                nonlocal elapsed
                rings.append(elapsed)
                elapsed += alert_duration

            output = io.StringIO()
            with self.subTest(alert_duration=alert_duration), redirect_stdout(output), patch("alarm.time.monotonic", side_effect=lambda: elapsed), patch("alarm.time.sleep", side_effect=sleep), patch("alarm.play_sound", side_effect=sound), patch("alarm.notify_desktop") as notify:
                self.assertEqual(alarm.main(["--every", "5", "--message", "Drink water!"]), 130)
            self.assertEqual(rings, expected)
            self.assertEqual(notify.call_args_list, [call("Drink water!"), call("Drink water!")])
            self.assertEqual(output.getvalue().count("Alarm! Drink water!"), 2)
            self.assertIn("Repeating every 5 seconds.", output.getvalue())
            self.assertIn("Alarm cancelled.", output.getvalue())

    def test_notification_uses_native_command_on_each_platform(self):
        for platform, executable in (("darwin", "osascript"), ("linux", "notify-send"), ("win32", "powershell.exe")):
            with self.subTest(platform=platform), patch("alarm.sys.platform", platform), patch("alarm.subprocess.run") as run:
                alarm.notify_desktop("Your alarm time has arrived.")
                run.assert_called_once()
                command = run.call_args.args[0]
                self.assertEqual(command[0], executable)
                self.assertIn("Alarm Clock", " ".join(command))
                self.assertEqual(run.call_args.kwargs["env"]["ALARM_CLOCK_MESSAGE"], "Your alarm time has arrived.")
                self.assertTrue(run.call_args.kwargs["check"])
                self.assertEqual(run.call_args.kwargs["timeout"], 15)
                self.assertFalse(run.call_args.kwargs.get("shell", False))

    def test_custom_message_in_terminal_and_notification(self):
        message = 'Take a "tea" break — चाय ☕'
        for schedule in (["--in", "1"], ["--at", "07:30"]):
            output = io.StringIO()
            with self.subTest(schedule=schedule), redirect_stdout(output), patch("alarm.wait_for_alarm"), patch("alarm.play_sound"), patch("alarm.notify_desktop") as notify:
                self.assertEqual(alarm.main(schedule + ["--message", message]), 0)
            self.assertIn(f"\aAlarm! {message}", output.getvalue())
            notify.assert_called_once_with(message)

    def test_notification_message_is_data_not_script_or_markup(self):
        message = '''Tea "time"; ' $(do-not-run) <b>break</b> & ☕'''
        for platform in ("darwin", "linux", "win32"):
            with self.subTest(platform=platform), patch("alarm.sys.platform", platform), patch("alarm.subprocess.run") as run:
                alarm.notify_desktop(message)
                command = run.call_args.args[0]
                self.assertEqual(run.call_args.kwargs["env"]["ALARM_CLOCK_MESSAGE"], message)
                if platform == "linux":
                    self.assertEqual(command[-1], "Tea &quot;time&quot;; &#x27; $(do-not-run) &lt;b&gt;break&lt;/b&gt; &amp; ☕")
                else:
                    self.assertNotIn(message, " ".join(command))
                    self.assertIn("ALARM_CLOCK_MESSAGE", " ".join(command))
                self.assertFalse(run.call_args.kwargs.get("shell", False))

    def test_notification_failure_preserves_terminal_alarm(self):
        failures = [FileNotFoundError(), subprocess.CalledProcessError(1, "notify-send"), subprocess.TimeoutExpired("notify-send", 15)]
        for failure in failures:
            output, errors = io.StringIO(), io.StringIO()
            with self.subTest(failure=type(failure).__name__), redirect_stdout(output), redirect_stderr(errors), patch("alarm.sys.platform", "linux"), patch("alarm.wait_for_alarm"), patch("alarm.subprocess.run", side_effect=failure), patch("alarm.play_sound"):
                self.assertEqual(alarm.main(["--in", "1"]), 0)
            self.assertIn("\aAlarm!", output.getvalue())
            self.assertIn("Desktop notification unavailable", errors.getvalue())

    def test_unsupported_platform_keeps_terminal_fallback(self):
        errors = io.StringIO()
        with redirect_stderr(errors), patch("alarm.sys.platform", "unknown"), patch("alarm.subprocess.run") as run:
            alarm.notify_desktop("Your alarm time has arrived.")
        run.assert_not_called()
        self.assertIn("not supported", errors.getvalue())

    def test_bundled_sound_is_short_audible_pcm(self):
        with wave.open(str(Path(alarm.__file__).with_name("alarm.wav")), "rb") as sound:
            self.assertEqual(sound.getnchannels(), 1)
            self.assertEqual(sound.getsampwidth(), 2)
            self.assertEqual(sound.getcomptype(), "NONE")
            duration = sound.getnframes() / sound.getframerate()
            self.assertGreater(duration, 0)
            self.assertLessEqual(duration, 3)
            self.assertTrue(any(sound.readframes(sound.getnframes())))

    def test_sound_uses_native_player_and_absolute_file_path(self):
        for platform, paplay, executable in (("darwin", None, "afplay"), ("linux", "/usr/bin/paplay", "/usr/bin/paplay"), ("linux", None, "/usr/bin/aplay")):
            with self.subTest(platform=platform, player=executable), patch("alarm.sys.platform", platform), patch("alarm.shutil.which", side_effect=lambda name: paplay if name == "paplay" else "/usr/bin/aplay"), patch("alarm.subprocess.run") as run:
                alarm.play_sound()
                run.assert_called_once()
                command = run.call_args.args[0]
                self.assertEqual(command[0], executable)
                self.assertEqual(Path(command[1]), Path(alarm.__file__).resolve().with_name("alarm.wav"))
                self.assertEqual(run.call_args.kwargs["timeout"], 10)
                self.assertTrue(run.call_args.kwargs["check"])
                self.assertFalse(run.call_args.kwargs.get("shell", False))

    def test_windows_sound(self):
        winsound = Mock(SND_FILENAME=1, SND_NODEFAULT=2)
        with patch("alarm.sys.platform", "win32"), patch.dict("sys.modules", {"winsound": winsound}):
            alarm.play_sound()
        winsound.PlaySound.assert_called_once_with(str(Path(alarm.__file__).resolve().with_name("alarm.wav")), 3)

    def test_audio_errors_preserve_alert_and_notification(self):
        failures = [FileNotFoundError(), subprocess.CalledProcessError(1, "afplay"), subprocess.TimeoutExpired("afplay", 10)]
        for failure in failures:
            output, errors = io.StringIO(), io.StringIO()
            with self.subTest(failure=type(failure).__name__), redirect_stdout(output), redirect_stderr(errors), patch("alarm.sys.platform", "darwin"), patch("alarm.wait_for_alarm"), patch("alarm.subprocess.run", side_effect=failure), patch("alarm.notify_desktop") as notify:
                self.assertEqual(alarm.main(["--in", "1"]), 0)
            self.assertIn("\aAlarm!", output.getvalue())
            self.assertIn("Alarm sound unavailable", errors.getvalue())
            notify.assert_called_once_with("Your alarm time has arrived.")

    def test_missing_sound_file_and_missing_linux_player(self):
        for file_exists in (True, False):
            errors = io.StringIO()
            with self.subTest(file_exists=file_exists), redirect_stderr(errors), patch("alarm.Path.is_file", return_value=file_exists), patch("alarm.sys.platform", "linux"), patch("alarm.shutil.which", return_value=None), patch("alarm.subprocess.run") as run:
                alarm.play_sound()
            run.assert_not_called()
            self.assertIn("Alarm sound unavailable", errors.getvalue())

    def test_windows_audio_failure_is_reported(self):
        winsound = Mock(SND_FILENAME=1, SND_NODEFAULT=2)
        winsound.PlaySound.side_effect = RuntimeError("No audio device")
        errors = io.StringIO()
        with redirect_stderr(errors), patch("alarm.sys.platform", "win32"), patch.dict("sys.modules", {"winsound": winsound}):
            alarm.play_sound()
        self.assertIn("Alarm sound unavailable", errors.getvalue())


if __name__ == "__main__":
    unittest.main()
