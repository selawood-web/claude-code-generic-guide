#!/usr/bin/env python3
"""Move each wired project's guide pin to a given commit, by pull request.

A wired project names the guide commit it trusts in `.claude/settings.json`
(`env.CCGG_REF`), and the session-start hook refuses anything but a 40-hex
commit on the guide's default branch. That guard stays. This tool keeps the pin
fresh without weakening it: for every project whose pin is behind, it opens one
pull request that moves the pin, and the project's owner merges it (feature
F007).

    python .github/scripts/pin_bump.py --guide-repo <url> --ref <40-hex>            # dry run
    python .github/scripts/pin_bump.py --guide-repo <url> --ref <40-hex> --apply    # open PRs

The project list comes from --repos or the CCGG_WIRED_REPOS environment
variable: `owner/name` entries separated by commas or whitespace. The token
comes from the CCGG_PIN_TOKEN environment variable only, never from argv.

Without --apply nothing is written anywhere. Project names are replaced by
"project N" in the output unless --show-names is given, because the report of a
run in a public repository is public and the list may name private ones.

The target must still be the tip of the guide's default branch. A run for a
commit that a later merge has overtaken does nothing, so re-running an old job
cannot move a pull request backwards.

Exit status: 0 when every project was handled (current, behind, pending, opened,
updated or skipped with a reason) or the run was overtaken, 1 when any project
failed unexpectedly — a rejected token included — and 2 on bad input, including
an empty project list: a run that checked nothing is not a pass.
"""
from __future__ import annotations

import argparse
import base64
import json
import os
import re
import sys
import urllib.error
import urllib.request
from dataclasses import dataclass

API_ROOT = "https://api.github.com"
SETTINGS_PATH = ".claude/settings.json"
BRANCH = "ccgg/pin-bump"
SHA_RE = re.compile(r"^[0-9a-f]{40}$")
REPO_RE = re.compile(r"^[A-Za-z0-9][A-Za-z0-9-]{0,38}/[A-Za-z0-9._-]{1,100}$")
GITHUB_URL_RE = re.compile(r"^(?:https://github\.com/|git@github\.com:)([^/\s]+/[^/\s]+?)(?:\.git)?/?$")

# Outcomes that are a decision, not a failure. "error" is the only one that
# fails the run.
HANDLED = ("current", "behind", "pending", "opened", "updated", "skipped")


class Superseded(Exception):
    """The target commit is no longer the tip of the guide's default branch."""


class ApiError(Exception):
    """A GitHub API call that did not return 2xx. Carries the status only:
    a response body can quote a private repository's name."""

    def __init__(self, status: int):
        super().__init__(f"HTTP {status}")
        self.status = status


@dataclass
class Result:
    repo: str
    status: str
    reason: str = ""


def is_sha(value: object) -> bool:
    return isinstance(value, str) and bool(SHA_RE.match(value))


def parse_repos(text: str) -> list[str]:
    """`owner/name` entries from a comma- or whitespace-separated string.

    Raises ValueError on any entry that is not a plain repository slug, so a
    typo fails the run instead of silently shrinking the list.
    """
    if not isinstance(text, str):
        raise TypeError("text must be a string")
    repos: list[str] = []
    for entry in re.split(r"[\s,]+", text.strip()):
        if not entry:
            continue
        if not REPO_RE.match(entry) or ".." in entry:
            raise ValueError("an entry in the project list is not an owner/name slug")
        if entry not in repos:
            repos.append(entry)
    return repos


def repo_slug(url: object) -> str | None:
    """`owner/name`, lower-cased, from a GitHub URL; None for anything else."""
    if not isinstance(url, str):
        return None
    match = GITHUB_URL_RE.match(url.strip())
    return match.group(1).lower() if match else None


def read_pin(settings_text: str) -> tuple[str | None, str | None]:
    """(CCGG_REPO, CCGG_REF) from a settings file's text; None where absent.

    Raises ValueError when the text is not a JSON object.
    """
    try:
        data = json.loads(settings_text)
    except json.JSONDecodeError as exc:
        raise ValueError("settings file is not valid JSON") from exc
    if not isinstance(data, dict):
        raise ValueError("settings file is not a JSON object")
    env = data.get("env")
    if not isinstance(env, dict):
        return None, None
    repo, ref = env.get("CCGG_REPO"), env.get("CCGG_REF")
    return (repo if isinstance(repo, str) else None, ref if isinstance(ref, str) else None)


