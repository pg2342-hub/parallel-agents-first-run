"""Weekly issue triage for open-source agent tools.

Reads the open GitHub issues of each repo, asks Claude to sort every issue into a theme, decide whether
the existing docs already answer it, and draft a reply a person can post. Rules run after the model as
guardrails. Then it writes a weekly feedback report for product and engineering.

Nothing is posted anywhere. Drafts are for a person to read, edit and send.

    python -m firstrun.triage --repo imbue-ai/mngr --docs /path/to/mngr \
        --repo imbue-ai/sculptor --docs /path/to/sculptor --out results/triage
"""

from __future__ import annotations

import argparse
import json
import os
import re
import sys
import time
import urllib.request
from collections import Counter
from dataclasses import asdict, dataclass, field
from pathlib import Path

try:
    import anthropic

    API_ERRORS: tuple[type[Exception], ...] = (anthropic.APIError,)
except ImportError:  # the doctor and tests do not need the SDK
    anthropic = None
    API_ERRORS = ()

MODEL = os.environ.get("TRIAGE_MODEL", "claude-opus-5-5")
# USD per million tokens (input, output); used only for the cost line in the report.
PRICES = {"claude-opus-5-5": (4.0, 20.0), "claude-sonnet-5-5": (2.0, 10.0), "claude-haiku-5-5": (0.10, 0.50)}

THEMES = [
    "install and setup",
    "agent types and harnesses",
    "remote hosts and providers",
    "workspaces, git and merging",
    "app UI and UX",
    "performance and reliability",
    "docs gap",
    "feature request",
    "security and permissions",
    "other",
]
OWNERS = ["user success", "engineering", "product"]


@dataclass
class Issue:
    repo: str
    number: int
    title: str
    body: str
    labels: list[str]
    created_at: str
    comments: int
    url: str


@dataclass
class Triage:
    repo: str
    number: int
    title: str
    url: str
    theme: str
    kind: str
    first_run: bool
    docs_answer: bool
    doc_link: str
    owner: str
    summary: str
    draft_reply: str
    guardrail_notes: list[str] = field(default_factory=list)
    seconds: float = 0.0
    cost_usd: float = 0.0


# ---------------------------------------------------------------- GitHub


def fetch_issues(repo: str, token: str | None = None, limit: int = 100, max_pages: int = 10) -> list[Issue]:
    """Open issues (not PRs), paging through the API until `limit` issues or the last page."""
    issues: list[Issue] = []
    for page in range(1, max_pages + 1):
        url = f"https://api.github.com/repos/{repo}/issues?state=open&per_page=100&page={page}"
        req = urllib.request.Request(
            url, headers={"Accept": "application/vnd.github+json", "User-Agent": "first-run-kit"}
        )
        if token:
            req.add_header("Authorization", f"Bearer {token}")
        with urllib.request.urlopen(req, timeout=30) as r:
            data = json.load(r)
        for it in data:
            if "pull_request" in it:  # the issues endpoint also returns PRs
                continue
            issues.append(
                Issue(
                    repo=repo,
                    number=it["number"],
                    title=it["title"],
                    body=(it.get("body") or "")[:4000],
                    labels=[lab["name"] for lab in it.get("labels", [])],
                    created_at=it["created_at"][:10],
                    comments=it.get("comments", 0),
                    url=it["html_url"],
                )
            )
        if len(issues) >= limit or len(data) < 100:
            break
    return issues[:limit]


# ---------------------------------------------------------------- docs index


def docs_index(repo: str, root: Path, max_docs: int = 120) -> list[dict]:
    """List the repo's markdown docs with their first heading, as links the model may cite."""
    out = []
    skip = re.compile(r"(CHANGELOG|UNABRIDGED|/specs/|/changelog/|node_modules|/test|/\.)", re.IGNORECASE)
    for p in sorted(root.rglob("*.md")):
        rel = p.relative_to(root).as_posix()
        if skip.search("/" + rel):
            continue
        head = ""
        try:
            for line in p.read_text(errors="ignore").splitlines():
                if line.startswith("#"):
                    head = line.lstrip("#").strip()
                    break
        except OSError:
            continue
        out.append({"url": f"https://github.com/{repo}/blob/main/{rel}", "title": head or rel})
        if len(out) >= max_docs:
            break
    return out


# ---------------------------------------------------------------- model

