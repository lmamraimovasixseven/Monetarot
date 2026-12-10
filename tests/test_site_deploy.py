"""D98: what GitHub Pages serves. The site is mounted under a project sub-path (https://<owner>.github.io/<repo>/) on a local
server that is case-sensitive like the Linux host: every internal link, anchor, asset, font and download answers 200, and
Russian and Kazakh load their files. The workflows use the needed permissions and current actions, and nothing runs on a
schedule. Relations only (AGENTS.md rule 10)."""

from __future__ import annotations

import functools
import html
import http.server
import json
import re
import subprocess
import threading
import urllib.error
import urllib.request
from pathlib import Path, PurePosixPath
from urllib.parse import unquote, urldefrag, urljoin, urlsplit

import pytest

from src import readme

ROOT = Path(__file__).resolve().parents[1]
SITE = ROOT / "site"
PAGES = sorted(p.name for p in SITE.glob("*.html"))
WORKFLOWS = ROOT / ".github" / "workflows"
PAGES_URL = json.loads((ROOT / "config" / "site_links.json").read_text(encoding="utf-8"))["pages_url"]
PREFIX = urlsplit(PAGES_URL).path  # the sub-path of the published address
FILES = {p.relative_to(SITE).as_posix() for p in SITE.rglob("*") if p.is_file()}  # names with their exact case


class SubPath(http.server.SimpleHTTPRequestHandler):
    """site/ under PREFIX only; a name that differs in case is a 404, as on the published host."""

    def log_message(self, *args: object) -> None:
        pass

    def send_head(self):
        path = unquote(urlsplit(self.path).path)
        name = path[len(PREFIX):] or "index.html"
        if not path.startswith(PREFIX) or name not in FILES:
            self.send_error(404)
            return None
        self.path = "/" + name
        return super().send_head()


@pytest.fixture(scope="module")
def base():
    server = http.server.ThreadingHTTPServer(("127.0.0.1", 0), functools.partial(SubPath, directory=str(SITE)))
    threading.Thread(target=server.serve_forever, daemon=True).start()
    yield f"http://127.0.0.1:{server.server_address[1]}{PREFIX}"
    server.shutdown()


def _status(url: str) -> int:
    try:
        with urllib.request.urlopen(url, timeout=10) as answer:
            return answer.status
    except urllib.error.HTTPError as error:
        return error.code


def _references(name: str) -> set[str]:
    text = (SITE / name).read_text(encoding="utf-8")
    if name.endswith(".css"):
        return set(re.findall(r"url\(\s*[\"']?([^\"')]+)", text))
    text = re.sub(r"<script type=\"application/json\".*?</script>", "", text, flags=re.S)
    return {html.unescape(u) for u in re.findall(r"\s(?:href|src|poster)=\"([^\"]*)\"", text)}


def test_every_internal_link_and_asset_answers_200_under_the_project_sub_path(base):
    assert PREFIX != "/" and PREFIX.endswith("/")
    assert _status(base) == 200 and _status(base.replace(PREFIX, PREFIX.lower()) + "index.html") == 404, "the server is case-sensitive"
    checked: dict[str, int] = {}
    for name in [*PAGES, *sorted(f for f in FILES if f.endswith(".css"))]:
        for link in _references(name):
            if urlsplit(link).scheme in ("http", "https", "mailto", "data"):
                continue
            assert not link.startswith("/"), f"{name}: {link} would leave the sub-path"
            url, anchor = urldefrag(urljoin(base + name, link))
            if url not in checked:
                checked[url] = _status(url)
            assert checked[url] == 200, (name, link, checked[url])
            target = url[len(base):] or "index.html"
            if anchor and target.endswith(".html"):
                assert f'id="{anchor}"' in (SITE / target).read_text(encoding="utf-8"), (name, link)
    assert {base + p for p in PAGES} <= set(checked)
    # Files that scripts load by name: per-page number sources and the language files.
    for page in PAGES:
        for code in ("ru", "kk"):
            assert _status(f"{base}lang/{PurePosixPath(page).stem}.{code}.js") == 200, (page, code)


def test_no_local_address_is_used_as_a_link_or_asset_and_names_do_not_collide():
    for name in sorted(f for f in FILES if f.endswith((".html", ".css"))):
        for link in _references(name):
            assert not re.match(r"(?i)file:|https?://(localhost|127\.|0\.0\.0\.0)|[a-z]:[\\/]", link), (name, link)
            assert "\\" not in link, (name, link)
    for name in sorted(f for f in FILES if f.endswith((".html", ".css", ".js"))):
        assert not re.search(r"file://|://(localhost|127[.])", (SITE / name).read_text(encoding="utf-8")), name
    assert len({f.lower() for f in FILES}) == len(FILES)
    assert ".nojekyll" in FILES


