"""Tests for upgrade step 1003 -> 1004: the footer body, in the main region."""

import logging

import pytest
from plone.app.testing import applyProfile
from plone.app.testing import login
from plone.app.testing import setRoles
from plone.app.testing import TEST_USER_ID
from plone.app.testing import TEST_USER_NAME

from collective.blicca.footerblocks.setuphandlers import HiddenProfiles
from collective.blicca.footerblocks.tests.test_multilingual import make_multilingual
from collective.blicca.footerblocks.upgrades.v1004 import upgrade


def para(text):
    return {"type": "p", "children": [{"text": text}]}


def legacy_footer(text):
    """A footer the way the editor stored it before the main region."""
    return {
        "blocks": {"__somersault__": {"@type": "__somersault__", "value": [para(text)]}},
        "blocks_layout": {"items": ["__somersault__"]},
    }


def main_footer(text):
    return {
        "blocks": {"main": {"@type": "plate", "value": [para(text)]}},
        "blocks_layout": {"items": []},
    }


class TestUpgrade1004:
    @pytest.fixture(autouse=True)
    def _setup(self, integration):
        self.portal = integration["portal"]
        setRoles(self.portal, TEST_USER_ID, ["Manager"])
        login(self.portal, TEST_USER_NAME)
        self.setup_tool = self.portal.portal_setup

    def test_the_site_footer_moves_to_the_main_region(self):
        self.portal.footer = legacy_footer("Site footer")
        upgrade(self.setup_tool)
        assert self.portal.footer == main_footer("Site footer")

    def test_the_other_footer_keys_are_kept(self):
        self.portal.footer = {**legacy_footer("x"), "title": "kept"}
        upgrade(self.setup_tool)
        assert self.portal.footer["title"] == "kept"

    def test_a_language_folder_footer_moves_too(self):
        make_multilingual(self.portal)
        applyProfile(self.portal, "collective.blicca.footerblocks:multilingual")
        folder = self.portal["de"]
        folder.footer = legacy_footer("Fußzeile")
        folder.reindexObject()
        upgrade(self.setup_tool)
        assert folder.footer == main_footer("Fußzeile")

    def test_a_never_authored_carrier_stays_unauthored(self):
        assert "footer" not in vars(self.portal)
        upgrade(self.setup_tool)
        assert "footer" not in vars(self.portal)

    def test_a_migrated_footer_is_not_touched_again(self):
        footer = main_footer("x")
        self.portal.footer = footer
        upgrade(self.setup_tool)
        assert self.portal.footer is footer

    def test_a_footer_listing_main_in_its_layout_loses_it(self):
        self.portal.footer = {**main_footer("x"), "blocks_layout": {"items": ["main"]}}
        upgrade(self.setup_tool)
        assert self.portal.footer == main_footer("x")

    def test_footer_blocks_beside_main_are_reported(self, caplog):
        footer = legacy_footer("x")
        footer["blocks"]["img"] = {"@type": "image"}
        footer["blocks_layout"]["items"].append("img")
        self.portal.footer = footer
        with caplog.at_level(logging.WARNING, "collective.blicca.footerblocks.upgrades.v1004"):
            upgrade(self.setup_tool)
        assert "no longer render: img" in caplog.text
        assert self.portal.footer["blocks_layout"] == {"items": ["img"]}

    def test_a_footer_with_both_regions_is_left_alone(self, caplog):
        footer = legacy_footer("old")
        footer["blocks"]["main"] = {"@type": "plate", "value": []}
        self.portal.footer = footer
        with caplog.at_level(logging.WARNING, "collective.blicca.footerblocks.upgrades.v1004"):
            upgrade(self.setup_tool)
        assert self.portal.footer is footer
        assert "both a legacy and a main footer region" in caplog.text

    def test_a_fresh_install_is_already_at_this_version(self):
        (version,) = self.setup_tool.getLastVersionForProfile(
            "collective.blicca.footerblocks:default"
        )
        assert int(version) == 1004

    def test_no_upgrade_profile_is_offered(self):
        assert not any("1004" in p for p in HiddenProfiles().getNonInstallableProfiles())

    def test_the_step_is_registered(self):
        steps = self.setup_tool.listUpgrades(
            "collective.blicca.footerblocks:default", show_old=True
        )
        flat = [s for step in steps for s in (step if isinstance(step, list) else [step])]
        assert any(s["dest"] == ("1004",) for s in flat)