SYSTEM = """You triage GitHub issues for open-source developer tools that run AI coding agents in parallel.
You work in user success. For each issue, return only a JSON object with these keys:
theme: one of {themes}
kind: one of "bug", "question", "feature", "docs"
first_run: true if the issue blocks or confuses someone in their first hour (install, setup, first agent)
docs_answer: true only if one of the listed docs already answers it well enough to close the loop
doc_link: the single best URL from the docs list, copied exactly, or "" if none fits
owner: one of {owners} (who should act next)
summary: one plain sentence on what the user hit
draft_reply: 2 to 5 sentences a person could post after checking it. Thank them once, say what you understood,
  point to the doc link if there is one, ask for exactly what is missing to reproduce. Never promise a fix,
  a date, or a release. Never claim you reproduced it. Plain text, no markdown headings."""


def build_prompt(issue: Issue, docs: list[dict] | None = None) -> str:
    """The per-issue part of the request. The docs list lives in the cached system prompt."""
    text = (
        f"Repo: {issue.repo}\nIssue #{issue.number}: {issue.title}\nLabels: {', '.join(issue.labels) or 'none'}\n"
        f"Opened: {issue.created_at}, comments: {issue.comments}\n\nBody:\n{issue.body or '(empty)'}"
    )
    if docs is not None:  # kept for callers that want everything in one message
        text += f"\n\n{docs_block(docs)}"
    return text


def docs_block(docs: list[dict]) -> str:
    return "Docs you may link (copy a URL exactly):\n" + "\n".join(f"- {d['title']}: {d['url']}" for d in docs)


def system_blocks(docs: list[dict]) -> list[dict]:
    """Instructions plus the repo's docs list: identical for every issue in a repo, so it is cached."""
    return [
        {"type": "text", "text": SYSTEM.format(themes=json.dumps(THEMES), owners=json.dumps(OWNERS))},
        {"type": "text", "text": docs_block(docs), "cache_control": {"type": "ephemeral"}},
    ]


def request_params(issue: Issue, docs: list[dict]) -> dict:
    return {
        "model": MODEL,
        "max_tokens": 4000,
        "output_config": {"effort": "low"},  # sorting and short drafts; low effort keeps cost and latency down
        "system": system_blocks(docs),
        "messages": [{"role": "user", "content": build_prompt(issue)}],
    }


def usage_cost(usage, model: str, discount: float = 1.0) -> float:
    """Dollar cost from a usage block: cache writes at 1.25x input, cache reads at 0.1x, batch at 0.5x."""
    pin, pout = PRICES.get(model, PRICES.get(MODEL, (4.0, 20.0)))
    cin = getattr(usage, "cache_creation_input_tokens", 0) or 0
    cread = getattr(usage, "cache_read_input_tokens", 0) or 0
    dollars = usage.input_tokens * pin + cin * pin * 1.25 + cread * pin * 0.1 + usage.output_tokens * pout
    return discount * dollars / 1_000_000


def parse_json(text: str) -> dict:
    m = re.search(r"\{.*\}", text, re.DOTALL)
    if not m:
        raise ValueError("model reply had no JSON object")
    return json.loads(m.group(0))


def call_claude(issue: Issue, docs: list[dict]) -> tuple[dict, float, float]:
    """One issue, answered now (for trying the tool by hand). The weekly run uses run_batch."""
    if anthropic is None:
        raise RuntimeError("pip install 'parallel-agents-first-run[triage]' to run triage")
    client = anthropic.Anthropic()
    t0 = time.time()
    msg = client.beta.messages.create(
        **request_params(issue, docs),
        betas=["server-side-fallback-2026-07-01"],
        fallbacks="default",  # a policy decline is retried on a fallback model inside the same call
    )
    seconds = time.time() - t0
    if msg.stop_reason == "refusal":
        raise RuntimeError("model declined this issue")
    text = "".join(b.text for b in msg.content if getattr(b, "type", "") == "text")
    return parse_json(text), seconds, usage_cost(msg.usage, msg.model)


