#!/usr/bin/env python3
"""Post or update the one status comment on a PR.

The comment is rebuilt from the API on every run, so runs that finish out of
order cannot undo each other. Details come from "pr-status-*" artifacts that
the checks upload. Exit codes: 0 = done or nothing to do, 2 = API error.
"""
import argparse
import io
import json
import os
import re
import sys
import urllib.error
import urllib.request
import zipfile
from datetime import datetime, timezone

MARKER = "<!-- pr-status -->"
BOT = "github-actions[bot]"
NOTE_PREFIX = "pr-status-"
NOTE_LIMIT = 12000      # characters kept from each note
BODY_LIMIT = 65000      # GitHub rejects comments over 65536 characters
ZIP_LIMIT = 1 << 20     # a note artifact is a few KB; never read more than 1 MB
# Workflows are matched by file, as a run's name can change.
DOCS_WORKFLOW = ".github/workflows/deploy-docs.yml"
LOADER_WORKFLOW = ".github/workflows/loader-integration.yml"
DOCS_NOTE = "Please verify your content renders correctly"
ABI_NOTE = "⚠️ ABI check failed. A reviewer approves with `abi-failure-approved`"

# One row per published output: (title, workflow, artifact name).
# A None artifact means the row links to the GitHub Pages preview.
OUTPUTS = [
    ("📚 HTML Preview", DOCS_WORKFLOW, None),
    ("🧾 Header diff", LOADER_WORKFLOW, "Level Zero Header Diff"),
    ("🧾 RST diff", LOADER_WORKFLOW, "Level Zero RST Diff"),
    ("🧾 HTML diff", LOADER_WORKFLOW, "Level Zero HTML Diff"),
    ("🧾 Loader diff", LOADER_WORKFLOW, "Level Zero Loader Diff"),
    ("🧩 ABI report", LOADER_WORKFLOW, "abi-report"),
]
FAILED = {"failure", "timed_out", "startup_failure"}
UPDATED_RE = re.compile(r"^_Updated .*_$", re.MULTILINE)


class NoRedirect(urllib.request.HTTPRedirectHandler):
    def redirect_request(self, *args, **kwargs):
        return None


class Api:
    def __init__(self, repo, token):
        root = os.environ.get("GITHUB_API_URL", "https://api.github.com")
        self.base = f"{root}/repos/{repo}"
        self.headers = {
            "Authorization": f"Bearer {token}",
            "Accept": "application/vnd.github+json",
            "X-GitHub-Api-Version": "2022-11-28",
        }

    def call(self, path, method="GET", body=None):
        data = json.dumps(body).encode() if body is not None else None
        req = urllib.request.Request(self.base + path, data=data, method=method,
                                     headers=self.headers)
        with urllib.request.urlopen(req, timeout=30) as r:
            return json.load(r)

    def pages(self, path, key=None):
        sep = "&" if "?" in path else "?"
        items, page = [], 1
        while True:
            batch = self.call(f"{path}{sep}per_page=100&page={page}")
            batch = batch[key] if key else batch
            items += batch
            if len(batch) < 100:
                return items
            page += 1

    def download(self, path):
        # The API redirects to blob storage, which must not receive our token.
        req = urllib.request.Request(self.base + path, headers=self.headers)
        try:
            urllib.request.build_opener(NoRedirect).open(req, timeout=30)
            raise RuntimeError(f"{path}: expected a redirect")
        except urllib.error.HTTPError as e:
            if e.code not in (301, 302, 303, 307, 308):
                raise
            location = e.headers["Location"]
        with urllib.request.urlopen(location, timeout=60) as r:
            return r.read(ZIP_LIMIT)


def find_pr(api, sha, number):
    if number:
        return api.call(f"/pulls/{number}")
    # workflow_run lists no PRs for fork branches, so match on the head commit.
    for pr in api.pages("/pulls?state=open"):
        if pr["head"]["sha"] == sha:
            return pr
    return None


def latest_runs(api, sha):
    latest = {}
    for run in api.pages(f"/actions/runs?head_sha={sha}&event=pull_request", "workflow_runs"):
        path = run["path"].split("@")[0]
        if path not in latest or run["id"] > latest[path]["id"]:
            latest[path] = run
    return latest


def cell(text):
    return text.replace("|", "\\|").replace("\n", " ")


def read_note(api, artifact):
    try:
        with zipfile.ZipFile(io.BytesIO(api.download(f"/actions/artifacts/{artifact['id']}/zip"))) as z:
            parts = [z.read(n).decode("utf-8", "replace") for n in sorted(z.namelist())
                     if n.endswith(".md")]
    except (urllib.error.URLError, zipfile.BadZipFile, RuntimeError) as e:
        return f"_Could not read `{artifact['name']}`: {e}_"
    note = "\n\n".join(p.strip() for p in parts).replace(MARKER, "")
    if len(note) > NOTE_LIMIT:
        note = note[:NOTE_LIMIT] + "\n\n_…cut short. See the run for the full report._"
    return note


