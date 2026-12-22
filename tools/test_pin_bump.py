"""Tests for .github/scripts/pin_bump.py — the guide's pin job (feature F007).

The GitHub API is replaced by an in-memory fake that records every call, so the
tests assert on what would have been written, not on what the tool reports.
"""
import base64
import contextlib
import io
import json
import os
import sys
import unittest
from unittest import mock

# The tool lives outside tools/ on purpose: the audit verifier may run what is in
# tools/, and a script that can write to other repositories is not for it.
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)),
                                os.pardir, ".github", "scripts"))
import pin_bump  # noqa: E402

GUIDE_URL = "https://github.com/acme/guide.git"
GUIDE = "acme/guide"
OLD = "a" * 40
NEW = "b" * 40
OTHER = "c" * 40


def settings(ref=OLD, repo=GUIDE_URL, extra=""):
    return (
        '{\n  "env": {\n'
        '    "CCGG_HOME": "~/.claude/ccgg-guide",\n'
        f'    "CCGG_REPO": "{repo}",\n'
        f'    "CCGG_REF": "{ref}"\n'
        "  }" + extra + "\n}\n"
    )


class FakeGitHub:
    """Just enough of the REST API: repositories holding one settings file.

    It models the two behaviours the tool's correctness depends on: a ref is a
    name for a commit, and GitHub closes an open pull request the moment its
    head branch points at the same commit as its base.
    """

    def __init__(self, repos, relation="ahead", guide_tip=None):
        # repos: {slug: settings text, or None for "no settings file"}
        self.relation = relation
        self.guide_tip = guide_tip or NEW
        self.commits = {}                 # sha -> settings text (None: no file)
        self.refs = {}                    # slug -> {branch: commit sha}
        self.pulls = {slug: [] for slug in repos}
        self.blobs, self.trees = {}, {}
        self.calls = []
        self.fail = {}                    # (method, path prefix) -> status to raise
        for slug, text in repos.items():
            sha = self._commit(text)
            self.refs[slug] = {"main": sha}

    def _commit(self, text):
        sha = f"commit{len(self.commits):034d}"
        self.commits[sha] = text
        return sha

    @property
    def writes(self):
        return [c for c in self.calls if c[0] != "GET"]

    def text_at(self, slug, branch):
        return self.commits[self.refs[slug][branch]]

    def open_pulls(self, slug):
        return [p for p in self.pulls[slug] if p["state"] == "open"]

    def merge_into_main(self, slug, text):
        """A change lands on the project's default branch between two runs."""
        self.refs[slug]["main"] = self._commit(text)

    def _set_ref(self, slug, branch, sha):
        if sha not in self.commits:
            raise pin_bump.ApiError(422)
        self.refs[slug][branch] = sha
        if sha == self.refs[slug]["main"]:
            for pull in self.pulls[slug]:
                if pull["head"] == branch:
                    pull["state"] = "closed"

    def request(self, method, path, body=None):
        self.calls.append((method, path, body))
        for (m, prefix), status in self.fail.items():
            if m == method and path.startswith(prefix):
                raise pin_bump.ApiError(status)
        if path == f"/repos/{GUIDE}":
            return {"default_branch": "master"}
        if path == f"/repos/{GUIDE}/git/ref/heads/master":
            return {"object": {"sha": self.guide_tip}}
        if path.startswith(f"/repos/{GUIDE}/compare/"):
            if self.relation is None:
                raise pin_bump.ApiError(404)
            return {"status": self.relation}
        parts = path.split("?")[0].split("/")
        slug = "/".join(parts[2:4])
        rest = "/".join(parts[4:])
        query = path.split("?", 1)[1] if "?" in path else ""
        if slug not in self.refs:
            raise pin_bump.ApiError(404)
        refs = self.refs[slug]
        if rest == "" and method == "GET":
            return {"default_branch": "main"}
        if rest.startswith("contents/") and method == "GET":
            ref = query.split("ref=")[1]
            sha = refs.get(ref, ref)
            text = self.commits.get(sha)
            if text is None:
                raise pin_bump.ApiError(404)
            return {"encoding": "base64", "content": base64.b64encode(text.encode()).decode()}
        if rest.startswith("git/ref/heads/") and method == "GET":
            branch = rest[len("git/ref/heads/"):]
            if branch not in refs:
                raise pin_bump.ApiError(404)
            return {"object": {"sha": refs[branch]}}
        if rest.startswith("git/commits/") and method == "GET":
            return {"tree": {"sha": "tree-of-" + rest[len("git/commits/"):]}}
        if rest == "git/blobs" and method == "POST":
            sha = f"blob{len(self.blobs)}"
            self.blobs[sha] = base64.b64decode(body["content"]).decode()
            return {"sha": sha}
        if rest == "git/trees" and method == "POST":
            (entry,) = body["tree"]
            assert entry["path"] == pin_bump.SETTINGS_PATH and body["base_tree"].startswith("tree-of-")
            sha = f"tree{len(self.trees)}"
            self.trees[sha] = self.blobs[entry["sha"]]
            return {"sha": sha}
        if rest == "git/commits" and method == "POST":
            assert body["parents"] == [refs["main"]], "the pin commit must sit on the default branch's head"
            return {"sha": self._commit(self.trees[body["tree"]])}
        if rest == "git/refs" and method == "POST":
            branch = body["ref"][len("refs/heads/"):]
            if branch in refs:
                raise pin_bump.ApiError(422)
            self._set_ref(slug, branch, body["sha"])
            return {}
        if rest.startswith("git/refs/heads/") and method == "PATCH":
            self._set_ref(slug, rest[len("git/refs/heads/"):], body["sha"])
            return {}
        if rest == "pulls" and method == "GET":
            return self.open_pulls(slug)
        if rest == "pulls" and method == "POST":
            self.pulls[slug].append({"number": len(self.pulls[slug]) + 1, "state": "open", **body})
            return {}
        if rest.startswith("pulls/") and method == "PATCH":
            self.pulls[slug][int(rest.split("/")[1]) - 1].update(body)
            return {}
        raise AssertionError(f"unexpected call {method} {path}")