def replace_pin(settings_text: str, old: str, new: str) -> str:
    """The settings text with the pin moved, every other byte untouched.

    A text replacement, not a JSON round trip, so the project's formatting and
    key order survive. The old commit must appear exactly once: zero means the
    edit would do nothing, two means it would change something else as well.
    """
    if not (is_sha(old) and is_sha(new)):
        raise ValueError("both pins must be 40-hex commits")
    quoted = f'"{old}"'
    count = settings_text.count(quoted)
    if count != 1:
        raise ValueError(f"expected the old pin exactly once in the settings file, found {count}")
    updated = settings_text.replace(quoted, f'"{new}"')
    if read_pin(updated)[1] != new:
        raise ValueError("the replacement did not land on env.CCGG_REF")
    return updated


class GitHub:
    """The handful of REST calls this tool makes. Tests replace `request`."""

    def __init__(self, token: str | None, api_root: str = API_ROOT):
        self.token = token
        self.api_root = api_root

    def request(self, method: str, path: str, body: dict | None = None) -> dict | list:
        data = json.dumps(body).encode("utf-8") if body is not None else None
        req = urllib.request.Request(self.api_root + path, data=data, method=method)
        req.add_header("Accept", "application/vnd.github+json")
        req.add_header("X-GitHub-Api-Version", "2022-11-28")
        req.add_header("User-Agent", "ccgg-pin-bump")
        if self.token:
            req.add_header("Authorization", f"Bearer {self.token}")
        if data is not None:
            req.add_header("Content-Type", "application/json")
        try:
            with urllib.request.urlopen(req, timeout=30) as resp:
                raw = resp.read()
        except urllib.error.HTTPError as exc:
            raise ApiError(exc.code) from None
        except OSError:
            # URLError, a timeout while reading, a reset connection: all "no answer".
            raise ApiError(0) from None
        return json.loads(raw) if raw else {}


def pr_body(guide_slug: str, old: str, new: str) -> str:
    return (
        f"Moves this project's guide pin (`CCGG_REF` in `{SETTINGS_PATH}`) from "
        f"`{old[:7]}` to `{new[:7]}`.\n\n"
        f"What changed in the guide: https://github.com/{guide_slug}/compare/{old}...{new}\n\n"
        "Only the pin changes here. The guide's files reach this project at its next "
        "session start, when the sync hook follows the new pin.\n\n"
        "Opened by the guide's pin job. Nothing merges this automatically."
    )


def handle_repo(api: GitHub, repo: str, guide_slug: str, ref: str, apply: bool) -> Result:
    """Bring one project's pin to `ref`, or say why not. Never raises."""
    try:
        return _handle_repo(api, repo, guide_slug, ref, apply)
    except ApiError as exc:
        return Result(repo, "error", f"GitHub API call failed (HTTP {exc.status})")
    except Exception as exc:  # one project's surprise must not hide the others
        # The type only: a message can quote a file's contents or a repository name.
        return Result(repo, "error", f"unexpected {type(exc).__name__}")