def pages_url(api):
    try:
        return api.call("/pages")["html_url"]
    except urllib.error.URLError:
        return None


def artifacts(api, run):
    if run["status"] != "completed":
        return {}
    return {a["name"]: a for a in api.pages(f"/actions/runs/{run['id']}/artifacts", "artifacts")
            if not a["expired"]}


def link_text(run, found, link):
    """What the Link cell shows for one output of a run."""
    if not run:
        return "🕒 waiting"
    if run["status"] != "completed":
        return "⏳ building"
    if found:
        return link
    return "no change" if run["conclusion"] == "success" else "❌ not built, see the CI Log"


def build_body(api, pr, runs):
    arts = {name: artifacts(api, run) for name, run in runs.items()}
    base = pages_url(api)
    rows = []
    for title, workflow, art_name in OUTPUTS:
        run = runs.get(workflow)
        found = arts.get(workflow, {})
        note = ""
        if art_name is None:
            ok = bool(run) and run.get("conclusion") == "success" and base
            pr_link = f"[This PR (pr-{pr['number']})]({base}pr-{pr['number']}/)" if base else ""
            link = link_text(run, ok, pr_link)
            if base:
                link += f" · [master]({base}master/)"
            note = DOCS_NOTE
        else:
            art = found.get(art_name)
            link = link_text(run, art, art and f"[{cell(art_name)}]({run['html_url']}/artifacts/{art['id']})")
            if art_name == "abi-report" and f"{NOTE_PREFIX}loader-integration" in found:
                note = ABI_NOTE
        source = f"[CI Log]({run['html_url']})" if run else ""
        rows.append(f"| {title} | {link} | {note} | {source} |")

    # Error text from the checks, as sections that open on click.
    details = []
    for path, run in sorted(runs.items()):
        if path == LOADER_WORKFLOW:
            continue  # its note is the ABI row note
        for art_name, art in sorted(arts[path].items()):
            if art_name.startswith(NOTE_PREFIX):
                failed = run["conclusion"] in FAILED
                details.append(f"<details{' open' if failed else ''}><summary>"
                               f"{'❌' if failed else '⚠️'} {cell(run['name'])}</summary>\n\n"
                               f"{read_note(api, art)}\n\n</details>")

    now = datetime.now(timezone.utc).strftime("%Y-%m-%d %H:%M UTC")
    # <sub> keeps the commit note small on the heading line
    lines = [MARKER, f"### PR status <sub>Commit <code>{pr['head']['sha'][:9]}</code>. "
             "This comment updates itself on each push.</sub>", "",
             "| Output | Link | Note | Source |", "|---|---|---|---|", *rows]
    tail = ["", f"_Updated {now}_"]
    body = "\n".join(lines + ([""] + details if details else []) + tail)
    if len(body) > BODY_LIMIT:
        body = "\n".join(lines + ["", "_Details are too long for one comment. See the CI Logs._"] + tail)
    return body


def main():
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("--repo", required=True, help="owner/name")
    ap.add_argument("--sha", help="head commit of the run that triggered this")
    ap.add_argument("--pr", type=int, help="PR number (skips the lookup by --sha)")
    ap.add_argument("--dry-run", action="store_true", help="print the comment, change nothing")
    args = ap.parse_args()
    if not (args.sha or args.pr):
        ap.error("give --sha or --pr")

    api = Api(args.repo, os.environ["GH_TOKEN"])
    try:
        pr = find_pr(api, args.sha, args.pr)
        if not pr or pr["state"] != "open":
            print("No open PR has this commit as its head; a newer push will update the comment.")
            return 0
        runs = latest_runs(api, pr["head"]["sha"])
        body = build_body(api, pr, runs)
        if args.dry_run:
            print(body)
            return 0

        comments = api.pages(f"/issues/{pr['number']}/comments")
        mine = next((c for c in comments
                     if c["user"]["login"] == BOT and c["body"].startswith(MARKER)), None)
        if mine and UPDATED_RE.sub("", mine["body"]) == UPDATED_RE.sub("", body):
            print("No change.")
        elif mine:
            api.call(f"/issues/comments/{mine['id']}", "PATCH", {"body": body})
            print(f"Updated {mine['html_url']}")
        elif runs:
            new = api.call(f"/issues/{pr['number']}/comments", "POST", {"body": body})
            print(f"Created {new['html_url']}")
    except urllib.error.URLError as e:
        print(f"::error::GitHub API call failed: {e}", file=sys.stderr)
        return 2
    return 0


if __name__ == "__main__":
    sys.exit(main())
