"""D95: the red-team page says that no external memo was provided and labels the project's own limits as a self-review."""

from __future__ import annotations

import html
import re
from pathlib import Path

from src import model_card, site_build

ROOT = Path(__file__).resolve().parents[1]
SITE = ROOT / "site"
STATUS = ("No external red-team memo was provided to our team. This page therefore contains no point-by-point response to an "
          "external review. What it shows is our own self-review: the weak points we identified ourselves.")
LATER = "If an external memo is received later, each point will be answered on this page."
LABEL = "Self-review (not an external red-team memo)"


def _text(fragment: str) -> str:
    plain = re.sub(r'<span class="gloss-tip"[^>]*>.*?</span>', "", fragment, flags=re.S)
    return html.unescape(re.sub(r"\s+", " ", re.sub(r"<[^>]+>", "", plain))).strip()


def test_page_and_document_state_that_no_external_memo_was_provided():
    page = _text((SITE / "redteam.html").read_text(encoding="utf-8").split("<main", 1)[1])
    document = (ROOT / "docs" / "redteam_response.md").read_text(encoding="utf-8")
    for text in (page, document):
        assert STATUS in text and LATER in text and LABEL in text
        assert text.index(STATUS) < text.index(LATER)


def test_the_self_review_shows_every_limit_under_its_label():
    page = (SITE / "redteam.html").read_text(encoding="utf-8")
    head, body = page.split('<div id="self-review">', 1)
    assert re.search(rf"<h2[^>]*>{re.escape(LABEL)}</h2>", head) and len(re.findall("<h1", page)) == 1
    titles = [_text(t) for t in re.findall(r"<h3[^>]*>(.*?)</h3>", body, re.S)]
    for limit in model_card.limits():
        assert any(title.endswith(site_build.tr(limit["title"])) for title in titles), limit["title"]


def test_no_placeholder_and_no_claim_of_an_answered_or_coming_review():
    assert "[FILL IN" not in (ROOT / "docs" / "redteam_response.md").read_text(encoding="utf-8")
    for path in [*SITE.glob("*.html"), *SITE.glob("lang/*.js")]:
        text = path.read_text(encoding="utf-8")
        assert "[FILL IN" not in text, path.name
        assert not re.search(r"red-team (?:findings|response)|review has not taken place", text, re.I), path.name


def test_the_status_is_translated():
    from src.site_lang import TEXT

    for english in (STATUS, LATER, LABEL):
        assert all(re.search("[а-яё]", translation, re.I) for translation in TEXT[english])