def _handle_repo(api: GitHub, repo: str, guide_slug: str, ref: str, apply: bool) -> Result:
    try:
        info = api.request("GET", f"/repos/{repo}")
    except ApiError as exc:
        # 404 is how GitHub answers for a repository the token cannot see.
        # 401 and 403 are a rejected token or a rate limit: the run is broken,
        # and calling that a skip would keep a dead job green.
        if exc.status == 404:
            return Result(repo, "skipped", "no access to the repository (HTTP 404)")
        raise
    default = info.get("default_branch") if isinstance(info, dict) else None
    if not isinstance(default, str) or not default:
        return Result(repo, "error", "the repository reports no default branch")

    # Everything below reads and builds on this one commit, so a change merged
    # in the project while the tool runs cannot be undone by the pull request.
    try:
        head = api.request("GET", f"/repos/{repo}/git/ref/heads/{default}")
    except ApiError as exc:
        if exc.status in (404, 409):   # 409 is GitHub's answer for an empty repository
            return Result(repo, "skipped", "the repository has no commits on its default branch")
        raise
    base_sha = head["object"]["sha"]
    try:
        item = api.request("GET", f"/repos/{repo}/contents/{SETTINGS_PATH}?ref={base_sha}")
    except ApiError as exc:
        if exc.status == 404:
            return Result(repo, "skipped", f"no {SETTINGS_PATH} on the default branch")
        raise
    if not isinstance(item, dict) or item.get("encoding") != "base64":
        return Result(repo, "error", f"{SETTINGS_PATH} could not be read as a file")
    try:
        text = base64.b64decode(item.get("content", "")).decode("utf-8")
    except ValueError:
        return Result(repo, "error", f"{SETTINGS_PATH} is not UTF-8 text")

    try:
        pin_repo, pin_ref = read_pin(text)
    except ValueError as exc:
        return Result(repo, "error", str(exc))
    if pin_repo is None or pin_ref is None:
        return Result(repo, "skipped", "not wired: no CCGG_REPO and CCGG_REF")
    if repo_slug(pin_repo) != guide_slug:
        return Result(repo, "skipped", "wired to a different guide")
    if pin_ref == ref:
        return Result(repo, "current")
    if not is_sha(pin_ref):
        return Result(repo, "skipped", "its pin is not a 40-hex commit; fix it by hand")

    # Only ever move a pin forward along the guide's default branch. A pin
    # that is ahead, or on a commit the target does not contain, is left for
    # a person.
    try:
        compare = api.request("GET", f"/repos/{guide_slug}/compare/{pin_ref}...{ref}")
    except ApiError as exc:
        if exc.status == 404:
            return Result(repo, "skipped", "its pin is not a commit the guide knows; move it by hand")
        raise
    relation = compare.get("status") if isinstance(compare, dict) else None
    if relation != "ahead":
        return Result(repo, "skipped", f"the target is not ahead of its pin ({relation}); move it by hand")

    try:
        updated = replace_pin(text, pin_ref, ref)
    except ValueError as exc:
        return Result(repo, "error", str(exc))

    if not apply:
        return Result(repo, "behind", f"would move {pin_ref[:7]} to {ref[:7]}")

    try:
        return open_or_update(api, repo, default, base_sha, updated, guide_slug, pin_ref, ref)
    except ApiError as exc:
        if exc.status == 403:
            return Result(repo, "skipped", "the token may not write to the repository (HTTP 403)")
        raise


def open_or_update(api: GitHub, repo: str, default: str, base_sha: str, updated: str,
                   guide_slug: str, old: str, new: str) -> Result:
    """Put the moved pin on the tool's own branch and make sure one PR is open."""
    owner = repo.split("/", 1)[0]
    title = f"chore(ccgg): move the guide pin to {new[:7]}"
    body = pr_body(guide_slug, old, new)
    existing = api.request("GET", f"/repos/{repo}/pulls?state=open&head={owner}:{BRANCH}")
    pull = existing[0] if isinstance(existing, list) and existing else None

    try:
        api.request("GET", f"/repos/{repo}/git/ref/heads/{BRANCH}")
        branch_exists = True
    except ApiError as exc:
        if exc.status != 404:
            raise
        branch_exists = False

    if pull is not None and branch_exists:
        on_branch = api.request("GET", f"/repos/{repo}/contents/{SETTINGS_PATH}?ref={BRANCH}")
        if base64.b64decode(on_branch.get("content", "")).decode("utf-8") == updated:
            return Result(repo, "pending", f"a pull request already moves {old[:7]} to {new[:7]}")

    # One commit on top of the default branch's head, and the branch pointed
    # straight at it. The branch is never set to the default branch's own commit,
    # even for a moment: GitHub closes an open pull request whose head has
    # nothing its base lacks, and the next run would open a second one.
    blob = api.request("POST", f"/repos/{repo}/git/blobs", {
        "content": base64.b64encode(updated.encode("utf-8")).decode("ascii"), "encoding": "base64"})
    parent = api.request("GET", f"/repos/{repo}/git/commits/{base_sha}")
    tree = api.request("POST", f"/repos/{repo}/git/trees", {
        "base_tree": parent["tree"]["sha"],
        "tree": [{"path": SETTINGS_PATH, "mode": "100644", "type": "blob", "sha": blob["sha"]}]})
    commit = api.request("POST", f"/repos/{repo}/git/commits", {
        "message": title, "tree": tree["sha"], "parents": [base_sha]})
    if branch_exists:
        # ccgg/pin-bump belongs to this tool, so replacing what it held is safe.
        api.request("PATCH", f"/repos/{repo}/git/refs/heads/{BRANCH}", {"sha": commit["sha"], "force": True})
    else:
        api.request("POST", f"/repos/{repo}/git/refs", {"ref": f"refs/heads/{BRANCH}", "sha": commit["sha"]})

    if pull is not None:
        api.request("PATCH", f"/repos/{repo}/pulls/{pull['number']}", {"title": title, "body": body})
        return Result(repo, "updated", f"existing pull request now moves {old[:7]} to {new[:7]}")
    api.request("POST", f"/repos/{repo}/pulls", {"title": title, "body": body, "head": BRANCH, "base": default})
    return Result(repo, "opened", f"pull request moves {old[:7]} to {new[:7]}")


