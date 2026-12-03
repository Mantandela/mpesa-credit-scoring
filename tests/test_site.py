"""The project showcase site (site/): it opens from a folder, its links resolve, it is accessible and it stays honest.

Checks: site/index.html exists; every local src and href resolves to a file; every <img> has a non-empty alt; there is
exactly one <h1>; images and scripts are local (no http sources); no phone number or email address appears; every AUC
shown on the page (marked <data class="auc">) appears in docs/calibration_report.md.
"""
import re
from html.parser import HTMLParser
from pathlib import Path
from urllib.parse import unquote, urlparse

import pytest

ROOT = Path(__file__).resolve().parent.parent
SITE = ROOT / "site"
INDEX = SITE / "index.html"
EMAIL = re.compile(r"[\w.+-]+@[\w-]+\.[\w.-]+")
PHONE = re.compile(r"(?:\+?254|\b0)[\s-]?7\d{2}[\s-]?\d{3}[\s-]?\d{3}\b|\+\d{1,3}[\s-]?\d{2,4}[\s-]?\d{3}[\s-]?\d{3,4}\b")


class Page(HTMLParser):
    def __init__(self):
        super().__init__(convert_charrefs=True)
        self.tags, self.text, self.aucs, self._skip, self._auc = [], [], [], 0, False

    def handle_starttag(self, tag, attrs):
        a = dict(attrs)
        self.tags.append((tag, a))
        if tag in ("svg", "script", "style"):
            self._skip += 1
        if tag == "data" and "auc" in (a.get("class") or "").split():
            self.aucs.append(a.get("value"))

    def handle_endtag(self, tag):
        if tag in ("svg", "script", "style") and self._skip:
            self._skip -= 1

    def handle_data(self, data):
        if not self._skip:
            self.text.append(data)


@pytest.fixture(scope="module")
def page():
    assert INDEX.is_file(), "site/index.html is missing"
    p = Page()
    p.feed(INDEX.read_text(encoding="utf-8"))
    return p


def _local(url: str) -> bool:
    u = urlparse(url)
    return not (u.scheme or url.startswith(("#", "//")) or url == "")


def test_every_local_src_and_href_resolves(page):
    missing = []
    for tag, a in page.tags:
        for attr in ("src", "href"):
            url = a.get(attr)
            if url and _local(url):
                target = (SITE / unquote(urlparse(url).path)).resolve()
                if not target.is_file():
                    missing.append(f"<{tag} {attr}={url!r}>")
    assert not missing, missing
    assert (SITE / ".nojekyll").is_file()


def test_every_image_has_alt_text_and_dimensions(page):
    imgs = [a for t, a in page.tags if t == "img"]
    assert imgs
    for a in imgs:
        assert (a.get("alt") or "").strip(), f"img without alt text: {a.get('src')}"
        assert a.get("width") and a.get("height"), f"img without width/height: {a.get('src')}"


def test_exactly_one_h1(page):
    assert sum(1 for t, _ in page.tags if t == "h1") == 1


def test_images_and_scripts_are_local(page):
    for tag, a in page.tags:
        if tag in ("img", "script", "source"):
            src = a.get("src") or a.get("srcset") or ""
            assert not re.match(r"^(https?:)?//", src), f"<{tag}> loads from the network: {src}"
        if tag == "meta" and a.get("property") == "og:image":
            assert not a.get("content", "").startswith("http:"), "og:image over plain http"
    links = [a.get("href", "") for t, a in page.tags if t == "link" and a.get("rel") == "stylesheet"]
    external = [h for h in links if not _local(h)]
    assert all(h.startswith("https://fonts.googleapis.com/") for h in external), external
    css = (SITE / "styles.css").read_text(encoding="utf-8")
    assert not re.search(r"url\(\s*['\"]?(https?:)?//", css), "styles.css loads something from the network"
    assert "<script src=\"http" not in INDEX.read_text(encoding="utf-8")


def test_no_phone_number_or_email_address():
    for f in (INDEX, SITE / "script.js", SITE / "styles.css"):
        text = f.read_text(encoding="utf-8")
        assert not EMAIL.search(text), f"{f.name}: an email address"
        assert not PHONE.search(text), f"{f.name}: a phone number: {PHONE.search(text).group(0)!r}"


def test_auc_numbers_on_the_page_come_from_the_calibration_report(page):
    report = (ROOT / "docs" / "calibration_report.md").read_text(encoding="utf-8")
    assert len(page.aucs) >= 4
    for v in page.aucs:
        assert re.fullmatch(r"0\.\d{3}", v or ""), v
        assert v in report, f"AUC {v} is not in docs/calibration_report.md"
    html = INDEX.read_text(encoding="utf-8")
    for v in set(page.aucs):
        shown = re.findall(rf"(?<![\d.]){re.escape(v)}(?!\d)", html)
        assert shown, v


def test_the_page_says_it_is_simulated_and_claims_no_ranking(page):
    text = " ".join(" ".join(page.text).split())
    for phrase in ("Simulated data", "62 defaults", "cannot rank", "illustrative", "statement-ownership check",
                   "three-class outcome"):
        assert phrase.lower() in text.lower(), phrase


def test_the_self_checks_of_this_file():
    assert EMAIL.search("write to someone@example.com") and not EMAIL.search("A-101 @ 600")
    for phone in ("0722 987 654", "0722987654", "+254 722 987 654", "+254722987654"):
        assert PHONE.search(phone), phone
    for not_phone in ("KES 206,300", "2,261 applications", "viewBox 0 0 480 400", "0.726 (0.650 to 0.799)"):
        assert not PHONE.search(not_phone), not_phone