class ParseReposTests(unittest.TestCase):
    def test_commas_spaces_and_newlines(self):
        self.assertEqual(pin_bump.parse_repos("a/b, c/d\n e/f"), ["a/b", "c/d", "e/f"])

    def test_empty_string_is_an_empty_list(self):
        self.assertEqual(pin_bump.parse_repos("  \n"), [])

    def test_duplicates_collapse(self):
        self.assertEqual(pin_bump.parse_repos("a/b a/b"), ["a/b"])

    def test_a_non_slug_is_refused(self):
        for bad in ("just-a-name", "a/b/c", "https://github.com/a/b", "a/b?x=1", "../x/y"):
            with self.subTest(bad=bad), self.assertRaises(ValueError):
                pin_bump.parse_repos(bad)

    def test_a_non_string_is_a_type_error(self):
        with self.assertRaises(TypeError):
            pin_bump.parse_repos(None)


class RepoSlugTests(unittest.TestCase):
    def test_https_and_ssh_forms_agree(self):
        self.assertEqual(pin_bump.repo_slug("https://github.com/Acme/Guide.git"), "acme/guide")
        self.assertEqual(pin_bump.repo_slug("git@github.com:acme/guide.git"), "acme/guide")
        self.assertEqual(pin_bump.repo_slug("https://github.com/acme/guide/"), "acme/guide")

    def test_other_hosts_and_non_strings_are_none(self):
        self.assertIsNone(pin_bump.repo_slug("https://example.com/acme/guide.git"))
        self.assertIsNone(pin_bump.repo_slug("https://github.com.evil.example/acme/guide"))
        self.assertIsNone(pin_bump.repo_slug(None))
        self.assertIsNone(pin_bump.repo_slug(""))


class PinTextTests(unittest.TestCase):
    def test_read_pin(self):
        self.assertEqual(pin_bump.read_pin(settings()), (GUIDE_URL, OLD))

    def test_read_pin_without_env_or_keys(self):
        self.assertEqual(pin_bump.read_pin("{}"), (None, None))
        self.assertEqual(pin_bump.read_pin('{"env": {"CCGG_REF": 5}}'), (None, None))

    def test_read_pin_refuses_non_json_and_non_objects(self):
        for bad in ("not json", "[]", ""):
            with self.subTest(bad=bad), self.assertRaises(ValueError):
                pin_bump.read_pin(bad)

    def test_replace_changes_only_the_pin(self):
        before = settings()
        after = pin_bump.replace_pin(before, OLD, NEW)
        self.assertEqual(after, before.replace(OLD, NEW))
        self.assertEqual(pin_bump.read_pin(after), (GUIDE_URL, NEW))

    def test_replace_refuses_a_pin_that_appears_twice(self):
        twice = settings(extra=f',\n  "note": "{OLD}"')
        with self.assertRaises(ValueError) as ctx:
            pin_bump.replace_pin(twice, OLD, NEW)
        self.assertIn("found 2", str(ctx.exception))

    def test_replace_refuses_a_pin_that_is_absent(self):
        with self.assertRaises(ValueError) as ctx:
            pin_bump.replace_pin(settings(ref=OTHER), OLD, NEW)
        self.assertIn("found 0", str(ctx.exception))

    def test_replace_refuses_a_match_outside_the_pin_key(self):
        # The old commit appears once, but as some other value: CCGG_REF is absent.
        elsewhere = '{"env": {"CCGG_REPO": "' + GUIDE_URL + '"}, "note": "' + OLD + '"}'
        with self.assertRaises(ValueError):
            pin_bump.replace_pin(elsewhere, OLD, NEW)

    def test_replace_refuses_names_that_are_not_commits(self):
        with self.assertRaises(ValueError):
            pin_bump.replace_pin(settings(ref="main"), "main", NEW)


