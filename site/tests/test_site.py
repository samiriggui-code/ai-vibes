"""Tests for the landing page, run against the static export in site/out.

Build first, from the repository root (needs pyyaml, jsonschema and git):
    (cd site && python tools/cas_validateur.py && npm run build)
Then:         python -m pytest site/tests
"""
from __future__ import annotations

import re
from pathlib import Path

import pytest
import yaml

SITE = Path(__file__).resolve().parent.parent
OUT = SITE / "out"
CARDS = SITE.parent / ".aivibes" / "fiches"
PAGES = {"fr": OUT / "index.html", "en": OUT / "en" / "index.html"}


def site_cards() -> list[dict]:
    cards = [yaml.safe_load(p.read_text()) for p in sorted(CARDS.glob("*.y*ml"))]
    cards = [c for c in cards if any(f.startswith("site/") for f in c["scope"]["files"])]
    # Same order as site/lib/card.js: the card covering the most site files first.
    return sorted(cards, key=lambda c: -sum(f.startswith("site/") for f in c["scope"]["files"]))


@pytest.fixture(scope="module", params=sorted(PAGES))
def html(request) -> str:
    page = PAGES[request.param]
    if not page.exists():
        pytest.fail(f"{page} missing: run `npm run build` in site/ first")
    return page.read_text()


def test_site_has_its_own_card():
    assert site_cards(), "the site must ship with at least one ai-vibes card"


def test_every_site_file_is_covered_by_a_card():
    covered = {f for c in site_cards() for f in c["scope"]["files"]}
    ignored = {"node_modules", ".next", "out", "__pycache__", ".pytest_cache"}
    for path in SITE.rglob("*"):
        rel = path.relative_to(SITE.parent).as_posix()
        if path.is_file() and not ignored & set(path.relative_to(SITE).parts):
            if path.name in {"validation.txt", "cas-validateur.json", "tsconfig.tsbuildinfo"}:  # build outputs, not committed
                continue
            assert rel in covered, f"{rel} is not listed in any card's scope.files"


def test_page_shows_the_card_verbatim(html):
    for card in site_cards():
        assert card["id"] in html
        assert card["purpose"] in html


def test_review_state_is_shown_as_is(html):
    review = site_cards()[0]["review"]
    if "TODO" in (str(review["by"]), str(review["date"])):
        assert "depth: none" in html, "a pending review must be visible on the page"
    else:
        assert str(review["by"]) in html


def test_not_checked_items_are_shown(html):
    for item in site_cards()[0]["not_checked"]:
        # React escapes apostrophes and quotes in text nodes.
        assert item.replace("'", "&#x27;").replace('"', "&quot;") in html or item in html


def test_no_external_resources(html):
    # Scripts, stylesheets, fonts and images must all come from the site itself.
    srcs = re.findall(r'<(?:script|link|img)[^>]+(?:src|href)="([^"]+)"', html)
    external = [s for s in srcs if s.startswith(("http:", "https:", "//"))]
    assert not external, f"external resources loaded: {external}"


def test_both_languages_link_to_each_other():
    assert 'href="/en/"' in PAGES["fr"].read_text()
    assert 'href="/"' in PAGES["en"].read_text()


def test_conversation_section_is_gone(html):
    assert 'id="conversation"' not in html


def test_validator_code_is_quoted_from_the_repository(html):
    source = (SITE.parent / "scripts" / "aivibes" / "builtin.py").read_text(encoding="utf-8")
    assert "NETWORK_PATTERNS = [" in source
    assert "NETWORK_PATTERNS = [" in html
    assert "changed but not covered by any card" in html


def test_real_validator_cases_are_shown(html):
    import json
    cases = json.loads((SITE / "cas-validateur.json").read_text())
    assert [c["exit"] for c in cases] == [1, 1, 1, 0]
    assert html.count('data-testid="cas"') == 4
    assert "declares network: false but code looks networked" in html


def test_github_screenshots_exist(html):
    for name in re.findall(r'src="/github/([\w-]+\.png)"', html):
        assert (SITE / "public" / "github" / name).exists()
    assert len(re.findall(r'src="/github/', html)) == 8


REVIEWERS = {"fr": OUT / "relecteurs" / "index.html", "en": OUT / "en" / "reviewers" / "index.html"}
FORMS = SITE.parent / ".github" / "ISSUE_TEMPLATE"


@pytest.mark.parametrize("lang", sorted(REVIEWERS))
def test_reviewers_page_links_to_both_forms_and_lists(lang):
    page = REVIEWERS[lang].read_text()
    for form in ("relecteur.yml", "annonce.yml"):
        assert f"issues/new?template={form}" in page
        assert (FORMS / form).exists()
    for label in ("relecteur", "annonce"):
        assert f"label%3A{label}" in page


