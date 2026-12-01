from firstrun import triage as t

DOCS = [{"url": "https://github.com/o/r/blob/main/docs/faq.md", "title": "FAQ"}]
ISSUE = t.Issue("o/r", 7, "Install fails", "body", [], "2026-11-30", 0, "https://github.com/o/r/issues/7")


def test_parse_json_from_wrapped_text():
    assert t.parse_json('Sure:\n{"theme": "other", "kind": "bug"}\n') == {"theme": "other", "kind": "bug"}


def test_guardrails_keep_valid_row():
    row = t.apply_guardrails(
        {
            "theme": "install and setup",
            "kind": "bug",
            "first_run": True,
            "docs_answer": True,
            "doc_link": DOCS[0]["url"],
            "owner": "user success",
            "summary": "s",
            "draft_reply": "Thanks for the report. Could you share your OS?",
        },
        ISSUE,
        DOCS,
    )
    assert row.docs_answer and row.doc_link and row.draft_reply and not row.guardrail_notes


def test_guardrails_drop_invented_link_and_unknown_theme():
    row = t.apply_guardrails(
        {"theme": "vibes", "docs_answer": True, "doc_link": "https://example.com/x", "owner": "ceo", "kind": "rant"},
        ISSUE,
        DOCS,
    )
    assert row.theme == "other" and row.owner == "user success" and row.kind == "question"
    assert row.doc_link == "" and row.docs_answer is False and len(row.guardrail_notes) >= 4


def test_guardrails_hold_promises_and_security():
    row = t.apply_guardrails(
        {"theme": "install and setup", "draft_reply": "We'll fix this in the next release."}, ISSUE, DOCS
    )
    assert row.draft_reply == "" and any("promised" in n for n in row.guardrail_notes)
    sec = t.apply_guardrails(
        {"theme": "security and permissions", "owner": "user success", "draft_reply": "Thanks, could you share logs?"},
        ISSUE,
        DOCS,
    )
    assert sec.owner == "engineering" and sec.draft_reply == ""


def test_docs_index_skips_changelogs(tmp_path):
    (tmp_path / "docs").mkdir()
    (tmp_path / "docs" / "guide.md").write_text("# Guide\ntext")
    (tmp_path / "CHANGELOG.md").write_text("# Changes")
    idx = t.docs_index("o/r", tmp_path)
    assert idx == [{"url": "https://github.com/o/r/blob/main/docs/guide.md", "title": "Guide"}]


def test_report_counts_and_markdown():
    rows = [
        t.apply_guardrails(
            {
                "theme": "install and setup",
                "kind": "feature",
                "first_run": True,
                "summary": "s",
                "draft_reply": "Thanks, what OS?",
            },
            ISSUE,
            DOCS,
        )
    ]
    rep = t.build_report(rows, {"o/r": 1}, "2026-12-01")
    assert rep["issues"] == 1 and rep["drafts_ready"] == 1 and len(rep["first_run"]) == 1
    md = t.report_markdown(rep)
    assert "Weekly user feedback report" in md and "o/r#7" in md