def run_batch(jobs: list[tuple[str, Issue, list[dict]]], poll: int = 30, max_wait: int = 6 * 3600) -> dict:
    """Every issue in one Message Batch: half price, and the shared system prompt is cached.

    Returns {custom_id: (raw_or_error, cost)}. Errors come back as exceptions so one bad issue
    never stops the week. Batches cannot use server-side fallbacks, so a refusal is held for a person.
    """
    if anthropic is None:
        raise RuntimeError("pip install 'parallel-agents-first-run[triage]' to run triage")
    client = anthropic.Anthropic()
    batch = client.messages.batches.create(
        requests=[{"custom_id": cid, "params": request_params(issue, docs)} for cid, issue, docs in jobs]
    )
    print(f"batch {batch.id}: {len(jobs)} issues submitted")
    waited = 0
    while batch.processing_status != "ended":
        if waited >= max_wait:
            client.messages.batches.cancel(batch.id)
            raise RuntimeError(f"batch {batch.id} did not finish in {max_wait} s")
        time.sleep(poll)
        waited += poll
        batch = client.messages.batches.retrieve(batch.id)
    out: dict = {}
    for res in client.messages.batches.results(batch.id):
        r = res.result
        if r.type != "succeeded":
            out[res.custom_id] = (RuntimeError(f"batch result {r.type}"), 0.0)
            continue
        msg = r.message
        cost = usage_cost(msg.usage, msg.model, discount=0.5)
        if msg.stop_reason == "refusal":
            out[res.custom_id] = (RuntimeError("model declined this issue"), cost)
            continue
        text = "".join(b.text for b in msg.content if getattr(b, "type", "") == "text")
        try:
            out[res.custom_id] = (parse_json(text), cost)
        except (ValueError, json.JSONDecodeError) as e:
            out[res.custom_id] = (e, cost)
    return out


# ---------------------------------------------------------------- guardrails

PROMISE = re.compile(
    r"\b(will be fixed|we('| wi)ll fix|fixed in the next|next release|by (monday|tomorrow|next week)|"
    r"i reproduced|we reproduced|i was able to reproduce)\b",
    re.IGNORECASE,
)


def apply_guardrails(raw: dict, issue: Issue, docs: list[dict]) -> Triage:
    notes = []
    theme = raw.get("theme", "other")
    if theme not in THEMES:
        notes.append(f"theme '{theme}' not in list, set to other")
        theme = "other"
    owner = raw.get("owner", "user success")
    if owner not in OWNERS:
        notes.append(f"owner '{owner}' not in list, set to user success")
        owner = "user success"
    kind = raw.get("kind", "question")
    if kind not in ("bug", "question", "feature", "docs"):
        notes.append(f"kind '{kind}' not allowed, set to question")
        kind = "question"
    valid = {d["url"] for d in docs}
    link = (raw.get("doc_link") or "").strip()
    if link and link not in valid:
        notes.append("doc link not in the docs list, removed")
        link = ""
    docs_answer = bool(raw.get("docs_answer")) and bool(link)
    if raw.get("docs_answer") and not link:
        notes.append("said docs answer it but gave no valid link, set to false")
    draft = (raw.get("draft_reply") or "").strip()
    if PROMISE.search(draft):
        notes.append("draft promised a fix or claimed a repro, held for a person to rewrite")
        draft = ""
    if theme == "security and permissions":
        owner = "engineering"
        if draft:
            notes.append("security issue, draft held for engineering")
        draft = ""
    return Triage(
        repo=issue.repo,
        number=issue.number,
        title=issue.title,
        url=issue.url,
        theme=theme,
        kind=kind,
        first_run=bool(raw.get("first_run")),
        docs_answer=docs_answer,
        doc_link=link,
        owner=owner,
        summary=(raw.get("summary") or "").strip(),
        draft_reply=draft,
        guardrail_notes=notes,
    )


# ---------------------------------------------------------------- report


def build_report(rows: list[Triage], issues_by_repo: dict[str, int], run_date: str) -> dict:
    themes = Counter(r.theme for r in rows)
    return {
        "run_date": run_date,
        "model": MODEL,
        "repos": issues_by_repo,
        "issues": len(rows),
        "by_theme": themes.most_common(),
        "by_owner": Counter(r.owner for r in rows).most_common(),
        "first_run": [asdict(r) for r in rows if r.first_run],
        "docs_answer": [asdict(r) for r in rows if r.docs_answer],
        "feature_requests": [asdict(r) for r in rows if r.kind == "feature"],
        "guardrail_hits": sum(1 for r in rows if r.guardrail_notes),
        "drafts_ready": sum(1 for r in rows if r.draft_reply),
        "cost_usd": round(sum(r.cost_usd for r in rows), 4),
        "mean_seconds": round(sum(r.seconds for r in rows) / max(len(rows), 1), 1),
        "rows": [asdict(r) for r in rows],
    }


