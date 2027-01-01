"""Offline tests for bin/practice-watch."""
import hashlib
import importlib.machinery
import importlib.util
import io
import json
import os
from pathlib import Path
import subprocess
import tempfile
from types import SimpleNamespace
import unittest
from unittest.mock import patch
from urllib.parse import unquote

SCRIPT = Path(__file__).resolve().parent.parent / "practice-watch"
loader = importlib.machinery.SourceFileLoader("practice_watch", str(SCRIPT))
spec = importlib.util.spec_from_loader("practice_watch", loader)
watch = importlib.util.module_from_spec(spec)
loader.exec_module(watch)

ATOM = b"""<feed xmlns="http://www.w3.org/2005/Atom"><entry><id>yt:video:abc</id>
<title>Video</title><link rel="related" href="https://example.com/related"/>
<link rel="alternate" href="https://www.youtube.com/watch?v=abc"/>
<published>2026-11-18T17:01:17+00:00</published></entry></feed>"""
RSS = b"""<rss><channel><item><guid>p1</guid><title>Post</title>
<link>https://example.com/p1</link><pubDate>Tue, 18 Nov 2026 09:00:00 -0800</pubDate>
</item></channel></rss>"""


class ParseFeed(unittest.TestCase):
    def test_atom_prefers_the_alternate_link(self):
        # WHY: an Element with no children is falsy, so `find(alternate) or
        # find(link)` fell through to the first link of any rel.
        [item] = watch.parse_feed(ATOM)
        self.assertEqual(item["url"], "https://www.youtube.com/watch?v=abc")

    def test_rss_dates_become_comparable_utc(self):
        # WHY: the age filter compares strings; RFC 822 dates never compared
        # correctly against the ISO cutoff before normalisation.
        [item] = watch.parse_feed(RSS)
        self.assertEqual(item["published"], "2026-11-18T17:00:00Z")
        self.assertLess("2026-11-04T00:00:00Z", item["published"])

    def test_unparseable_date_is_empty_not_an_error(self):
        self.assertEqual(watch.iso_utc("sometime last week"), "")


class BranchDates(unittest.TestCase):
    cutoff = "2026-12-11T00:00:00Z"

    def test_reference_repositories_are_quiet_and_keep_the_newest_branch(self):
        fixture = json.loads((SCRIPT.parent / "tests/fixtures/practice-watch/branch-dates.json").read_text())
        for repo, record in fixture["repos"].items():
            with self.subTest(repo=repo):
                dates = {row["branch"]: row["newest"] for row in record["rows"]}

                def api(endpoint):
                    if "/branches?" in endpoint:
                        return [{"name": name} for name in dates]
                    branch = unquote(endpoint.split("/commits/", 1)[1])
                    return {"commit": {"committer": {"date": dates[branch]}}}

                with patch.object(watch, "gh_json", side_effect=api) as calls:
                    result = watch.poll_branch_dates(repo, self.cutoff)
                self.assertEqual(result["outcome"], "quiet")
                self.assertEqual(result["newest"], record["newest"])
                self.assertEqual(result["branches"], record["branches"])
                self.assertTrue(result["complete"])
                self.assertIn(f"quiet: no branch changed since {self.cutoff}", result["reason"])
                self.assertIn(record["newest"]["branch"], result["reason"])
                self.assertIn(record["newest"]["newest"], result["reason"])
                self.assertEqual(calls.call_count, record["branches"] + 1)

    def test_pagination_uses_committer_dates_and_encodes_branch_names(self):
        names = [f"old-{n}" for n in range(100)]
        def api(endpoint):
            if "/branches?" in endpoint:
                return [{"name": name} for name in
                        (names if endpoint.endswith("&page=1") else ["feature/a #?"])]
            date = self.cutoff if endpoint.endswith("feature%2Fa%20%23%3F") else "2026-01-01T00:00:00Z"
            return {"commit": {"author": {"date": "2025-01-01T00:00:00Z"},
                               "committer": {"date": date}}}
        with patch.object(watch, "gh_json", side_effect=api) as calls:
            result = watch.poll_branch_dates("owner/repo", self.cutoff)
        self.assertEqual(result["outcome"], "changed")
        self.assertEqual(result["newest"]["branch"], "feature/a #?")
        self.assertEqual(result["branches"], 101)
        self.assertTrue(result["complete"])
        self.assertIn(f"changed on branch feature/a #? at {self.cutoff}", result["reason"])
        self.assertIn("repos/owner/repo/branches?per_page=100&page=2",
                      [call.args[0] for call in calls.call_args_list])

    def test_cap_does_not_claim_quiet_for_unchecked_branches(self):
        def api(endpoint):
            if "/branches?" in endpoint:
                return [{"name": "a"}, {"name": "b"}] if endpoint.endswith("&page=1") else [{"name": "c"}]
            return {"commit": {"committer": {"date": "2026-01-01T00:00:00Z"}}}
        with patch.object(watch, "BRANCH_LIMIT", 2), patch.object(watch, "gh_json", side_effect=api) as calls:
            result = watch.poll_branch_dates("owner/repo", self.cutoff)
        self.assertEqual(result["outcome"], "limited")
        self.assertFalse(result["complete"])
        self.assertEqual(result["branches"], 2)
        self.assertEqual(result["branch_limit"], 2)
        self.assertIn("cap 2", result["reason"])
        self.assertNotIn("quiet:", result["reason"])
        self.assertEqual(calls.call_count, 4)


    def test_recent_branch_proves_change_even_when_the_cap_limits_coverage(self):
        with patch.object(watch, "BRANCH_LIMIT", 1), patch.object(watch, "gh_json", side_effect=[
            [{"name": "feature/a"}], [{"name": "not-checked"}],
            {"commit": {"committer": {"date": self.cutoff}}},
        ]) as calls:
            result = watch.poll_branch_dates("owner/repo", self.cutoff)
        self.assertEqual(result["outcome"], "changed")
        self.assertFalse(result["complete"])
        self.assertIn("additional branches not checked", result["reason"])
        self.assertIn("cap 1", result["reason"])
        self.assertEqual(calls.call_count, 3)

    def test_exact_cap_can_still_prove_quiet_and_recent_branch_can_prove_change(self):
        for recent in (False, True):
            with self.subTest(recent=recent):
                def api(endpoint):
                    if "/branches?" in endpoint:
                        return [{"name": "a"}, {"name": "b"}] if endpoint.endswith("&page=1") else []
                    date = self.cutoff if recent else "2026-01-01T00:00:00Z"
                    return {"commit": {"committer": {"date": date}}}
                with patch.object(watch, "BRANCH_LIMIT", 2), patch.object(watch, "gh_json", side_effect=api):
                    result = watch.poll_branch_dates("owner/repo", self.cutoff)
                self.assertTrue(result["complete"])
                self.assertEqual(result["outcome"], "changed" if recent else "quiet")

    def test_empty_repository_and_invalid_commit_response(self):
        with patch.object(watch, "gh_json", return_value=[]):
            result = watch.poll_branch_dates("owner/empty", self.cutoff)
        self.assertEqual(result["outcome"], "quiet")
        self.assertIsNone(result["newest"])
        with patch.object(watch, "gh_json", side_effect=[
            [{"name": "main"}], {"commit": {"committer": {"date": "not a date"}}},
        ]):
            with self.assertRaisesRegex(RuntimeError, "main.*committer date"):
                watch.poll_branch_dates("owner/repo", self.cutoff)


