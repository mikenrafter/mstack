"""A resumed Boat home must finish its lazyfs switch before a job starts."""
import ast
import contextlib
import io
import json
import os
from pathlib import Path
import runpy
import subprocess
import sys
import tempfile
import unittest
from unittest.mock import Mock, patch

RUNNER = Path(__file__).resolve().parents[1] / "boat-run"
with patch.dict(os.environ):
    BOAT_RUN = runpy.run_path(str(RUNNER))


class ExecResultTest(unittest.TestCase):
    def test_progress_line_before_result_is_skipped(self):
        stdout = '{"type":"started","commandId":"cmd_1","pid":42}\n{"commandId":"cmd_1","exitCode":0,"stdout":"{\\"ready\\": true}\\n"}\n'
        self.assertEqual(BOAT_RUN["exec_result"](stdout)["exitCode"], 0)

    def test_attached_stream_assembles_stdout_and_exit(self):
        stdout = ('{"processId":1,"stderrOffset":0,"stdoutOffset":0,"type":"attached"}\n'
                  '{"data":"{\\"ready\\": true}\\n","nextOffset":16,"type":"stdout"}\n'
                  '{"exitCode":0,"signal":null,"status":"exited","type":"exit"}\n')
        result = BOAT_RUN["exec_result"](stdout)
        self.assertEqual(result["exitCode"], 0)
        self.assertEqual(json.loads(result["stdout"]), {"ready": True})

    def test_attached_stream_without_exit_is_not_success(self):
        result = BOAT_RUN["exec_result"]('{"type":"attached"}\n{"data":"x","type":"stdout"}\n')
        self.assertTrue(result["timedOut"])

    def test_single_result_line(self):
        self.assertEqual(BOAT_RUN["exec_result"]('{"exitCode":3}')["exitCode"], 3)

    def test_no_json_is_an_error(self):
        with self.assertRaises(ValueError):
            BOAT_RUN["exec_result"]("resuming sandbox...\n")

    def test_probe_output_with_a_leading_line_still_reads_the_verdict(self):
        gate = BOAT_RUN["wait_for_home"]
        remote = Mock(return_value='welcome\n{"ready": true}\n')
        with patch.dict(gate.__globals__, remote=remote):
            gate("sandbox")


