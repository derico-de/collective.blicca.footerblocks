"""Rename the block background to theme in footers (the editor's ADR 0035)."""

import logging

from Acquisition import aq_base
from plone import api
from plone.blicca.auroraeditor import MAIN_REGION
from plone.blicca.auroraeditor.style_fields import move_legacy_theme
from plone.blicca.auroraeditor.style_fields import style_definitions
from plone.blicca.auroraeditor.style_fields import THEME

from collective.blicca.footerblocks.upgrades.v1004 import footer_carriers


logger = logging.getLogger(__name__)


def move_footer_themes(obj, theme_names):
    """Rename the theme in ``obj``'s authored footer; True when it changed.

    Only the instance's own ``footer`` counts, as in step 1004. The field is
    reassigned so the JSONField's change is persisted.
    """
    footer = vars(aq_base(obj)).get("footer")
    blocks = footer.get("blocks") if isinstance(footer, dict) else None
    region = blocks.get(MAIN_REGION) if isinstance(blocks, dict) else None
    tree = region.get("value") if isinstance(region, dict) else None
    if not move_legacy_theme(tree, theme_names):
        return False
    obj.footer = {**footer, "blocks": {**blocks, MAIN_REGION: {**region, "value": tree}}}
    return True


def upgrade(context):
    """Rename ``backgroundColor`` to ``theme`` on the footer blocks.

    Upgrade from profile version 1004 to 1005. The editor's upgrade to its
    profile 1014 renames page bodies; footers live in the ``footer`` field,
    which it does not visit. The theme names are read through the editor,
    which accepts the record's old ``backgroundColor`` entry too, so the
    editor's step need not run first. Nothing in a profile changed.
    """
    logger.info("Running upgrade step: Rename the block background to theme in footers")
    names = {definition["name"] for definition in style_definitions(THEME)}
    moved = sum(move_footer_themes(obj, names) for obj in footer_carriers(api.portal.get()))
    logger.info("Renamed backgroundColor to theme in the footer of %d objects.", moved)
