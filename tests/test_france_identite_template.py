#!/usr/bin/env python
# -*- coding: utf-8 -*-
# =============================================================================
# Author: Florent TOURNOIS | License: MIT
# =============================================================================

"""Exercise the France Identité mail through preview and simulated delivery."""

from pathlib import Path
from unittest.mock import Mock

import pytest
from bs4 import BeautifulSoup
from markupsafe import Markup

from pyoutlookmailing import cli, core, genenv, outlook, renderer

ROOT = Path(__file__).resolve().parents[1]
PATHS = {
    "jinja": str(ROOT / "template/jinja"),
    "template": str(ROOT / "template/html"),
}
EXAMPLE = ROOT / "examples/france-identite.mailmd"


# -----------------------------------------------------------------------------
@pytest.fixture
def environment():
    if not (ROOT / "template/html/france-identite.html").is_file():
        pytest.skip("Repository France Identité templates are unavailable")
    return genenv.get_default_jinja_env(PATHS)


# -----------------------------------------------------------------------------
def test_complete_example_previews_without_delivery(
    tmp_path, monkeypatch, environment
):
    # -------------------------------------------------------------------------
    def forbid_delivery(*args, **kwargs):
        raise AssertionError("Preview must never deliver a message")

    monkeypatch.setattr(cli, "send_email", forbid_delivery)
    destination = tmp_path / "preview.html"
    assert (
        cli.main(
            [
                "--conf",
                str(EXAMPLE),
                "--no-preferences",
                "--preview",
                str(destination),
            ]
        )
        == 0
    )
    prepared = core.compute_conf(core.read_yaml(EXAMPLE, use_preferences=False))
    assert prepared["really_send"] is False
    assert prepared["email"]["model"] == "france-identite"
    html = destination.read_text(encoding="utf-8")
    soup = BeautifulSoup(html, "html.parser")
    assert soup.html is not None and soup.html["lang"] == "fr"
    header = soup.select_one(".france-identite-header")
    assert (
        header is not None and header.get_text(strip=True) == "France Identité"
    )
    assert len(soup.select("h2.france-identite-heading")) == 2
    assert len(soup.select(".france-identite-content li")) == 3
    assert "À la suite de nos échanges" in soup.get_text()
    assert "Florent Tournois" in soup.get_text()
    assert "Bien cordialement," in soup.get_text()
    assert soup.find("a", href="https://france-identite.gouv.fr/") is not None
    assert soup.select_one("h1.france-identite-headline") is None
    assert soup.find(["img", "script", "iframe", "v:roundrect"]) is None
    assert "@font-face" not in html
    assert "max-width:720px" in html and 'width="720"' in html
    assert "<!--[if mso]>" in html
    assert all(table.get("role") == "presentation" for table in soup("table"))
    assert "var(" not in soup.get_text()


# -----------------------------------------------------------------------------
def test_metadata_is_escaped_and_optional_blocks_can_be_omitted(environment):
    template = environment.get_template("france-identite.html")
    html = template.render(
        brand='France & "Identité"',
        headline="Title <script>bad</script>",
        service="Équipe <img src=bad>",
        content=Markup("<p>A <strong>prepared</strong> body.</p>"),
        author="Author & colleagues",
        website_url="javascript:alert(1)",
        footer_text="Information <script>bad</script>",
        fi_width=800,
    )
    soup = BeautifulSoup(html, "html.parser")
    assert soup.find(["script", "img"]) is None
    assert "Title <script>bad</script>" in soup.get_text()
    assert soup.select_one(".france-identite-content strong") is not None
    assert soup.find("a") is None
    assert "Author & colleagues" in soup.get_text()
    assert "max-width:800px" in html
    minimal = BeautifulSoup(
        template.render(content=Markup("<p>Body</p>"), website_url=""),
        "html.parser",
    )
    assert minimal.select_one(".france-identite-signature") is None
    assert minimal.select_one(".france-identite-footer") is None


# -----------------------------------------------------------------------------
def test_markdown_links_keep_markup_and_url_safety(environment):
    html = renderer.create_markdown(environment, {"model": "france-identite"})(
        "## A **clear** heading\n\n"
        '[Information](https://example.org?a=1&b=2 "Details") and '
        "[Unsafe](javascript:alert%281%29).\n\n"
        "https://example.org/info"
    )
    soup = BeautifulSoup(html, "html.parser")
    heading = soup.select_one("h2.france-identite-heading")
    assert heading is not None and heading.strong is not None
    link = soup.find("a", href="https://example.org?a=1&b=2")
    assert link is not None and link["title"] == "Details"
    assert "color:#000091" in link["style"]
    assert "text-decoration:underline" in link["style"]
    assert soup.find("a", href="#harmful-link") is not None
    assert soup.find("a", href="https://example.org/info") is not None
    assert "&amp;amp;" not in html


# -----------------------------------------------------------------------------
def test_sample_profile_can_be_selected_without_changing_user_preferences(
    environment,
):
    prepared = core.compute_conf(
        core.read_yaml(
            EXAMPLE,
            preferences=ROOT / "examples/preferences.yaml",
            profile="france-identite",
        )
    )
    assert prepared["email"]["fi_width"] == 720
    assert prepared["email"]["model"] == "france-identite"
    assert prepared["really_send"] is False


# -----------------------------------------------------------------------------
@pytest.mark.parametrize("send", [False, True])
def test_delivery_keeps_readable_text_without_graphic_attachments(
    environment, send
):
    prepared = core.compute_conf(core.read_yaml(EXAMPLE, use_preferences=False))
    prepared["really_send"] = send
    factory = Mock()
    outlook.deliver(prepared, mail_factory=factory)
    mail = factory.return_value
    soup = BeautifulSoup(mail.HTMLBody, "html.parser")
    assert "France Identité" in soup.get_text()
    assert "Points à préciser" in soup.get_text()
    mail.Attachments.Add.assert_not_called()
    assert mail.Send.call_count == int(send)
    assert mail.Save.call_count == int(not send)
