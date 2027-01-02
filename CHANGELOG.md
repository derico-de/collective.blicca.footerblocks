# Changelog

## 2.0.0a4 (unreleased)


- Nothing changed yet.


## 2.0.0a3 (2027-01-02)


- Repair `locales/update.py`. It runs from any directory, picks up new texts on
  the first run, and keeps the translations when i18ndude cannot read a file.


## 2.0.0a2 (2026-12-29)


- Show screenshots in the README.


## 2.0.0a1 (2026-12-03)


- Upgrade step 1005 renames the block background `backgroundColor` to `theme` in the
  footers of the site root and every footer carrier, as the editor's upgrade step 1014
  does for page bodies. Callout colours stay. Needs `plone.blicca.auroraeditor` with
  profile version 1014.

- The footer's text blocks offer every width of the editor's `blockWidth`
  entry in `block_style_fields`, `full` included, so a width the site adds
  reaches them too. The view sets `withheld_text_block_widths = ()`, as
  `text_block_widths` is now derived. Requires the `plone.blicca.auroraeditor`
  with the `block_style_fields` record.
- Store the footer body in the `main` region with `"@type": "plate"`, as
  the editor now stores page bodies. Upgrade step 1004 moves authored
  footers off `__somersault__`, on the site root and every footer carrier.
  It also takes the region out of `blocks_layout`, as upstream keeps it, and
  logs footer blocks stored beside it, which no longer render. Breaking:
  requires `plone.blicca.auroraeditor>=2.0.0a1`; run the step together with
  the editor's upgrade step 1011, as neither renders the old shape any more.
- Require Python 3.11, as `plone.blicca.auroraeditor` does.


## 1.0.0a3 (2026-10-25)

- A page links each blocks stylesheet once. The footer's head links come
  from `plone.blicca.auroraeditor`'s `blocks_css_links`, which leaves out
  what the page has already linked, so a block page no longer carries every
  sheet twice. The Aurora edit surfaces get no footer links: they render no
  footer and link their own. Requires `plone.blicca.auroraeditor>=1.0.0a5`.


## 1.0.0a2 (2026-10-12)

- Add `CODING_STANDARDS.md` for reviews. pre-commit leaves scaffold metadata
  alone, and the code is ruff-formatted.

- The canvas-exclusion tests enable `volto.blocks` before creating their
  page: enabled afterwards, the page never became a blocks page.


## 1.0.0a1 (2026-10-04)

- `overrides.zcml` loads on a site without plone.pageletlayout through
  `xmlconfig.file` too, the path plone.app.testing's `loadZCML` takes: the
  `installed plone.pageletlayout` condition moved from the root element to a
  nested `configure`. A false condition on the root element crashes
  zope.configuration's parser. A site was never affected; plugin overrides
  are loaded through `includeOverrides`, which is fine either way.

- Require Plone 6.2: that is what plone.blicca.auroraeditor targets and what
  the lock resolves.

- The footer is the stock `IPortalFooter` viewlet on plone.pageletlayout
  pages too: the slot layout renders that manager in its footer landmark, so
  the chrome-pagelet twin and its entry in the retired whole-body layout
  order are gone. Upgrade step 1003 drops the stale order entry. The head
  styles override stays.

- The footer stays out of the page's Aurora edit surfaces too: `@@aurora-edit`
  and `@@edit-metadata` render no footer-blocks element, as `@@edit-footer`
  already did. `footer.is_footer_editor()` became `is_edit_surface()`, checking
  the request URL against `footer.EDIT_SURFACES`.

- The footer renders on stock Plone 6 — Barceloneta, or any Diazo theme —
  and `plone.pageletlayout` becomes an optional frame instead of a
  requirement. The rendering logic moved into the frame-neutral
  `footer.footer_blocks_html()`; a viewlet in Plone's `IPortalFooter`
  (before the footer portlets) and an `IHtmlHead` viewlet for the blocks
  stylesheets are always registered, while the layout element and the
  `plone.pageletlayout.styles` head override load only when pageletlayout
  is importable (`pageletlayout.zcml`, `overrides.zcml`). Both frames
  register the footer under one name, so pageletlayout's bridge skips the
  stock twin on a pagelet page. The element's root is a `<div>` now — stock
  `main_template` already wraps the footer manager in a `<footer>`. The
  browser layer no longer extends `IPlonePageletlayoutLayer`: installing
  this package alone used to switch on every layer-bound pageletlayout
  registration without its profile. `plone.pageletlayout` left the
  dependencies (extra `pageletlayout`) and the profile's dependency list.
  Upgrade step 1001 → 1002 imports the new `plone.portalfooter` order.