@pytest.mark.parametrize("lang", sorted(REVIEWERS))
def test_reviewers_page_says_ai_vibes_is_not_a_party(lang):
    page = REVIEWERS[lang].read_text()
    assert 'data-testid="principe"' in page
    words = {"fr": ["aucune commission", "n'encaisse rien", "partie à aucun accord"],
             "en": ["no fee", "no payment", "not a party"]}[lang]
    for w in words:
        assert w.replace("'", "&#x27;") in page or w in page


def test_landing_links_to_reviewers_page():
    assert 'href="/relecteurs/"' in PAGES["fr"].read_text()
    assert 'href="/en/reviewers/"' in PAGES["en"].read_text()


@pytest.mark.parametrize("lang", sorted(PAGES))
def test_menu_links_all_lead_somewhere(lang):
    page = PAGES[lang].read_text()
    menu = page[page.index('id="menu-liens"'):page.index("</nav>")]
    anchors = re.findall(r'href="#([\w-]+)"', menu)
    assert len(anchors) == 9, "two groups of four, plus the adopt button"
    for a in anchors:
        assert f'id="{a}"' in page, f"the menu points to #{a}, which is not on the page"


@pytest.mark.parametrize("lang", sorted(REVIEWERS))
def test_menu_of_the_reviewers_page_goes_back_to_the_landing(lang):
    page = REVIEWERS[lang].read_text()
    home = {"fr": "/", "en": "/en/"}[lang]
    assert f'href="{home}#methode"' in page
    assert 'href="#methode"' not in page


@pytest.mark.parametrize("lang", sorted(PAGES))
def test_landing_block_leads_to_the_two_reviewer_cards(lang):
    page, target = PAGES[lang].read_text(), REVIEWERS[lang].read_text()
    block = page[page.index('data-testid="bloc-relecteurs"'):page.index('id="adopter"')]
    for anchor in ("equipe", "developpeur"):
        assert f'#{anchor}"' in block and f'id="{anchor}"' in target


def test_forms_require_the_no_fee_and_public_agreements():
    for form in ("relecteur.yml", "annonce.yml"):
        data = yaml.safe_load((FORMS / form).read_text())
        accords = next(b for b in data["body"] if b.get("id") == "accords")
        options = accords["attributes"]["options"]
        assert len(options) == 3 and all(o.get("required") for o in options)
        assert any("commission" in o["label"] for o in options)
        contact = next(b for b in data["body"] if b.get("id") == "contact")
        assert "e-mail" in contact["attributes"]["description"]


def test_signing_is_not_on_the_site():
    # samir, 15 Dec: the button belongs in the pull request and the card on GitHub, not on Vercel.
    assert not (OUT / "lire").exists()


def test_the_static_app_page_is_gone():
    # The real app lives in espace/, with sign-in. The site only explains ai-vibes.
    assert not (OUT / "app").exists() and not (OUT / "en" / "app").exists()


def test_forms_ask_for_stack_experience_and_level():
    for form in ("relecteur.yml", "annonce.yml"):
        body = {b["id"]: b for b in yaml.safe_load((FORMS / form).read_text())["body"] if "id" in b}
        for field in ("annees", "langages", "frameworks", "maitrise"):
            assert body[field]["validations"]["required"], (form, field)
        langs = " ".join(body["langages"]["attributes"]["options"])
        assert body["langages"]["attributes"]["multiple"] and all(x in langs for x in ("Python", "Go", "C", "PHP", "Other"))
        assert {"Next.js", "Vue / Nuxt"} <= set(body["frameworks"]["attributes"]["options"])
        assert len(body) == len([b for b in yaml.safe_load((FORMS / form).read_text())["body"] if "id" in b]), "ids must be unique"
        # GitHub refuses a form with the same option twice.
        for b in body.values():
            o = b["attributes"].get("options") or []
            o = [x["label"] if isinstance(x, dict) else x for x in o]
            assert len(o) == len(set(o))


@pytest.mark.parametrize("lang", sorted(PAGES))
def test_landing_leads_to_the_app_from_the_menu_and_the_top(lang):
    page = PAGES[lang].read_text()
    top = page[:page.index('id="comparaison"')]
    assert top.count('href="https://ai-vibes-espace.vercel.app/"') == 2


def test_film_is_served_by_the_site_and_only_if_it_is_the_approved_file():
    component = (SITE / "components" / "Video.tsx").read_text()
    assert "https://" not in component and "autoPlay" not in component
    script = (SITE / "tools" / "video.sh").read_text()
    lines = [x for x in script.splitlines() if x.startswith("film ")]
    assert len(lines) == 4 and all(re.fullmatch(r"film \S+ \S+ [0-9a-f]{64}", x) for x in lines)
