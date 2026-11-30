"""Store the footer body in the main Plate region."""

import logging

from Acquisition import aq_base
from plone import api
from plone.blicca.auroraeditor.regions import has_legacy_region
from plone.blicca.auroraeditor.regions import migrate_container

from collective.volto.footer.behaviors.footer import IEditableFooterMarker


logger = logging.getLogger(__name__)


def footer_carriers(portal):
    """The site root and every catalogued object with the footer behavior."""
    yield portal
    catalog = api.portal.get_tool("portal_catalog")
    for brain in catalog.unrestrictedSearchResults(
        object_provides=IEditableFooterMarker.__identifier__
    ):
        try:
            yield brain._unrestrictedGetObject()
        except (AttributeError, KeyError):
            logger.warning("Could not get %s, skipping it.", brain.getPath())


def migrate_footer(obj):
    """Rename the legacy region of ``obj``'s authored footer; True when it changed.

    Only the instance's own ``footer`` counts: a never-authored carrier serves
    the behavior's default, which is not ours to store.
    """
    footer = vars(aq_base(obj)).get("footer")
    if not isinstance(footer, dict) or not has_legacy_region(footer.get("blocks")):
        return False
    migrated = migrate_container(footer["blocks"], footer.get("blocks_layout"))
    if migrated is None:
        path = "/".join(obj.getPhysicalPath())
        logger.warning("%s has both a legacy and a main footer region, leaving it alone.", path)
        return False
    blocks, layout = migrated
    obj.footer = {**footer, "blocks": blocks, "blocks_layout": layout}
    return True


def upgrade(context):
    """Move ``footer.blocks.__somersault__`` to ``footer.blocks.main``.

    Upgrade from profile version 1003 to 1004. The editor's upgrade to its
    profile 1011 renames page bodies; footers live in the ``footer`` field,
    which it does not visit. Nothing in a profile changed.
    """
    logger.info("Running upgrade step: Store the footer body in the main Plate region")
    migrated = sum(migrate_footer(obj) for obj in footer_carriers(api.portal.get()))
    logger.info("Moved the footer body to the main region on %d objects.", migrated)