- The Footer tab sends the page it sits on along as the `origin` request
  parameter, and `@@edit-footer` renders that page's tab strip instead of
  the carrier's. The carrier's strip had no Content tab (a site root has no
  metadata form) and a Blocks tab into `<site>/@@aurora-edit`, where the
  editor failed on an object without blocks. Save and cancel now land back
  on the page the author came from rather than on the carrier. Needs the
  plone.blicca.auroraeditor that ships `EditSurfaceTab.surface_url`.

- The uninstall and upgrade profiles are out of the Add-ons control panel
  again. `HiddenProfiles` named them all along, but the `INonInstallable`
  utility was never registered in `configure.zcml` — and the panel (and
  `GET /@addons`) only ever sees the class through that registration, so the
  list was inert and `collective.blicca.footerblocks.upgrades` was offered as an installable
  add-on of its own. Installing an upgrade profile by hand imports its XML
  without moving the recorded profile version, leaving the site behind what it
  actually has. The test reads the list out of the utility registry now,
  where the control panel reads it, instead of instantiating the class — which
  is why it stayed green through all of this.

- Add the opt-in `multilingual` profile: per-language footers. Language root
  folders (`LRF`) of plone.app.multilingual are not footer carriers out of the
  box — collective.volto.footer marks the Plone Site type only — so
  `@@edit-footer` was not registered on `/de` or `/en` and the editor's Footer
  tab sent authors to the site root. Applying
  `collective.blicca.footerblocks:multilingual` puts the editable-footer
  behavior on the `LRF` type, after which each language edits and renders a
  footer of its own. Existing language folders become carriers without a
  content migration; the site-wide footer is untouched, and a multilingual
  site that wants one shared footer simply does not apply the profile.

  Because renderer and tab both stop at the *nearest* carrier (Volto
  `@inherit` semantics), a language folder that carries the behavior but has
  no footer of its own shows none — it does not fall back to the site root's.
  The profile therefore seeds itself: its `post_handler` copies the inherited
  footer into every unauthored language folder, in the same transaction as
  the type import, so applying the profile is one action and the published
  footer is never missing in between. Seeding is idempotent — a language
  folder that has a footer of its own is left alone, and re-importing the
  profile changes nothing.

- Upgrade the `multilingual` profile 1000 → 1001. Version 1000 imported the
  type and stopped there, leaving each language publishing no footer until
  someone called `seed_language_footers()` by hand. The step runs that
  seeding, so a site that applied the profile at 1000 reaches the same state
  a fresh apply now produces. It touches no import step and is idempotent, so
  it is a no-op on a site that was seeded by hand already.

- Hide the carrier site's or folder's document title from the Aurora footer
  canvas. It is metadata for the carrier, not publishable footer content;
  existing title nodes are omitted and Title is not offered in the slash menu.

- Remove the `footer_edit` object action on upgrade to profile version 1001.
  An earlier build reached the footer through a Plone object action whose
  `available_expr` traversed `@@footer-edit-action`; the Footer tab in the
  Aurora editor replaced both, and a site that had imported the action raises
  `AttributeError` on every page that renders the toolbar until it is gone.
  Sites that never had it are untouched — GenericSetup skips a `remove` for an
  id that is not there — and a fresh install is stamped 1001 already.

- Offer `full` (full-bleed) as a block width on the footer editing surface.
  A footer is a full-bleed band, so `@@edit-footer` widens the editor's
  text-block width allowlist for its own surface only, through
  `AuroraEditView.text_block_widths` (auroraeditor 1.0.0a2). Body text on a
  content page keeps the page grid. Existing footers are untouched: only the
  allowed list moves, the default width does not.
- Add the footer editing surface: `@@edit-footer` mounts the Aurora editor on
  the carrier's `footer` field, `PATCH <carrier>/@footerblocks` saves it, and
  a browser GET on that same URL redirects back to the carrier (where the
  host pattern navigates after save/cancel). Volto-authored `slate` footers
  are adopted into a somersault on open. Built on
  `plone.blicca.auroraeditor.editing` (auroraeditor ADR 0015).

  The way in is a **Footer** tab on top of the Aurora edit area, between
  Blocks and Content: an `IEditSurfaceTab` subscriber that resolves the nearest
  carrier and is offered only to someone who may modify it. The rendered
  footer element carries no edit chrome of its own, and is suppressed on
  `@@edit-footer` so the content being edited is not repeated below the
  editor.
- Render only an authored (persisted) footer, never the behavior schema's
  slate "Edit" seed: the footer is an Aurora (Plate) container — somersault
  tree plus registered block add-ons' `ploneBlock` nodes — and slate is
  deliberately unsupported.
- Initial release: the footer-blocks chrome pagelet (renders the nearest
  ancestor's `collective.volto.footer` blocks via
  `plone.blicca.auroraeditor.rendering.render_blocks`, ordered before the
  plone.pageletlayout footer rows) and the site-wide blocks-CSS delivery via
  a `plone.pageletlayout.styles` override.