class HomeReadyTest(unittest.TestCase):
    def probe(self, sources, timeout=5, times=(0,)):
        output = io.StringIO()
        probes = [subprocess.CompletedProcess([], 0, source, "") for source in sources]
        with patch.object(sys, "argv", ["wait-home", str(timeout)]), \
             patch("subprocess.run", side_effect=probes) as run, \
             patch("time.monotonic", side_effect=times), \
             patch("time.sleep") as sleep, contextlib.redirect_stdout(output):
            exec(BOAT_RUN["WAIT_FOR_HOME"], {})
        return json.loads(output.getvalue()), run, sleep

    def test_ext4_is_ready_without_sleep(self):
        result, run, sleep = self.probe(["/dev/vda ext4\n"])
        self.assertNotIn("infrastructure_error", result)
        self.assertIn("--target", run.call_args.args[0])
        self.assertEqual(run.call_args.args[0][-1], "/home/user")
        sleep.assert_not_called()

    def test_waits_until_lazyfs_retires(self):
        result, run, sleep = self.probe(
            ["ascii-lazyfs fuse.ascii-lazyfs\n", "ascii-lazyfs fuse.ascii-lazyfs\n", "/dev/vda ext4\n"],
            times=(0, 0, 2),
        )
        self.assertNotIn("infrastructure_error", result)
        self.assertEqual(run.call_count, 3)
        self.assertEqual(sleep.call_count, 2)

    def test_timeout_is_an_infrastructure_error(self):
        result, run, sleep = self.probe(["ascii-lazyfs fuse.ascii-lazyfs\n"] * 2,
                                        timeout=3, times=(0, 0, 3))
        self.assertIn("ascii-lazyfs", result["infrastructure_error"])
        self.assertIn("3", result["infrastructure_error"])
        self.assertEqual(run.call_count, 2)
        sleep.assert_called_once_with(2)

    def test_failed_or_empty_probe_is_not_ready(self):
        for completed in (subprocess.CompletedProcess([], 1, "", "probe failed"),
                          subprocess.CompletedProcess([], 0, "", "")):
            with self.subTest(completed=completed), patch("subprocess.run", return_value=completed), \
                 patch.object(sys, "argv", ["wait-home", "5"]), \
                 contextlib.redirect_stdout(io.StringIO()) as output:
                exec(BOAT_RUN["WAIT_FOR_HOME"], {})
                self.assertIn("infrastructure_error", json.loads(output.getvalue()))

    def test_missing_or_stalled_findmnt_is_not_ready(self):
        for error in (FileNotFoundError("findmnt"), subprocess.TimeoutExpired("findmnt", 10)):
            with self.subTest(error=error), patch("subprocess.run", side_effect=error), \
                 patch.object(sys, "argv", ["wait-home", "5"]), \
                 contextlib.redirect_stdout(io.StringIO()) as output:
                exec(BOAT_RUN["WAIT_FOR_HOME"], {})
                self.assertIn("infrastructure_error", json.loads(output.getvalue()))

    def test_local_gate_forwards_default_and_override(self):
        gate = BOAT_RUN["wait_for_home"]
        for value, expected in ((None, 1200), ("42", 42), ("0.5", 0.5)):
            with self.subTest(value=value), patch.dict(os.environ, {}, clear=True):
                if value is not None:
                    os.environ["BOAT_RUN_LAZYFS_TIMEOUT_S"] = value
                remote = Mock(return_value=json.dumps({"ready": True}))
                with patch.dict(gate.__globals__, remote=remote):
                    gate("sandbox")
                self.assertEqual(float(remote.call_args.args[2]), expected)
                self.assertGreater(remote.call_args.kwargs["timeout"], expected)

    def test_local_gate_rejects_invalid_timeout_before_remote(self):
        gate = BOAT_RUN["wait_for_home"]
        for value in ("0", "-1", "nan", "inf", "bad"):
            remote = Mock()
            with self.subTest(value=value), patch.dict(os.environ, BOAT_RUN_LAZYFS_TIMEOUT_S=value), \
                 patch.dict(gate.__globals__, remote=remote), self.assertRaises(BOAT_RUN["InfrastructureError"]):
                gate("sandbox")
            remote.assert_not_called()

    def test_remote_errors_are_infrastructure_errors(self):
        gate = BOAT_RUN["wait_for_home"]
        for response in ({"infrastructure_error": "still lazyfs"}, {}):
            with self.subTest(response=response), patch.dict(gate.__globals__, remote=Mock(return_value=json.dumps(response))), \
                 self.assertRaises(BOAT_RUN["InfrastructureError"]):
                gate("sandbox")
        with patch.dict(gate.__globals__, remote=Mock(side_effect=RuntimeError("transport failed"))), \
             self.assertRaises(BOAT_RUN["InfrastructureError"]):
            gate("sandbox")

    def test_entrypoint_reports_infrastructure_exit_two(self):
        entrypoint = ast.parse(RUNNER.read_text()).body[-1]
        namespace = dict(BOAT_RUN, __name__="__main__", active_sandbox=None,
                         main=Mock(side_effect=BOAT_RUN["InfrastructureError"]("still lazyfs")))
        with contextlib.redirect_stdout(io.StringIO()) as output, \
             contextlib.redirect_stderr(io.StringIO()), self.assertRaises(SystemExit) as stopped:
            exec(compile(ast.Module(body=[entrypoint], type_ignores=[]), str(RUNNER), "exec"), namespace)
        self.assertEqual(stopped.exception.code, 2)
        self.assertIn("RESULT: INFRASTRUCTURE_ERROR (exit 2)", output.getvalue())
        self.assertNotIn("RESULT: FAIL", output.getvalue())

    def test_main_does_not_sync_or_launch_when_home_is_not_ready(self):
        main = BOAT_RUN["main"]
        probe_error = BOAT_RUN["InfrastructureError"]("still lazyfs")
        boat = Mock(side_effect=[subprocess.CompletedProcess([], 0, '{"state":"ready"}', ""),
                                 subprocess.CompletedProcess([], 0, "", "")])
        with tempfile.TemporaryDirectory() as temp, \
             patch.object(sys, "argv", [str(RUNNER), "--sandbox", "sandbox", "--shell", "", temp, "--", "true"]), \
             patch.dict(os.environ, BOAT_RUN_LOGS=temp), \
             patch("subprocess.check_output", return_value=b"branch"), \
             patch.dict(main.__globals__, boat=boat, wait_for_home=Mock(side_effect=probe_error), remote=Mock(), upload=Mock()):
            with self.assertRaises(BOAT_RUN["InfrastructureError"]):
                main()
            main.__globals__["remote"].assert_not_called()
            main.__globals__["upload"].assert_not_called()
            self.assertEqual([call.args[0] for call in boat.call_args_list], ["info", "extend"])


if __name__ == "__main__":
    unittest.main()