class Fetch(unittest.TestCase):
    def setUp(self):
        root = Path(self.enterContext(tempfile.TemporaryDirectory()))
        self.state = root / "state"
        self.inbox = root / "inbox"
        self.enterContext(patch.multiple(watch, STATE=self.state, INBOX=self.inbox))

    def fetch(self, urls, processes, *, captions=True, to_reader=False):
        feeds = {f"https://example.com/{slug}": url for slug, url in zip(("first", "second"), urls)}
        people = [{"slug": feed.rsplit("/", 1)[-1], "sources": [{"kind": "youtube", "url": feed}]}
                  for feed in feeds]

        def get_feed(url):
            link = feeds[url].replace("&", "&amp;")
            return ATOM.replace(b"https://www.youtube.com/watch?v=abc", link.encode()).replace(
                b"<published>2026-11-18T17:01:17+00:00</published>", b"")

        with patch.object(watch, "load_sources", return_value=people), \
                patch.object(watch, "http_get", side_effect=get_feed), \
                patch.object(watch.shutil, "which", return_value="yt-dlp"), \
                patch.object(watch.subprocess, "run", side_effect=processes) as calls:
            watch.fetch(SimpleNamespace(
                days=3, person=None, dry_run=False, captions=captions, to_reader=to_reader,
            ))
        [record] = self.inbox.glob("*.json")
        return json.loads(record.read_text()), calls

    def test_source_outcomes_keep_undated_data_separate_from_poll_errors(self):
        # An undated item remains usable even when source freshness is unknown.
        people = [{"slug": "watch", "sources": [
            {"kind": "feed", "url": f"https://example.com/{name}"}
            for name in ("dated", "undated", "broken")
        ]}]
        item = {"id": "undated", "url": "https://example.com/item",
                "title": "Undated item", "published": "", "kind": "feed"}

        with patch.object(watch, "load_sources", return_value=people), \
                patch.object(watch, "poll_feed", side_effect=[
                    [dict(item, id="dated", published="2026-01-01T00:00:00Z")],
                    [item], OSError("feed unavailable"),
                ]):
            watch.fetch(SimpleNamespace(days=3, person=None, dry_run=False,
                                        captions=False, to_reader=False))
        [record] = self.inbox.glob("*.json")
        payload = json.loads(record.read_text())
        dated, undated, broken = payload["sources"]
        self.assertEqual(dated["outcome"], "ok")
        self.assertEqual(undated["outcome"], "inconclusive")
        self.assertEqual(undated["reason"], "poll returned no dated items")
        self.assertEqual(broken["outcome"], "error")
        self.assertEqual(broken["reason"], "feed unavailable")
        self.assertEqual([item["id"] for item in payload["items"]], ["undated"])


    def test_repository_branch_evidence_is_reported_only_without_a_recent_date(self):
        people = [{"slug": "watch", "sources": [
            {"kind": "github_repo", "url": f"owner/{name}"}
            for name in ("quiet", "changed", "broken", "dated", "old")
        ]}]
        old = "2000-01-01T00:00:00Z"
        recent = watch.datetime.now(watch.timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")
        def item(date):
            return {"id": date, "url": "https://example.com/item", "title": "Commit",
                    "published": date, "kind": "commit"}
        def api(endpoint):
            repo = endpoint.split("/")[1:3]
            if repo[-1] == "broken":
                raise RuntimeError("HTTP 403: rate limit exceeded")
            if "/branches?" in endpoint:
                return [{"name": "feature/other"}]
            date = recent if repo[-1] == "changed" else old
            return {"commit": {"committer": {"date": date}}}
        with patch.object(watch, "load_sources", return_value=people), \
                patch.object(watch, "poll_github_repo", side_effect=[[], [], [], [item(recent)], [item(old)]]), \
                patch.object(watch, "gh_json", side_effect=api) as calls, \
                patch("sys.stdout", new_callable=io.StringIO) as output:
            watch.fetch(SimpleNamespace(days=3, person=None, dry_run=False,
                                        captions=False, to_reader=False))
        [record] = self.inbox.glob("*.json")
        payload = json.loads(record.read_text())
        quiet, changed, broken, dated, old_dated = payload["sources"]
        self.assertEqual([entry["outcome"] for entry in payload["sources"]],
                         ["quiet", "changed", "inconclusive", "ok", "quiet"])
        self.assertIn("quiet: no branch changed since", output.getvalue())
        self.assertIn("changed on branch feature/other at", output.getvalue())
        self.assertEqual(quiet["branch_dates"]["newest"]["newest"], old)
        self.assertIn("HTTP 403: rate limit exceeded", broken["reason"])
        self.assertIn("HTTP 403: rate limit exceeded", output.getvalue())
        self.assertEqual(payload["failures"][0]["stage"], "branch-dates")
        self.assertNotIn("branch_dates", dated)
        self.assertFalse(any("owner/dated/" in call.args[0] for call in calls.call_args_list))
        self.assertEqual(len(payload["items"]), 1)


    def test_failed_branch_commit_keeps_the_poll_and_reports_inconclusive(self):
        people = [{"slug": "watch", "sources": [
            {"kind": "github_repo", "url": "owner/repo", "path": "skills"}
        ]}]
        with patch.object(watch, "load_sources", return_value=people), \
                patch.object(watch, "poll_github_repo", return_value=[]) as poll, \
                patch.object(watch, "gh_json", side_effect=[
                    [{"name": "feature/other"}], RuntimeError("HTTP 404: branch deleted"),
                ]), patch("sys.stdout", new_callable=io.StringIO) as output:
            watch.fetch(SimpleNamespace(days=3, person=None, dry_run=True,
                                        captions=False, to_reader=False))
        payload = json.loads(output.getvalue())
        [source] = payload["sources"]
        self.assertEqual(source["outcome"], "inconclusive")
        self.assertIn("HTTP 404: branch deleted", source["reason"])
        self.assertEqual(source["path"], "skills")
        self.assertEqual(payload["failures"][0]["stage"], "branch-dates")
        self.assertEqual(poll.call_args.args[0]["path"], "skills")
        self.assertFalse(self.inbox.exists())

    def test_same_day_subset_keeps_previous_items_and_failures(self):
        # A follow-up poll of one person cannot erase the digest's earlier batch.
        first, _ = self.fetch(["https://youtu.be/abc"], [
            subprocess.CompletedProcess([], 1, "", "HTTP Error 429"),
        ])
        with patch.object(watch, "poll_feed", return_value=[{
            "id": "yt:video:def", "url": "https://youtu.be/def",
            "title": "Second video", "published": "", "kind": "youtube",
        }]), patch.object(watch, "load_sources", return_value=[{
            "slug": "second", "sources": [{"kind": "youtube", "url": "https://example.com/second"}],
        }]):
            args = SimpleNamespace(days=3, person=["second"], dry_run=False,
                                   captions=False, to_reader=False)
            watch.fetch(args)
            watch.fetch(args)
        [record] = self.inbox.glob("*.json")
        merged = json.loads(record.read_text())
        self.assertEqual([item["id"] for item in merged["items"]], ["yt:video:abc", "yt:video:def"])
        self.assertEqual(merged["failures"], first["failures"])

    def test_retry_after_state_write_failure_keeps_single_inbox_item(self):
        # The inbox survives an interrupted state update and a retry reuses its IDs.
        url = "https://youtu.be/abc"
        real_replace = watch.os.replace

        def fail_seen(source, target):
            if Path(target).name == "seen.json":
                raise OSError("interrupted state write")
            return real_replace(source, target)

        with patch.object(watch.os, "replace", side_effect=fail_seen):
            with self.assertRaisesRegex(OSError, "interrupted state write"):
                self.fetch([url], [], captions=False)
        record, calls = self.fetch([url], [], captions=False, to_reader=True)
        self.assertEqual([item["id"] for item in record["items"]], ["yt:video:abc"])
        calls.assert_not_called()
        self.assertIn("yt:video:abc", json.loads((self.state / "seen.json").read_text()))

    def test_youtube_url_forms_find_the_exact_caption_file(self):
        # WHY: the URL need not end in an equals sign and the video ID.
        # catches: use the last query value or accept a filename with a longer ID.
        def download(command, **kwargs):
            directory = Path(command[command.index("-o") + 1]).parent
            for name in ("abc.en.vtt", "abc-other.en.vtt", "AbC_def-123.en.vtt"):
                (directory / name).write_text("WEBVTT\n")
            return subprocess.CompletedProcess(command, 0, "", "")

        for url in (
            "https://www.youtube.com/watch?v=abc&list=xyz",
            "https://www.youtube.com/shorts/AbC_def-123?v=abc",
            "https://youtu.be/abc?t=5",
            "https://www.youtube.com/live/abc",
        ):
            with self.subTest(url=url), tempfile.TemporaryDirectory() as directory:
                with patch.object(watch.subprocess, "run", side_effect=download):
                    path = watch.fetch_captions(url, Path(directory))
                expected_id = "AbC_def-123" if "/shorts/" in url else "abc"
                self.assertEqual(Path(path).name, f"{expected_id}.en.vtt")
                # WHY: the download happened in a TemporaryDirectory; returning that
                # path left a name for a file that was deleted on function exit.
                self.assertTrue(Path(path).is_file())

    def test_caption_failure_is_recorded_even_on_successful_exit_without_a_file(self):
        # WHY: both 429s and successful yt-dlp exits without subtitles looked unreadable and error-free.
        # catches: silently return None, or log failures only on nonzero exit.
        url = "https://www.youtube.com/watch?v=abc"
        cases = [
            (subprocess.CompletedProcess([], 1, "", "x" * 500 + "HTTP Error 429"), "HTTP Error 429"),
            (subprocess.CompletedProcess([], 0, "", "no English subtitles"), "no English subtitles"),
            (subprocess.TimeoutExpired([], 300, stderr=b"connection stalled"), "connection stalled"),
        ]
        for process, stderr_tail in cases:
            with self.subTest(stderr_tail=stderr_tail):
                self.state.joinpath("seen.json").unlink(missing_ok=True)
                for record in self.inbox.glob("*.json"):
                    record.unlink()
                record, _ = self.fetch([url], [process])
                self.assertIsNone(record["items"][0]["captions"])
                [failure] = record["failures"]
                self.assertEqual((failure["person"], failure["url"], failure["stage"]),
                                 ("first", url, "captions"))
                self.assertTrue(failure["error"].endswith(stderr_tail))
                self.assertLess(len(failure["error"]), 400)

    def test_duplicate_feed_items_are_saved_once_and_reader_errors_reach_inbox(self):
        # WHY: a shared feed used to cause duplicate items and Reader errors were discarded.
        # catches: check only disk-backed seen IDs, or serialize before saving to Reader.
        url = "https://www.youtube.com/watch?v=abc"
        record, calls = self.fetch([url, url], [
            subprocess.CompletedProcess([], 1, "", "Reader unavailable"),
            subprocess.CompletedProcess([], 1, "", "Reader unavailable"),
        ], captions=False, to_reader=True)
        self.assertEqual([item["person"] for item in record["items"]], ["first"])
        calls.assert_called_once()
        [command] = calls.call_args.args
        self.assertEqual(json.loads(command[command.index("--tags") + 1]),
                         ["practice-watch", "pw-first", "Automaton"])
        self.assertEqual(record["failures"], [{
            "person": "first", "url": url, "stage": "reader-save", "error": "Reader unavailable",
        }])


class ReaderText(unittest.TestCase):
    def test_reader_text_resolves_source_url_and_reads_full_details(self):
        # WHY: search snippets and the Reader permalink are not the source transcript.
        # catches: read a list result's content or select the first document across pages.
        responses = [
            {"results": [{"id": "wrong", "source_url": "https://youtu.be/xyz"}],
             "nextPageCursor": "next"},
            {"results": [{"id": "right", "source_url": "https://youtu.be/abc",
                          "url": "https://read.readwise.io/read/right"}]},
            {"id": "right", "category": "video", "content": "# Transcript\n\nStart.\n\nThe end."},
        ]
        with tempfile.TemporaryDirectory() as directory, \
                patch.object(watch.subprocess, "run", side_effect=[
                    subprocess.CompletedProcess([], 0, json.dumps(response), "")
                    for response in responses
                ]) as calls:
            out = Path(directory) / "transcript.md"
            self.assertEqual(watch.reader_text("https://www.youtube.com/watch?v=abc", out), "right")
            self.assertEqual(out.read_text(), "# Transcript\n\nStart.\n\nThe end.")
        self.assertEqual(calls.call_args_list[1].args[0][-2:], ["--page-cursor", "next"])
        self.assertEqual(calls.call_args_list[2].args[0][-3:],
                         ["reader-get-document-details", "--document-id", "right"])

    def test_reader_placeholder_falls_through_and_records_failure(self):
        # A Reader notice must not stop the local fallback or disappear from its report.
        url = "https://www.youtube.com/shorts/AbC_def-123"
        for notice in ("Unfortunately, Youtube does not provide subtitles for this video",
                       "Transcript unavailable."):
            with self.subTest(notice=notice), tempfile.TemporaryDirectory() as directory:
                response = {"category": "video", "content": notice}
                out = Path(directory) / "transcript.txt"

                def local(video_url, destination):
                    self.assertFalse(destination.exists())
                    destination.write_text("Locally recovered transcript.")

                responses = [{"results": [{"id": "right", "source_url": url}]}, response]
                with patch.object(watch.subprocess, "run", side_effect=[
                        subprocess.CompletedProcess([], 0, json.dumps(payload), "")
                        for payload in responses
                ]), patch.object(watch, "transcribe", side_effect=local) as transcribe, \
                        patch("sys.argv", ["practice-watch", "video-fallback", url, "--out", str(out)]), \
                        patch("sys.stdout", new_callable=io.StringIO) as stdout:
                    watch.main()
                transcribe.assert_called_once_with(url, out)
                report = json.loads(stdout.getvalue())
                self.assertEqual(report["route"], "transcribe")
                [failure] = report["failures"]
                self.assertEqual((failure["url"], failure["stage"]), (url, "reader-text"))
                self.assertIn("no transcript", failure["error"])
                self.assertEqual(out.read_text(), "Locally recovered transcript.")


class Transcribe(unittest.TestCase):
    def setUp(self):
        self.root = Path(self.enterContext(tempfile.TemporaryDirectory()))
        self.out = self.root / "transcript.txt"
        self.url = "https://www.youtube.com/watch?v=-NFMsM2y0Vk"
        self.model = b"fixture weights"
        self.model_path = self.root / "practice-watch" / "models" / "ggml-base.en-q5_1.bin"
        self.enterContext(patch.dict(watch.os.environ, {"XDG_CACHE_HOME": str(self.root)}))
        self.enterContext(patch.object(watch, "MODEL_SHA256", hashlib.sha256(self.model).hexdigest()))
        self.enterContext(patch.object(watch.shutil, "which", return_value=None))

    def run_cli(self, *options):
        with patch.object(watch.sys, "argv",
                          ["practice-watch", "transcribe", self.url, "--out", str(self.out), *options]):
            watch.main()

    def test_transcribes_clipped_audio_and_reuses_verified_model(self):
        # WHY: the WAV input must contain at most ten minutes and the clean transcript
        # must join segments before the next minute, even past the one-hour mark.
        # catches: ignore the clip, emit raw offsets, or redownload on every run.
        work_dirs = []

        def run(command, **kwargs):
            if command[2].endswith("#yt-dlp"):
                self.assertEqual(command[2], "github:NixOS/nixpkgs/nixos-unstable#yt-dlp")
                self.assertEqual(command[command.index("-f") + 1], "ba")
                self.assertEqual(command[-1], self.url)
                audio = Path(command[command.index("-o") + 1]).with_name("audio.webm")
                audio.write_bytes(b"downloaded audio")
                work_dirs.append(audio.parent)
            elif command[2].endswith("#ffmpeg-headless"):
                if len(work_dirs) == 1:
                    self.assertEqual(command[command.index("-t") + 1], "600")
                else:
                    self.assertNotIn("-t", command)
                self.assertEqual(Path(command[command.index("-i") + 1]).read_bytes(), b"downloaded audio")
                Path(command[-1]).write_bytes(b"converted audio")
            else:
                self.assertEqual(command[2], "nixpkgs#whisper-cpp")
                self.assertEqual(Path(command[command.index("--file") + 1]).read_bytes(), b"converted audio")
                self.assertEqual(Path(command[command.index("--model") + 1]).read_bytes(), self.model)
                prefix = command[command.index("--output-file") + 1]
                # Under a minute apart; the next marker waits five minutes.
                segments = [(2000, " First line.   "), (61990, "Second line."),
                            (62000, "Next minute.")]
                if len(work_dirs) == 2:
                    segments.append((3664000, "Past an hour."))
                Path(prefix + ".json").write_text(json.dumps({"transcription": [
                    {"offsets": {"from": start}, "text": line} for start, line in segments
                ]}))
            return subprocess.CompletedProcess(command, 0, "", "")

        with patch.object(watch.subprocess, "run", side_effect=run), \
                patch.object(watch.urllib.request, "urlopen", side_effect=[io.BytesIO(self.model)]) as download:
            opening = "[00:02] First line. Second line. Next minute.\n"
            self.run_cli("--max-minutes", "10")
            self.assertEqual(self.out.read_text(), opening)
            self.run_cli()
            self.assertEqual(self.out.read_text(), opening + "\n[61:04] Past an hour.\n")
        download.assert_called_once()
        self.assertEqual(self.model_path.read_bytes(), self.model)
        self.assertEqual(len(work_dirs), 2)
        self.assertFalse(any(directory.exists() for directory in work_dirs))

    def test_bad_model_download_preserves_existing_transcript(self):
        # WHY: a failed verification must neither publish weights nor replace prior output.
        # catches: cache unverified bytes or clear output before running the pipeline.
        self.out.write_text("previous transcript")
        with patch.object(watch.urllib.request, "urlopen",
                          return_value=io.BytesIO(b"truncated")), \
                patch.object(watch.subprocess, "run") as run:
            with self.assertRaisesRegex(SystemExit, "checksum mismatch"):
                self.run_cli()
        run.assert_not_called()
        self.assertEqual(self.out.read_text(), "previous transcript")
        self.assertEqual(list(self.model_path.parent.iterdir()), [])


class SelectModel(unittest.TestCase):
    def run_select(self, payload):
        with tempfile.TemporaryDirectory() as tmp:
            fixture = Path(tmp) / "usage.json"
            fixture.write_text(json.dumps(payload), encoding="utf-8")
            stdout = io.StringIO()
            with patch.object(watch.sys, "argv",
                              ["practice-watch", "select-model", "--usage-json", str(fixture), "--json"]), \
                    patch.object(watch.sys, "stdout", stdout):
                watch.main()
        return json.loads(stdout.getvalue())

    def test_confirmed_routing_boundaries_and_unknown_fallthrough(self):
        # WHY: owner-confirmed 2026-12-11 rule routes Neon (>=50% weekly & >15% 5h),
        # else Opus (>=10% weekly & >15% 5h), else Sol 6.1 (never 6.2), with unknown falling through.
        # catches: off-by-one thresholds, picking Sol 6.2, or trusting missing/stale readings.
        neon = self.run_select({"gemini_weekly": 50, "gemini_5h": 80, "claude_weekly": 80, "claude_5h": 80})
        self.assertEqual(neon["selected"], {"role": "neon", "provider": "antigravity", "model": "gemini-4-neon"})

        opus = self.run_select({"gemini_weekly": 49, "gemini_5h": 80, "claude_weekly": 10, "claude_5h": 80})
        self.assertEqual(opus["selected"], {"role": "opus", "provider": "claudeAgent", "model": "claude-opus-5-5"})

        sol = self.run_select({"gemini_weekly": 49, "gemini_5h": 80, "claude_weekly": 9, "claude_5h": 80})
        self.assertEqual(sol["selected"], {"role": "sol", "provider": "codex", "model": "gpt-6.1-sol"})

        gem_unknown = self.run_select({
            "gemini": {"weekly_remaining_pct": None, "five_hour_remaining_pct": None, "error": "agy timed out"},
            "claude": {"weekly_remaining_pct": 40, "five_hour_remaining_pct": 80, "error": None},
        })
        self.assertEqual(gem_unknown["selected"]["role"], "opus")
        self.assertEqual(gem_unknown["probe_errors"]["gemini"], "agy timed out")

        both_unknown = self.run_select({
            "gemini": {"weekly_remaining_pct": None, "five_hour_remaining_pct": None, "error": "agy auth required"},
            "claude": {"weekly_remaining_pct": None, "five_hour_remaining_pct": None, "error": "stale >480s"},
        })
        self.assertEqual(both_unknown["selected"]["role"], "sol")
        self.assertEqual(set(both_unknown["probe_errors"]), {"gemini", "claude"})

    def test_five_hour_window_guard_and_stale_vigil_payload(self):
        # WHY: a healthy weekly window must not launch Neon or Opus when the 5-hour window is <= 15%
        # or unknown, and a stale vigil usage entry must be treated as unknown.
        # catches: checking only weekly remaining, <= vs < on 15%, or using stale vigil readings.
        low_gem_5h = self.run_select({"gemini_weekly": 80, "gemini_5h": 15, "claude_weekly": 50, "claude_5h": 16})
        self.assertEqual(low_gem_5h["selected"]["role"], "opus")

        low_both_5h = self.run_select({"gemini_weekly": 80, "gemini_5h": 15, "claude_weekly": 50, "claude_5h": 15})
        self.assertEqual(low_both_5h["selected"]["role"], "sol")

        unknown_gem_5h = self.run_select({"gemini_weekly": 90, "gemini_5h": None, "claude_weekly": 50, "claude_5h": 80})
        self.assertEqual(unknown_gem_5h["selected"]["role"], "opus")

        stale_vigil = self.run_select({"windows": [
            {"provider": "claude", "window": {"rolling": 10080}, "remaining_pct": 80.0,
             "error": "sample is past the 480 s cache lifetime"},
            {"provider": "claude", "window": {"rolling": 300}, "remaining_pct": 90.0,
             "error": "sample is past the 480 s cache lifetime"},
            {"provider": "gemini", "window": None, "remaining_pct": None,
             "error": "agy timed out after 10000 ms"},
        ]})
        self.assertEqual(stale_vigil["selected"]["role"], "sol")
        self.assertIn("480 s", stale_vigil["probe_errors"]["claude"])
        self.assertIn("timed out", stale_vigil["probe_errors"]["gemini"])


def _review_page(cards):
    return "<script>\nconst DATA=" + json.dumps({"cards": cards}) + ";\n</script>"


class Verdicts(unittest.TestCase):
    """The owner's Dec 18 complaint: researchers re-proposed practices already ruled on."""

    def setUp(self):
        self.folder = Path(tempfile.mkdtemp())
        gate = dict(id="imp-gate-from-base", title="Run the base branch's copy of a gate, so a change cannot loosen its own check",
                    teaser="Gate logic comes from the base.", actions=[dict(id="g-act", value="", note="I have reviewed this already.")])
        ui = dict(id="imp-visual-blind", title="A UI reviewer who sees only screenshots and the mock-up, never the code",
                  teaser="Split UI fidelity review in two.", actions=[dict(id="u-act", checked={"adopt": False}, note="we already do this!")])
        fix = dict(id="imp-fix-generator", title="When agent output is wrong, fix what produced it first",
                   actions=[dict(id="f-act", checked={"run-a-trial": True}, note="")])
        untouched = dict(id="imp-other", title="Something not yet answered", actions=[dict(id="o-act", value="", note="")])
        (self.folder / "weekly-review-2026-12-18-v1.html").write_text(_review_page([untouched]))
        (self.folder / "weekly-review-2026-12-18-v4.html").write_text(_review_page([gate, ui, fix, untouched]))
        (self.folder / "follow-up-2026-12-04.md").write_text(
            "# Follow-up\n\n## Merge gate\n\nBase-owned gate logic protects which policy judges the change.\n\n"
            "Short.\n\n## 2026-12-12T12:43:36+00:00\n\nA timestamped log entry that is not a ruling at all.\n")
        (self.folder / "radar.md").write_text(
            "| id | quadrant | ring | evidence | next | revisit |\n|---|---|---|---|---|---|\n"
            "| B-007 l-plan | delegation | Trial (2026-12-11) | Pre-filled plans cut rework. | x | y |\n")
        self.rows = watch.build_verdicts(self.folder)

    def test_build_reads_the_latest_page_notes_and_radar(self):
        by_key = {r["key"]: r for r in self.rows}
        self.assertEqual(by_key["imp-fix-generator"]["verdict"], "run-a-trial")
        self.assertEqual(by_key["imp-gate-from-base"]["words"], ["I have reviewed this already."])
        self.assertEqual(by_key["imp-gate-from-base"]["source"], "weekly-review-2026-12-18-v4.html")
        self.assertNotIn("imp-other", by_key)  # unanswered cards are not rulings
        self.assertEqual(by_key["merge-gate"]["date"], "2026-12-04")
        self.assertEqual(by_key["l-plan"]["verdict"], "Trial (2026-12-11)")
        self.assertIn("prior-B-007", by_key["l-plan"]["aliases"])
        self.assertEqual(sum(r["kind"] == "owner notes" for r in self.rows), 1)  # short and timestamp paragraphs skipped

    def test_reworded_repeats_carry_the_ruling_and_new_topics_do_not(self):
        repeats = {"a": "A reviewer who judges the UI only from screenshots against the mock-up",
                   "b": "Run gates from the base branch so a pull request cannot weaken its own check",
                   "c": "When an agent's output is wrong, fix whatever generated it before the output"}
        expect = {"a": "imp-visual-blind", "b": "imp-gate-from-base", "c": "imp-fix-generator"}
        for pid, title in repeats.items():
            hits = watch.match_verdicts(self.rows, dict(id=pid, title=title))
            self.assertTrue(hits, title)
            self.assertEqual(hits[0]["key"], expect[pid])
        for title in ("Rotate API keys automatically every 30 days", "Pin container base images by digest"):
            self.assertEqual(watch.match_verdicts(self.rows, dict(id="x", title=title)), [], title)

    def test_same_id_matches_and_before_hides_later_rulings(self):
        hits = watch.match_verdicts(self.rows, dict(id="prior-B-007", title="unrelated words"))
        self.assertEqual((hits[0]["key"], hits[0]["score"]), ("l-plan", 1.0))
        self.assertEqual(watch.match_verdicts(self.rows, dict(id="imp-gate-from-base", title="x"), before="2026-12-18"), [])
        early = watch.match_verdicts(self.rows, dict(id="b", title="Merge gate: base-owned gate logic judges the change"),
                                     before="2026-12-18")
        self.assertEqual([h["key"] for h in early], ["merge-gate"])

    def test_explicit_metadata_survives_build_and_old_rows_remain_unknown(self):
        cards = [dict(id="replacement", title="Replacement", actions=[dict(value="Adopt")],
                      door="two-way", commit="abc123", project="sample")]
        (self.folder / "weekly-review-2026-12-25-v1.html").write_text(_review_page(cards))
        old = next(r for r in self.rows if r["key"] == "imp-fix-generator")
        (self.folder / "verdict-metadata.json").write_text(json.dumps([
            dict(row_id=old["row_id"], project="sample", replaced_by="replacement")]))
        rows = watch.build_verdicts(self.folder)
        old = next(r for r in rows if r["key"] == old["key"])
        self.assertIsNone(old["door"])
        self.assertIsNone(old["commit"])
        current = watch.current_verdicts(rows, project="sample")["rows"]
        self.assertEqual([r["key"] for r in current], ["replacement"])
        self.assertEqual((current[0]["door"], current[0]["commit"]), ("two-way", "abc123"))
        self.assertTrue(all(set(("door", "commit", "replaced_by")) <= r.keys() for r in rows))

    def test_replacement_chains_converge_and_latest_revision_wins(self):
        def row(key, date, target=None):
            return dict(key=key, date=date, source="page", row_id=date + key, project="sample",
                        replaced_by=target, verdict="Adopt")
        rows = [row("first", "2026-12-18", "second"), row("second", "2026-12-19", "third"),
                row("third", "2026-12-20"), row("third", "2026-12-25")]
        current = watch.current_verdicts(rows, project="sample")["rows"]
        self.assertEqual([(r["key"], r["date"]) for r in current], [("third", "2026-12-25")])
        self.assertEqual(watch.current_verdicts(rows, project="other"), dict(rows=[], failures=[]))
        rows[0]["replaced_by"] = rows[1]["row_id"]
        self.assertEqual(watch.current_verdicts(rows, project="sample")["rows"], current)

    def test_broken_or_cyclic_replacements_do_not_claim_a_current_ruling(self):
        row = dict(key="first", date="2026-12-18", source="page", row_id="first", replaced_by="absent")
        self.assertIn("missing", watch.current_verdicts([row])["failures"][0]["error"])
        row["replaced_by"] = "first"
        self.assertIn("cycle", watch.current_verdicts([row])["failures"][0]["error"])
        row["replaced_by"] = "old"
        result = watch.current_verdicts([row, dict(row, key="old", row_id="old", date="2026-12-01", replaced_by=None)])
        self.assertIn("predates", result["failures"][0]["error"])
        self.assertEqual([r["key"] for r in result["rows"]], ["old"])

    def test_invalid_door_is_rejected(self):
        (self.folder / "weekly-review-2026-12-25-v1.html").write_text(_review_page([
            dict(id="bad", title="Bad door", door="reversible", actions=[dict(value="Adopt")])]))
        with self.assertRaisesRegex(ValueError, "door must"):
            watch.build_verdicts(self.folder)

    def test_project_filter_precedes_validation_and_explicit_links_can_cross_projects(self):
        rows = [dict(key="broken", row_id="broken", date="2026-12-18", source="page", project="other", replaced_by="absent"),
                dict(key="from", row_id="from", date="2026-12-18", source="page", project="sample", replaced_by="to"),
                dict(key="to", row_id="to", date="2026-12-25", source="page", project="other", replaced_by=None)]
        result = watch.current_verdicts(rows, project="sample")
        self.assertEqual([r["key"] for r in result["rows"]], ["to"])
        self.assertEqual(result["failures"], [])
        result = watch.current_verdicts(rows)
        self.assertEqual([r["key"] for r in result["rows"]], ["to"])
        self.assertEqual([r["key"] for r in result["failures"]], ["broken"])

    def test_check_prints_the_ruling_line(self):
        ledger = self.folder / "verdicts.jsonl"
        run = lambda *a: subprocess.run([str(SCRIPT), "verdicts", "--research", str(self.folder), *a],
                                        capture_output=True, text=True, check=True).stdout
        self.assertIn("rulings", run("build"))
        self.assertTrue(ledger.exists())
        out = run("check", "--query", "fix what produced bad agent output")
        self.assertIn('you ruled "run-a-trial" on 2026-12-18', out)
        current = json.loads(run("current", "--json"))
        self.assertEqual(len(current["rows"]), len(self.rows))


class EstimateHosts(unittest.TestCase):
    def setUp(self):
        self.learned = dict(sources={"codex-transcript": dict(status="ok"), "claude-subagent": dict(status="absent")},
                            cursor={"codex-transcript": dict(files=17)})
        self.calibration = dict(observations=dict(window=10), estimates=dict(scored=8, estimated=3, ceiling=2),
                                window=dict(start=100, end=200))

    def test_estimates_ceilings_missing_and_unscored_are_disjoint(self):
        with patch.object(watch, "_estimate_command", side_effect=[self.learned, self.calibration]):
            row = watch.estimate_host_counts("desktop", since="7d", at="200")
        self.assertEqual((row["runs"], row["estimated"], row["missing"], row["ceilings"], row["unscored"]),
                         (10, 3, 3, 2, 2))
        self.assertEqual(row["transcript_files"], {"codex-transcript": 17, "claude-subagent": None})
        self.assertEqual(row["status"], "ok")

    def test_unreachable_host_and_source_errors_keep_counts_unknown(self):
        for response in (subprocess.TimeoutExpired("ssh", 180),
                         dict(sources={"codex-transcript": dict(status="error: OSError")}),
                         dict(sources={"codex-transcript": dict(status="absent")})):
            effect = [response] if not isinstance(response, Exception) else response
            with self.subTest(response=response), patch.object(watch, "_estimate_command", side_effect=effect):
                row = watch.estimate_host_counts("laptop", since="7d", at="200", remote=True)
            self.assertEqual(row["status"], "unknown")
            self.assertIsNone(row["runs"])
            self.assertIsNone(row["estimated"])
            self.assertTrue(row["failures"])
            self.assertIn("unknown", watch.render_estimate_hosts(dict(hosts=[row])))

    def test_inconsistent_calibration_is_unknown(self):
        self.calibration["estimates"]["estimated"] = 9
        with patch.object(watch, "_estimate_command", side_effect=[self.learned, self.calibration]):
            row = watch.estimate_host_counts("desktop", since="7d", at="200")
        self.assertIsNone(row["runs"])
        self.assertIn("inconsistent", row["failures"][0])

    def test_ssh_quotes_arguments_and_rejects_host_options(self):
        result = SimpleNamespace(stdout="{}")
        with patch.object(watch.subprocess, "run", return_value=result) as run:
            watch._estimate_command(["agentpace", "calibration", "--at", "200; touch /tmp/no"], "laptop")
            command = run.call_args.args[0]
            self.assertEqual(command[-2], "laptop")
            self.assertIn("'200; touch /tmp/no'", command[-1])
            with self.assertRaisesRegex(ValueError, "invalid SSH"):
                watch._estimate_command(["agentpace"], "-oProxyCommand=bad")
            self.assertEqual(run.call_count, 1)

    def test_delegate_request_preserves_environment_and_command_approval(self):
        args = SimpleNamespace(estimates_command="delegate", out=Path("/private/counts.json"),
                               environment_id="linked-test", project_id="remote-project", local_host="laptop", ssh_host="desktop", since="7d")
        with patch("sys.stdout", new_callable=io.StringIO) as output, patch.object(watch.subprocess, "run") as run:
            watch.estimates(args)
        request = json.loads(output.getvalue())
        self.assertEqual(request["target"], dict(environmentId="linked-test", projectId="remote-project"))
        self.assertEqual(request["runtimeMode"], "approval-required")
        self.assertIn("start without asking", request["task"])
        self.assertIn("Sudo and command approval prompts remain with the owner", request["task"])
        self.assertNotIn("this week's owner approval", request["task"])
        self.assertIn("python3 -I -c", request["task"])
        self.assertIn("desktop", request["task"])
        self.assertNotIn("/repos/mstack", request["task"])
        run.assert_not_called()

    def test_worker_runs_without_checkout_and_preserves_partial_host_failure(self):
        with tempfile.TemporaryDirectory() as folder:
            root = Path(folder)
            fake = root / "agentpace"
            fake.write_text("#!/usr/bin/env python3\nimport json,sys\n" +
                            "print(json.dumps(" + repr(self.learned) + " if sys.argv[1] == 'learn' else " +
                            repr(self.calibration) + "))\n")
            fake.chmod(0o755)
            ssh = root / "ssh"
            ssh.write_text("#!/bin/sh\nexit 255\n")
            ssh.chmod(0o755)
            out = root / "private" / "hosts.json"
            args = SimpleNamespace(out=out, local_host="laptop", ssh_host="desktop", since="7d")
            worker = watch.estimate_worker(args)
            environment = dict(os.environ, PATH=str(root) + os.pathsep + os.environ["PATH"])
            result = subprocess.run(["python3", "-I", "-c", worker], cwd=root, env=environment,
                                    capture_output=True, text=True, check=True)
            report = json.loads(out.read_text())
            self.assertEqual(report["hosts"][0]["status"], "ok")
            self.assertEqual(report["hosts"][0]["missing"], 3)
            self.assertEqual(report["hosts"][1]["status"], "unknown")
            self.assertIsNone(report["hosts"][1]["runs"])
            self.assertEqual(out.stat().st_mode & 0o777, 0o600)
            self.assertIn("| desktop | unknown", result.stdout)

    def test_expired_link_writes_private_unknown_rows_without_running_commands(self):
        with tempfile.TemporaryDirectory() as folder:
            out = Path(folder) / "hosts.json"
            out.write_text("previous")
            out.chmod(0o644)
            args = SimpleNamespace(estimates_command="failure", out=out, local_host="laptop", ssh_host="desktop",
                                   since="7d", reason="T3 link expired")
            with patch("sys.stdout", new_callable=io.StringIO), patch.object(watch.subprocess, "run") as run:
                watch.estimates(args)
            report = json.loads(out.read_text())
            self.assertEqual([r["host"] for r in report["hosts"]], ["laptop", "desktop"])
            self.assertTrue(all(r["runs"] is None and r["failures"] == [args.reason] for r in report["hosts"]))
            self.assertEqual(out.stat().st_mode & 0o777, 0o600)
            run.assert_not_called()


if __name__ == "__main__":
    unittest.main()
