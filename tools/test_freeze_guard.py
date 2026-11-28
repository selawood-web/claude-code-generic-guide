#!/usr/bin/env python3
"""The freeze-guard hook (F004), run for real against the input shapes measured live.

Run: python -m unittest discover -s tools -p "test_*.py"

Payload shapes are the ones the 2026-11-28 canary logged in the desktop app
(decisions/2026-11-27-f004-freeze-architecture.md, *Canary results*). Paths are
passed in the platform's own form, so on Windows they arrive as C:\\... exactly as
the product sends them. Needs a bash; skipped where it is missing. Stdlib only.
"""

import json
import os
import shutil
import subprocess
import sys
import tempfile
import unittest

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import audit_env  # noqa: E402  (the bash that runs shell code; never the WSL launcher)

BASH = audit_env.bash_path()

HERE = os.path.dirname(os.path.abspath(__file__))
GUIDE = os.path.dirname(HERE)
HOOK = os.path.join(GUIDE, ".claude", "hooks", "freeze-guard.sh")


@unittest.skipUnless(shutil.which("bash"), "needs bash")
class FreezeGuardTests(unittest.TestCase):

    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory(prefix="ccgg-freeze-")
        self.project = os.path.join(self.tmp.name, "proj")
        for d in ("app/web/src", "app/api", "app/webapp"):
            os.makedirs(os.path.join(self.project, *d.split("/")))
        with open(os.path.join(self.project, "README.md"), "w") as fh:
            fh.write("x")
        self.env = dict(os.environ, TMPDIR=os.path.join(self.tmp.name, "state"),
                        CLAUDE_PROJECT_DIR=self.project)
        self.env.pop("CCGG_FREEZE_GUARD", None)
        os.makedirs(self.env["TMPDIR"])

    def tearDown(self):
        self.tmp.cleanup()

    def p(self, rel):
        return os.path.join(self.project, *rel.split("/"))

    def run_hook(self, payload, raw=None, **env):
        return subprocess.run([BASH, HOOK], input=raw if raw is not None else json.dumps(payload),
                              capture_output=True, text=True, encoding="utf-8",
                              env=dict(self.env, **env))

    def command(self, name, args="", session="s-1"):
        return self.run_hook({
            "session_id": session, "cwd": self.project, "permission_mode": "auto",
            "hook_event_name": "UserPromptExpansion", "expansion_type": "slash_command",
            "command_name": name, "command_args": args, "command_source": "projectSettings",
            "prompt": f"/{name} {args}".strip()})

    def edit(self, path, tool="Edit", key="file_path", session="s-1"):
        tool_input = {key: path, "old_string": "a", "new_string": "b"}
        if tool == "NotebookEdit":
            tool_input = {key: path, "cell_id": "c1", "new_source": "x = 2"}
        return self.run_hook({
            "session_id": session, "cwd": self.project, "hook_event_name": "PreToolUse",
            "tool_name": tool, "tool_input": tool_input, "tool_use_id": "toolu_1"})

    def frozen(self, args="app/web"):
        r = self.command("freeze", args)
        self.assertEqual(r.returncode, 0, r.stderr)
        return r

    # --- setting the freeze -----------------------------------------------------

    def test_freeze_reports_the_directory_to_claude(self):
        r = self.frozen()
        self.assertIn("freeze-guard: this session is now frozen to app/web.", r.stdout)
        self.assertEqual(r.stderr, "")

    def test_freeze_accepts_a_quoted_or_padded_or_trailing_slash_directory(self):
        for args in ('"app/web"', "  app/web  ", "app/web/", "./app/web"):
            with self.subTest(args=args):
                r = self.command("freeze", args)
                self.assertEqual(r.returncode, 0, r.stderr)
                self.assertIn("frozen to app/web.", r.stdout)

    def test_refreezing_names_the_old_directory(self):
        self.frozen()
        r = self.command("freeze", "app/api")
        self.assertIn("frozen to app/api (it was app/web)", r.stdout)
        self.assertEqual(self.edit(self.p("app/web/a.ts")).returncode, 2)

    def test_a_bad_directory_is_refused_and_nothing_is_frozen(self):
        for args, why in (("app/nope", "not an existing directory"),
                          ("README.md", "not an existing directory"),
                          ("..", "outside this project"),
                          ("app/../..", "outside this project"),
                          (".", "whole project")):
            with self.subTest(args=args):
                r = self.command("freeze", args)
                self.assertEqual(r.returncode, 2)
                self.assertIn(why, r.stderr)
                self.assertEqual(r.stdout, "")
                self.assertEqual(self.edit(self.p("app/api/b.ts")).returncode, 0)

    def test_bare_freeze_reports_the_state(self):
        self.assertIn("nothing is frozen", self.command("freeze").stdout)
        self.frozen()
        self.assertIn("frozen to app/web", self.command("freeze").stdout)

    def test_other_commands_are_ignored(self):
        r = self.command("flush", "app/web")
        self.assertEqual((r.returncode, r.stdout, r.stderr), (0, "", ""))
        self.assertEqual(self.edit(self.p("app/api/b.ts")).returncode, 0)

    # --- the guard ---------------------------------------------------------------

    def test_with_no_freeze_every_edit_passes_silently(self):
        r = self.edit(self.p("app/api/b.ts"))
        self.assertEqual((r.returncode, r.stdout, r.stderr), (0, "", ""))

    def test_an_edit_inside_lands(self):
        self.frozen()
        for path in ("app/web/src/a.ts", "app/web/new/deep/file.ts", "app/web"):
            with self.subTest(path=path):
                r = self.edit(self.p(path))
                self.assertEqual((r.returncode, r.stderr), (0, ""))

    def test_an_edit_outside_is_refused_with_both_names(self):
        self.frozen()
        r = self.edit(self.p("app/api/b.ts"))
        self.assertEqual(r.returncode, 2)
        self.assertIn("frozen to app/web", r.stderr)
        self.assertIn("app/api/b.ts is outside it", r.stderr)

    def test_every_guarded_tool_is_refused_outside(self):
        self.frozen()
        for tool, key in (("Write", "file_path"), ("Edit", "file_path"),
                          ("MultiEdit", "file_path"), ("NotebookEdit", "notebook_path")):
            with self.subTest(tool=tool):
                self.assertEqual(self.edit(self.p("app/api/n.ipynb"), tool, key).returncode, 2)
                self.assertEqual(self.edit(self.p("app/web/n.ipynb"), tool, key).returncode, 0)

    def test_escapes_and_lookalikes_are_refused(self):
        self.frozen()
        for path in ("app/web/../api/b.ts", "app/webapp/x.ts", "app/web/src/../../api/b.ts",
                     "README.md"):
            with self.subTest(path=path):
                self.assertEqual(self.edit(self.p(path)).returncode, 2)

    def test_a_relative_path_is_anchored_at_the_project(self):
        self.frozen()
        self.assertEqual(self.edit("app/web/a.ts").returncode, 0)
        self.assertEqual(self.edit("app/api/a.ts").returncode, 2)

    def test_backslash_paths_are_read_as_paths(self):
        self.frozen()
        inside = self.p("app/web/a.ts").replace("/", "\\")
        outside = self.p("app/api/a.ts").replace("/", "\\")
        self.assertEqual(self.edit(inside).returncode, 0)
        self.assertEqual(self.edit(outside).returncode, 2)

    @unittest.skipUnless(os.name == "nt", "drive letters exist only on Windows")
    def test_drive_letter_case_does_not_matter(self):
        self.frozen()
        path = self.p("app/web/a.ts")
        flipped = (path[0].swapcase() + path[1:]) if path[1] == ":" else path
        self.assertEqual(self.edit(flipped).returncode, 0)

    def test_a_symlink_out_of_the_directory_is_refused(self):
        link = self.p("app/web/out")
        try:
            os.symlink(self.p("app/api"), link, target_is_directory=True)
        except (OSError, NotImplementedError) as exc:
            self.skipTest(f"cannot create a symlink here: {exc}")
        self.frozen()
        self.assertEqual(self.edit(os.path.join(link, "b.ts")).returncode, 2)

    def test_an_escaped_quote_cannot_cut_the_path_short(self):
        self.frozen()
        sneaky = self.p("app/web") + '/x"/../../api/b.ts'
        self.assertEqual(self.edit(sneaky).returncode, 2)

    def test_an_unreadable_path_is_refused_while_frozen(self):
        self.frozen()
        r = self.run_hook({"session_id": "s-1", "hook_event_name": "PreToolUse",
                           "tool_name": "Write", "tool_input": {"content": "x"}})
        self.assertEqual(r.returncode, 2)
        self.assertIn("could not be read", r.stderr)
        # A \\u escape is a form the guard will not guess at.
        r = self.run_hook(None, raw='{"session_id":"s-1","hook_event_name":"PreToolUse",'
                                    '"tool_name":"Edit","tool_input":{"file_path":"app/web/\\u0061.ts"}}')
        self.assertEqual(r.returncode, 2)

    # --- scope and lifecycle -----------------------------------------------------

    def test_another_session_is_not_frozen(self):
        self.frozen()
        self.assertEqual(self.edit(self.p("app/api/b.ts"), session="s-2").returncode, 0)

    def test_unfreeze_lifts_it(self):
        self.frozen()
        r = self.command("unfreeze")
        self.assertEqual(r.returncode, 0)
        self.assertIn("unfrozen", r.stdout)
        self.assertIn("app/web", r.stdout)
        self.assertEqual(self.edit(self.p("app/api/b.ts")).returncode, 0)
        self.assertIn("nothing was frozen", self.command("unfreeze").stdout)

    def test_the_off_switch_disables_it(self):
        self.frozen()
        r = self.run_hook({"session_id": "s-1", "hook_event_name": "PreToolUse",
                           "tool_name": "Edit", "tool_input": {"file_path": self.p("app/api/b.ts")}},
                          CCGG_FREEZE_GUARD="off")
        self.assertEqual(r.returncode, 0)

    def test_garbage_input_passes_silently(self):
        for raw in ("", "not json", '{"hook_event_name":"PreToolUse"}', "{}"):
            with self.subTest(raw=raw):
                r = self.run_hook(None, raw=raw)
                self.assertEqual((r.returncode, r.stdout, r.stderr), (0, "", ""))

    # --- wiring ------------------------------------------------------------------

    def test_settings_register_both_branches(self):
        with open(os.path.join(GUIDE, ".claude", "settings.json"), encoding="utf-8") as fh:
            hooks = json.load(fh)["hooks"]
        cmd = '"$CLAUDE_PROJECT_DIR"/.claude/hooks/freeze-guard.sh'

        def matchers(event):
            return [g.get("matcher") for g in hooks.get(event, [])
                    if any(h.get("command") == cmd for h in g["hooks"])]

        self.assertEqual(matchers("PreToolUse"), ["Edit|Write|MultiEdit|NotebookEdit"])
        self.assertEqual(matchers("UserPromptExpansion"), ["freeze|unfreeze"])

    def test_skills_cannot_be_invoked_by_claude(self):
        for name in ("freeze", "unfreeze"):
            with open(os.path.join(GUIDE, ".claude", "skills", name, "SKILL.md"), encoding="utf-8") as fh:
                head = fh.read().split("---")[1]
            self.assertIn("disable-model-invocation: true", head)


if __name__ == "__main__":
    unittest.main()