def report_markdown(rep: dict) -> str:
    L = [f"# Weekly user feedback report, {rep['run_date']}", ""]
    repos = ", ".join(f"{k} ({v} open issues)" for k, v in rep["repos"].items())
    lead = (
        f"Read {rep['issues']} open issues across {repos}. Model {rep['model']}, "
        f"${rep['cost_usd']:.2f} total, {rep['mean_seconds']} s per issue on average. Nothing was posted."
    )
    L += [lead, ""]
    L += ["## Themes", ""] + [f"- {t}: {n}" for t, n in rep["by_theme"]] + [""]
    L += ["## Blocking new users in their first hour", ""]
    L += [f"- [{r['repo']}#{r['number']}]({r['url']}) {r['summary']}" for r in rep["first_run"]] or ["- none this week"]
    L += ["", "## Already answered by the docs (reply with the link)", ""]
    L += [f"- [{r['repo']}#{r['number']}]({r['url']}) -> {r['doc_link']}" for r in rep["docs_answer"]] or ["- none"]
    L += ["", "## Feature requests for product", ""]
    L += [f"- [{r['repo']}#{r['number']}]({r['url']}) {r['summary']}" for r in rep["feature_requests"]] or ["- none"]
    L += [
        "",
        f"Drafts ready for a person to review: {rep['drafts_ready']}. Guardrail holds: {rep['guardrail_hits']}.",
        "",
    ]
    return "\n".join(L)


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(description="Weekly GitHub issue triage with drafted replies (never posts).")
    ap.add_argument("--repo", action="append", required=True)
    ap.add_argument("--docs", action="append", required=True, help="local checkout for each --repo, same order")
    ap.add_argument("--out", type=Path, default=Path("results/triage"))
    ap.add_argument("--limit", type=int, default=150, help="max issues per repo")
    ap.add_argument("--no-batch", action="store_true", help="answer each issue now at full price instead of batching")
    args = ap.parse_args(argv)
    if len(args.repo) != len(args.docs):
        ap.error("give one --docs per --repo")
    token = os.environ.get("GITHUB_TOKEN")
    rows: list[Triage] = []
    counts = {}
    jobs: list[tuple[str, Issue, list[dict]]] = []
    for i, (repo, root) in enumerate(zip(args.repo, args.docs)):
        docs = docs_index(repo, Path(root))
        issues = fetch_issues(repo, token, args.limit)
        counts[repo] = len(issues)
        jobs += [(f"r{i}-{issue.number}", issue, docs) for issue in issues]
    t0 = time.time()
    if args.no_batch:
        results = {}
        for cid, issue, docs in jobs:
            try:
                raw, _, cost = call_claude(issue, docs)
                results[cid] = (raw, cost)
            except (*API_ERRORS, ValueError, RuntimeError, OSError) as e:
                results[cid] = (e, 0.0)
    else:
        results = run_batch(jobs) if jobs else {}
    per_issue = (time.time() - t0) / max(len(jobs), 1)
    for cid, issue, docs in jobs:
        raw, cost = results.get(cid, (RuntimeError("no result"), 0.0))
        if isinstance(raw, Exception):  # one bad reply should not stop the week
            raw = {"theme": "other", "summary": f"triage failed: {type(raw).__name__}"}
        row = apply_guardrails(raw, issue, docs)
        row.seconds, row.cost_usd = round(per_issue, 1), round(cost, 5)
        rows.append(row)
        print(f"{issue.repo}#{issue.number:<5} {row.theme:<28} owner={row.owner:<12} docs={row.docs_answer}")
    args.out.mkdir(parents=True, exist_ok=True)
    rep = build_report(rows, counts, time.strftime("%Y-%m-%d"))
    (args.out / "report.json").write_text(json.dumps(rep, indent=2))
    (args.out / "report.md").write_text(report_markdown(rep))
    print(f"\n{len(rows)} issues, ${rep['cost_usd']:.2f}, report at {args.out}/report.md")
    return 0


if __name__ == "__main__":
    sys.exit(main())