class HandleRepoTests(unittest.TestCase):
    def handle(self, api, repo="org/app", apply=False, ref=NEW):
        return pin_bump.handle_repo(api, repo, GUIDE, ref, apply)

    def test_current_project_is_left_alone(self):
        api = FakeGitHub({"org/app": settings(ref=NEW)})
        result = self.handle(api, apply=True)
        self.assertEqual(result.status, "current")
        self.assertEqual(api.writes, [])

    def test_dry_run_reports_behind_and_writes_nothing(self):
        api = FakeGitHub({"org/app": settings()})
        result = self.handle(api)
        self.assertEqual(result.status, "behind")
        self.assertEqual(api.writes, [])
        self.assertEqual(list(api.refs["org/app"]), ["main"])

    def test_apply_opens_one_pull_request_with_only_the_pin_moved(self):
        api = FakeGitHub({"org/app": settings()})
        result = self.handle(api, apply=True)
        self.assertEqual(result.status, "opened")
        self.assertEqual(api.text_at("org/app", pin_bump.BRANCH), settings(ref=NEW))
        self.assertEqual(api.text_at("org/app", "main"), settings())      # default branch untouched
        (pull,) = api.open_pulls("org/app")
        self.assertEqual((pull["head"], pull["base"]), (pin_bump.BRANCH, "main"))

    def test_a_second_run_changes_nothing_and_opens_nothing(self):
        api = FakeGitHub({"org/app": settings()})
        self.handle(api, apply=True)
        writes_before = len(api.writes)
        result = self.handle(api, apply=True)
        self.assertEqual(result.status, "pending")
        self.assertEqual(len(api.writes), writes_before)
        self.assertEqual(len(api.pulls["org/app"]), 1)
        self.assertEqual(len(api.open_pulls("org/app")), 1)

    def test_a_later_guide_commit_reuses_the_open_pull_request(self):
        api = FakeGitHub({"org/app": settings()})
        self.handle(api, apply=True)
        result = self.handle(api, apply=True, ref=OTHER)
        self.assertEqual(result.status, "updated")
        # One pull request ever, and still open: the branch never passed through
        # the default branch's commit, which is what would have closed it.
        self.assertEqual(len(api.pulls["org/app"]), 1)
        self.assertEqual(len(api.open_pulls("org/app")), 1)
        self.assertEqual(api.text_at("org/app", pin_bump.BRANCH), settings(ref=OTHER))
        self.assertIn(OTHER[:7], api.pulls["org/app"][0]["title"])

    def test_a_change_merged_in_the_project_is_kept_by_the_next_pull_request(self):
        api = FakeGitHub({"org/app": settings()})
        self.handle(api, apply=True)
        api.merge_into_main("org/app", settings(extra=',\n  "model": "x"'))
        self.handle(api, apply=True, ref=OTHER)
        self.assertEqual(api.text_at("org/app", pin_bump.BRANCH),
                         settings(ref=OTHER, extra=',\n  "model": "x"'))
        self.assertEqual(len(api.open_pulls("org/app")), 1)

    def test_a_leftover_branch_without_a_pull_request_is_reused(self):
        api = FakeGitHub({"org/app": settings()})
        self.handle(api, apply=True)
        api.pulls["org/app"][0]["state"] = "closed"        # the owner closed it
        result = self.handle(api, apply=True)
        self.assertEqual(result.status, "opened")
        self.assertEqual(len(api.open_pulls("org/app")), 1)

    def test_no_access_is_a_skip_not_an_error(self):
        result = self.handle(FakeGitHub({}), repo="org/private")
        self.assertEqual(result.status, "skipped")
        self.assertIn("no access", result.reason)

    def test_a_rejected_token_or_rate_limit_is_an_error_not_a_skip(self):
        for status in (401, 403):
            with self.subTest(status=status):
                api = FakeGitHub({"org/app": settings()})
                api.fail[("GET", "/repos/org/app")] = status
                self.assertEqual(self.handle(api).status, "error")

    def test_a_repository_the_token_may_read_but_not_write_is_a_skip(self):
        api = FakeGitHub({"org/app": settings()})
        api.fail[("POST", "/repos/org/app/git/blobs")] = 403
        result = self.handle(api, apply=True)
        self.assertEqual(result.status, "skipped")
        self.assertIn("may not write", result.reason)
        self.assertEqual(api.open_pulls("org/app"), [])

    def test_an_empty_repository_is_a_skip(self):
        for status in (404, 409):
            with self.subTest(status=status):
                api = FakeGitHub({"org/app": settings()})
                api.fail[("GET", "/repos/org/app/git/ref/heads/main")] = status
                result = self.handle(api, apply=True)
                self.assertEqual(result.status, "skipped")
                self.assertIn("no commits", result.reason)

    def test_missing_settings_file_is_a_skip(self):
        result = self.handle(FakeGitHub({"org/app": None}))
        self.assertEqual(result.status, "skipped")

    def test_unwired_project_is_a_skip(self):
        result = self.handle(FakeGitHub({"org/app": "{}"}))
        self.assertEqual((result.status, "not wired" in result.reason), ("skipped", True))

    def test_project_wired_to_another_guide_is_never_written(self):
        api = FakeGitHub({"org/app": settings(repo="https://github.com/other/guide.git")})
        result = self.handle(api, apply=True)
        self.assertEqual(result.status, "skipped")
        self.assertEqual(api.writes, [])

    def test_a_pin_that_is_not_behind_is_never_moved(self):
        for relation in ("behind", "diverged", "identical", None):
            with self.subTest(relation=relation):
                api = FakeGitHub({"org/app": settings()}, relation=relation)
                result = self.handle(api, apply=True)
                self.assertEqual(result.status, "skipped")
                self.assertEqual(api.writes, [])

    def test_a_named_pin_is_left_for_a_person(self):
        api = FakeGitHub({"org/app": settings(ref="main")})
        result = self.handle(api, apply=True)
        self.assertEqual(result.status, "skipped")
        self.assertEqual(api.writes, [])

    def test_broken_settings_json_is_an_error(self):
        result = self.handle(FakeGitHub({"org/app": "{ not json"}))
        self.assertEqual(result.status, "error")

    def test_an_unexpected_api_failure_is_an_error_without_the_response_text(self):
        api = FakeGitHub({"org/app": settings()})
        api.fail[("GET", "/repos/org/app")] = 500
        result = self.handle(api)
        self.assertEqual(result.status, "error")
        self.assertIn("500", result.reason)

    def test_a_surprise_exception_becomes_an_error_naming_only_its_type(self):
        api = FakeGitHub({"org/app": settings()})
        def boom(method, path, body=None):
            raise RuntimeError("org/app secret detail")
        api.request = boom
        result = self.handle(api)
        self.assertEqual(result.status, "error")
        self.assertIn("RuntimeError", result.reason)
        self.assertNotIn("secret detail", result.reason)


