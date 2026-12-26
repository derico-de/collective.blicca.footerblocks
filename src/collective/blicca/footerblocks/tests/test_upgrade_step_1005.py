"""Tests for upgrade step 1004 -> 1005: the footer's block background, renamed to theme."""

import pytest
from plone.app.testing import applyProfile
from plone.app.testing import login
from plone.app.testing import setRoles
from plone.app.testing import TEST_USER_ID
from plone.app.testing import TEST_USER_NAME

from collective.blicca.footerblocks.setuphandlers import HiddenProfiles
from collective.blicca.footerblocks.tests.test_multilingual import make_multilingual
from collective.blicca.footerblocks.upgrades.v1005 import upgrade


def para(text, **settings):
    return {"type": "p", "children": [{"text": text}], **settings}


def footer(*nodes):
    return {
        "blocks": {"main": {"@type": "plate", "value": list(nodes)}},
        "blocks_layout": {"items": []},
    }


class TestUpgrade1005:
    @pytest.fixture(autouse=True)
    def _setup(self, integration):
        self.portal = integration["portal"]
        setRoles(self.portal, TEST_USER_ID, ["Manager"])
        login(self.portal, TEST_USER_NAME)
        self.setup_tool = self.portal.portal_setup

    def test_the_site_footer_s_background_becomes_its_theme(self):
        self.portal.footer = footer(para("Site footer", backgroundColor="dark"))
        upgrade(self.setup_tool)
        assert self.portal.footer == footer(para("Site footer", theme="dark"))

    def test_the_other_footer_keys_are_kept(self):
        self.portal.footer = {**footer(para("x", backgroundColor="grey")), "title": "kept"}
        upgrade(self.setup_tool)
        assert self.portal.footer["title"] == "kept"

    def test_a_language_folder_footer_moves_too(self):
        make_multilingual(self.portal)
        applyProfile(self.portal, "collective.blicca.footerblocks:multilingual")
        folder = self.portal["de"]
        folder.footer = footer(para("Fußzeile", backgroundColor="grey"))
        folder.reindexObject()
        upgrade(self.setup_tool)
        assert folder.footer == footer(para("Fußzeile", theme="grey"))

    def test_a_callout_keeps_its_own_colour(self):
        callout = {"type": "callout", "backgroundColor": "#fef3c7", "children": []}
        stored = footer(callout)
        self.portal.footer = stored
        upgrade(self.setup_tool)
        assert self.portal.footer is stored

    def test_a_never_authored_carrier_stays_unauthored(self):
        assert "footer" not in vars(self.portal)
        upgrade(self.setup_tool)
        assert "footer" not in vars(self.portal)

    def test_a_footer_without_a_main_region_is_left_alone(self):
        stored = {"blocks": {}, "blocks_layout": {"items": []}}
        self.portal.footer = stored
        upgrade(self.setup_tool)
        assert self.portal.footer is stored

    def test_a_fresh_install_is_already_at_this_version(self):
        (version,) = self.setup_tool.getLastVersionForProfile(
            "collective.blicca.footerblocks:default"
        )
        assert int(version) == 1005

    def test_no_upgrade_profile_is_offered(self):
        assert not any("1005" in p for p in HiddenProfiles().getNonInstallableProfiles())

    def test_the_step_is_registered(self):
        steps = self.setup_tool.listUpgrades(
            "collective.blicca.footerblocks:default", show_old=True
        )
        flat = [s for step in steps for s in (step if isinstance(step, list) else [step])]
        assert any(s["dest"] == ("1005",) for s in flat)