def report(results: list[Result], show_names: bool) -> list[str]:
    lines = []
    for index, result in enumerate(results, start=1):
        name = result.repo if show_names else f"project {index}"
        tail = f" — {result.reason}" if result.reason else ""
        lines.append(f"{name}: {result.status}{tail}")
    counts = {status: sum(1 for r in results if r.status == status) for status in (*HANDLED, "error")}
    summary = ", ".join(f"{count} {status}" for status, count in counts.items() if count)
    lines.append(f"checked {len(results)} project(s): {summary}")
    return lines


def run(api: GitHub, repos: list[str], guide_url: str, ref: str, apply: bool) -> list[Result]:
    guide_slug = repo_slug(guide_url)
    if guide_slug is None:
        raise ValueError("--guide-repo must be a github.com repository URL")
    if not is_sha(ref):
        raise ValueError("--ref must be a 40-hex commit")
    if not repos:
        raise ValueError("the project list is empty — nothing would be checked")
    try:
        info = api.request("GET", f"/repos/{guide_slug}")
        tip = api.request("GET", f"/repos/{guide_slug}/git/ref/heads/{info['default_branch']}")
    except ApiError as exc:
        raise ValueError(f"the guide repository could not be read (HTTP {exc.status})") from None
    if tip["object"]["sha"] != ref:
        raise Superseded()
    return [handle_repo(api, repo, guide_slug, ref, apply) for repo in repos]


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("--guide-repo", required=True, help="the guide's github.com URL")
    parser.add_argument("--ref", required=True, help="the 40-hex guide commit to pin")
    parser.add_argument("--repos", default=None, help="owner/name list; default: $CCGG_WIRED_REPOS")
    parser.add_argument("--apply", action="store_true", help="open or update pull requests")
    parser.add_argument("--show-names", action="store_true", help="print project names in the report")
    args = parser.parse_args(argv)

    try:
        repos = parse_repos(args.repos if args.repos is not None else os.environ.get("CCGG_WIRED_REPOS", ""))
        token = os.environ.get("CCGG_PIN_TOKEN") or None
        if args.apply and not token:
            raise ValueError("--apply needs CCGG_PIN_TOKEN in the environment")
        results = run(GitHub(token), repos, args.guide_repo, args.ref, args.apply)
    except Superseded:
        print("pin-bump: the target is no longer the tip of the guide's default branch — "
              "nothing checked; the run for the newer commit does the work")
        return 0
    except ValueError as exc:
        print(f"pin-bump: {exc}", file=sys.stderr)
        return 2

    for line in report(results, args.show_names):
        print(line)
    return 1 if any(r.status == "error" for r in results) else 0


if __name__ == "__main__":
    sys.exit(main())