class RequestTests(unittest.TestCase):
    def test_a_timeout_while_reading_is_an_api_error(self):
        with mock.patch.object(pin_bump.urllib.request, "urlopen", side_effect=TimeoutError()):
            with self.assertRaises(pin_bump.ApiError) as ctx:
                pin_bump.GitHub(None).request("GET", "/repos/a/b")
        self.assertEqual(ctx.exception.status, 0)

    def test_the_token_travels_in_the_header_and_only_when_present(self):
        seen = []
        class Resp:
            def __enter__(self): return self
            def __exit__(self, *a): return False
            def read(self): return b"{}"
        def fake_open(req, timeout):
            seen.append(req)
            return Resp()
        with mock.patch.object(pin_bump.urllib.request, "urlopen", fake_open):
            pin_bump.GitHub("tok").request("GET", "/x")
            pin_bump.GitHub(None).request("GET", "/x")
        self.assertEqual(seen[0].get_header("Authorization"), "Bearer tok")
        self.assertIsNone(seen[1].get_header("Authorization"))
        self.assertTrue(seen[0].full_url.startswith("https://api.github.com/"))


class RunAndReportTests(unittest.TestCase):
    def test_one_unreachable_project_does_not_stop_the_rest(self):
        api = FakeGitHub({"org/a": settings(), "org/c": settings(ref=NEW)})
        results = pin_bump.run(api, ["org/a", "org/missing", "org/c"], GUIDE_URL, NEW, True)
        self.assertEqual([r.status for r in results], ["opened", "skipped", "current"])

    def test_one_broken_project_does_not_stop_the_rest(self):
        api = FakeGitHub({"org/a": settings(), "org/b": settings()})
        api.fail[("GET", "/repos/org/a")] = 0          # no answer at all
        results = pin_bump.run(api, ["org/a", "org/b"], GUIDE_URL, NEW, True)
        self.assertEqual([r.status for r in results], ["error", "opened"])

    def test_a_target_that_is_no_longer_the_guide_tip_checks_nothing(self):
        api = FakeGitHub({"org/a": settings()}, guide_tip=OTHER)
        with self.assertRaises(pin_bump.Superseded):
            pin_bump.run(api, ["org/a"], GUIDE_URL, NEW, True)
        self.assertEqual(api.writes, [])
        self.assertFalse(any("/repos/org/a" in call[1] for call in api.calls))

    def test_empty_list_bad_ref_and_bad_guide_are_refused(self):
        api = FakeGitHub({})
        for repos, guide, ref in (([], GUIDE_URL, NEW), (["a/b"], GUIDE_URL, "main"),
                                  (["a/b"], "https://example.com/x/y", NEW)):
            with self.subTest(repos=repos, guide=guide, ref=ref), self.assertRaises(ValueError):
                pin_bump.run(api, repos, guide, ref, False)
        self.assertEqual(api.calls, [])

    def test_report_hides_names_by_default_and_counts_what_it_checked(self):
        results = [pin_bump.Result("org/secret-app", "behind", "would move"),
                   pin_bump.Result("org/other", "current")]
        hidden = "\n".join(pin_bump.report(results, show_names=False))
        self.assertNotIn("secret-app", hidden)
        self.assertIn("project 1: behind", hidden)
        self.assertIn("checked 2 project(s): 1 current, 1 behind", hidden)
        self.assertIn("org/secret-app", "\n".join(pin_bump.report(results, show_names=True)))