def test_languages_load_their_files_under_the_sub_path(base):
    playwright = pytest.importorskip("playwright.sync_api")
    with playwright.sync_playwright() as p:
        try:
            chrome = p.chromium.launch(channel="chrome")
        except playwright.Error as error:
            pytest.skip(f"no Chrome for the browser checks: {error}")
        tab = chrome.new_page()
        answers: list[tuple[str, int]] = []
        tab.on("response", lambda r: answers.append((r.url, r.status)))
        for page in PAGES:
            tab.goto(base + page)
            tab.evaluate("localStorage.removeItem('monetarot-lang')")
            tab.goto(base + page)
            for code in ("ru", "kk"):
                tab.click(f'.lang-switch [data-lang="{code}"]')
                tab.wait_for_function(f"document.documentElement.lang === '{code}'")
                assert (f"{base}lang/{PurePosixPath(page).stem}.{code}.js", 200) in answers, (page, code)
                assert re.search("[а-яё]", tab.inner_text("h1")), (page, code)
        chrome.close()
    bad = [(url, status) for url, status in answers if status >= 400]
    assert not bad, bad
    assert all(url.startswith((base, "data:", "blob:")) for url, _ in answers), "no request leaves the published folder"


def _workflow(name: str) -> str:
    """The workflow without its comments."""
    return re.sub(r"(?m)^\s*#.*\n|\s+#.*$", "", (WORKFLOWS / name).read_text(encoding="utf-8"))


def test_pages_workflow_builds_site_and_publishes_it():
    text = _workflow("pages.yml")
    permissions = re.search(r"permissions:\n((?:  .*\n)+)", text).group(1)
    assert {line.strip() for line in permissions.splitlines()} == {"contents: read", "pages: write", "id-token: write"}
    assert "branches: [main]" in text and "workflow_dispatch:" in text and "name: github-pages" in text
    steps = ["actions/checkout@", "python run.py site", "actions/configure-pages@", "actions/upload-pages-artifact@", "path: site\n",
             "actions/deploy-pages@"]
    assert [text.index(s) for s in steps] == sorted(text.index(s) for s in steps)
    # The second attempt runs only after a failed first one, and its own failure fails the run.
    first, retry = text.split("- id: deployment", 1)[1].split("- id: retry", 1)
    assert "continue-on-error: true" in first and "continue-on-error" not in retry
    assert "if: steps.deployment.outcome == 'failure'" in retry
    # The name that workflow_run follows is the name of an existing workflow.
    followed = re.search(r"workflows: \[(.+?)\]", text).group(1)
    assert any(re.search(rf"(?m)^name: {re.escape(followed)}$", _workflow(p.name)) for p in WORKFLOWS.glob("*.yml"))


def test_workflows_use_one_version_of_each_action():
    versions: dict[str, set[str]] = {}
    for path in sorted(WORKFLOWS.glob("*.yml")):
        text = path.read_text(encoding="utf-8")
        assert "\t" not in text and "\r" not in text
        for action, version in re.findall(r"uses: ([\w/-]+)@(v\d+)", _workflow(path.name)):
            versions.setdefault(action, set()).add(version)
    assert versions and all(len(v) == 1 for v in versions.values()), versions


def test_nothing_runs_on_a_schedule():
    for path in WORKFLOWS.glob("*.yml"):
        assert "schedule:" not in _workflow(path.name) and "cron:" not in _workflow(path.name), path.name


def test_readme_addresses_follow_the_git_remote_and_links_resolve():
    text = (ROOT / "README.md").read_text(encoding="utf-8")
    remote = subprocess.run(["git", "remote", "get-url", "origin"], cwd=ROOT, capture_output=True, text=True).stdout.strip()
    match = re.search(r"github\.com[:/]([^/]+)/(.+?)(?:\.git)?$", remote)
    if match:  # a copy without a GitHub remote keeps the recorded address
        owner, repo = match.groups()
        assert PAGES_URL == f"https://{owner}.github.io/{repo}/"
        assert readme.provenance_values(None)["repository_url"] == f"https://github.com/{owner}/{repo}"
    assert PAGES_URL in text and "git clone https://github.com/" in text
    assert "python run.py update" in text and "python -m pytest -q" in text
    links = [u for u in re.findall(r"\]\(([^)#]+)\)", text) if not u.startswith("http")]
    for needed in ("AI_USE.md", "CONTRIBUTIONS.md", "DECLARATION.md", "tests/acceptance.md", "docs/final_criteria_check.md"):
        assert needed in links, needed
    tracked = set(subprocess.run(["git", "-c", "core.quotepath=off", "ls-files"], cwd=ROOT, capture_output=True, text=True,
                                 encoding="utf-8").stdout.splitlines())
    if tracked:  # exact case, as on Linux
        assert all(link in tracked for link in links), [link for link in links if link not in tracked]