class MainTests(unittest.TestCase):
    def run_main(self, argv, env, api=None):
        out, err = io.StringIO(), io.StringIO()
        patches = [mock.patch.dict(os.environ, env, clear=True)]
        if api is not None:
            patches.append(mock.patch.object(pin_bump, "GitHub", lambda token: api))
        with contextlib.ExitStack() as stack:
            for patch in patches:
                stack.enter_context(patch)
            stack.enter_context(contextlib.redirect_stdout(out))
            stack.enter_context(contextlib.redirect_stderr(err))
            code = pin_bump.main(argv)
        return code, out.getvalue(), err.getvalue()

    BASE = ["--guide-repo", GUIDE_URL, "--ref", NEW]

    def test_no_project_list_exits_2(self):
        code, out, err = self.run_main(self.BASE, {})
        self.assertEqual(code, 2)
        self.assertIn("empty", err)

    def test_apply_without_a_token_exits_2_before_any_call(self):
        api = FakeGitHub({"org/app": settings()})
        code, _, err = self.run_main(self.BASE + ["--apply"], {"CCGG_WIRED_REPOS": "org/app"}, api)
        self.assertEqual(code, 2)
        self.assertIn("CCGG_PIN_TOKEN", err)
        self.assertEqual(api.calls, [])

    def test_dry_run_exits_0_and_prints_a_count(self):
        api = FakeGitHub({"org/app": settings()})
        code, out, _ = self.run_main(self.BASE, {"CCGG_WIRED_REPOS": "org/app"}, api)
        self.assertEqual(code, 0)
        self.assertIn("checked 1 project(s)", out)
        self.assertNotIn("org/app", out)

    def test_an_overtaken_run_exits_0_and_says_so(self):
        api = FakeGitHub({"org/app": settings()}, guide_tip=OTHER)
        code, out, _ = self.run_main(self.BASE + ["--apply"],
                                     {"CCGG_WIRED_REPOS": "org/app", "CCGG_PIN_TOKEN": "t"}, api)
        self.assertEqual(code, 0)
        self.assertIn("nothing checked", out)
        self.assertEqual(api.writes, [])

    def test_an_error_result_exits_1(self):
        api = FakeGitHub({"org/app": "{ not json"})
        code, out, _ = self.run_main(self.BASE, {"CCGG_WIRED_REPOS": "org/app"}, api)
        self.assertEqual(code, 1)
        self.assertIn("1 error", out)


if __name__ == "__main__":
    unittest.main()
