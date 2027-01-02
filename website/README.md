# Publishing CNC Designs

Pull requests targeting `main` run the full site build and link checks without uploading or deploying a Pages artifact. Merging a pull request into `main` rebuilds [the catalogue](https://abhuva.github.io/CNC-Designs/) and deploys it with [GitHub Actions](https://github.com/abhuva/CNC-Designs/actions/workflows/pages.yml). The workflow can also be started manually. Pages uses the GitHub Actions source.

## While the model loads

The hosted viewers show the catalogue image until Three.js draws its first frame. Earlier editions without a catalogue card use their own cover. The [site builder](build.py) moves the inline scripts into `files/viewer/` and loads them in order with `defer`. Identical scripts share a URL so the browser can reuse them. The [preview template](theme/viewer-preview.html) keeps the still image visible if the download fails. The ZIPs retain the self-contained pages.

After building the site, run `python website/test_viewer_preview.py` with Playwright and Edge. The test pauses the script downloads to check the still image, then checks the interactive view, an interrupted download and a browser without WebGL.

## Workshop and learning pages

See the [website review](../Documentation/EigenArts-Website-Review.md) for the audiences, evidence and design decisions. The four destinations share the existing sketchbook catalogue. The hosted `/workshop/` uses the portable viewer, with relative site links and the animated signature. `?lang=de` selects German. The English `/learn/` and German `/spielen/` pages use [the same short game descriptions](shop/games.json) as the workshop. Keep stable game IDs for links such as `/workshop/#try-echo`. Longer teaching material stays on CircusWiki and Campus NICA.

[Set links](shop/sets.js) use the versioned fragment `#s1-` with six digits per piece for kind, coating, shade, mark, roundover and magnets or board support. Keep the order of the field lists stable. Decode only valid configurations. A link previews the pieces before adding them to a saved set. Current example prices apply. The local QR generator is [qrcode-generator 2.0.4](https://www.npmjs.com/package/qrcode-generator/v/2.0.4) by Kazuhiko Arase, with the MIT notice in [the vendored script](shop/qrcode.js). No remote QR service or tracking is involved. Print / PDF uses the browser print dialog. Local preview links stay local. The offline copy points to the public site for sharing and companion projects.

Run `python website/test_workshop.py` after the site build. It checks the learning filters, German and English views, configured links, printing, magnet mismatch messages, project downloads and narrow screens under a simulated GitHub Pages prefix. Run `python website/shop/test_shop.py` on a freshly extracted `Cord-Shop/Review.html` to test without a network.

## Cord Shop draft project

The regular build includes [Cord Shop](../Projects/Cord-Shop/README.md) in Drafts. Open `/cord-shop/` for the project or `/files/Cord-Shop/Review.html` for the configurator. The project embeds the common Three.js stage, both cord wraps and the same lane models as the technical viewers. Its ZIP includes a snapshot of the models for offline regeneration. The preview has no payment or order endpoint. A mail link opens a draft in the visitor’s own email application. Prices in `website/shop/products.js` are examples. The browser saves a selected set locally and can export a text list.

The standalone Juggleboard uses the [v2.0 curved lane profiles](../Projects/Juggleboard/README.md). The shop build reads the 960 × 600 mm assembly, dowels, ball positions and rounded rolling profile from the viewer data. The options generator uses the plain profiles and signature DXF for the square top, the unmarked roundover, the engraved top and both inks. It also checks the ball path. Sage spray remains the default. Choose four 25 × 15 mm screw-on feet under two 12 mm layers or a third sheet using the lower profile and longer dowels. Saved boards from before this choice default to feet. The [build guide](../Projects/Cord-Shop/Review.html#features) uses the same scene to demonstrate both bases, joints, edges, coatings and two five-lane examples. Saved sets show standalone boards separately from the connected row. The original drawings stay unchanged.

Tracks, Domino, Curves and Pendulum all use two shared cords. **Cord only** includes both cords and the guides. **Cord + magnets** adds pockets and hardware while keeping the cords. Both ends of the row need to line up for threading. The magnet option adds a pull across a seam only if both lanes have magnets. The wraps use the shared braid and stick model from `Tools/Cord/wrap.js`. The last tassel goes on after threading. Slippage, retention and spare cord storage still need a workshop trial.

After changing a lane, follow the [Cord build sequence](../Tools/Cord/README.md), including the optional cuts. Run `python website/build_shop.py`, then `python website/shop/previews.py` to refresh the product pictures and run the shop build again to copy them. The standalone development copy in `site/shop` is temporary. Run `python website/build.py` to rebuild the whole catalogue. Use `python website/shop/test_shop.py` with Playwright and Edge to check mixed sets, both connection choices, pricing, motion and the text export.

## About and credits

Edit [about.md](about.md) for Marc’s introduction and [CREDITS.md](../CREDITS.md) for the separate licence and credits page. The former Workshop licence fragment leads to the sharing terms. The [workshop documentation](../Documentation/README.md) and [component library](../Library/README.md) remain in the repository.

## Add a design

Follow the [public writing guide](../WRITING.md) for project descriptions, captions and notes.

1. Put the complete design in `Projects/Design-Name/` with its README, cover render, offline `Review.html` and `Notes.html`. Use relative links within the project. Keep the third-party licences with the files. Each card image opens the viewer and the link below it opens the project page. Include the top-left Home link from the existing viewer templates. The site builder makes this link relative for local previews and keeps the public URL in ZIP downloads.
2. Add a `[[project]]` entry in [catalog.toml](catalog.toml) and a row to the [repository catalogue](../README.md). For an original drawing set, use `archive = true` and include an `Originals.json` inventory. The build checks the list of DXFs and their SHA-256 digests before packaging.
3. Render the new home page card as described below. Stage the new files with Git before previewing. The builder reads the Git file list to package each project with its source and credits. Both Marble Plate versions travel in the same archive.
4. Preview the site and extracted ZIP. Commit and push your feature branch, then open a pull request against `main`. See [the workflow guide](../AGENTS.md).

## Versions, variants and studies

Keep the current design at the project root. Add each related design in a subfolder with its own catalogue record, README, model, Render and Design notes. Set `parent` to the main slug and give every member a short `label`. The top-level entry supplies the categories and the one catalogue card. Set `relation` on each child.

| Relation | When to use it | Example |
| --- | --- | --- |
| `version` | One published design succeeds another | Juggleboard v2.0 and the original v1.0 |
| `variant` | Different configurations coexist | Marble Plate with three or five tracks |
| `study` | Earlier explorations document how a design developed | Domino Board’s early drawings |

For versions, give each edition a unique `edition` such as `v2.0`. Keep the main slug stable and give the current edition a distinct `permalink`. For example, `juggleboard/` opens the current design and `juggleboard-v2/` identifies v2.0. When a new edition takes over, move the previous edition to its own subfolder, use its old permalink as its slug and keep its edition ID. Keep old drawing links working. Set `released` only for editions built in wood. A finished version keeps the shared card in Finished builds while a newer draft carries its own status.

Each version gets a ZIP with its own drawings, instructions, viewer and rebuild sources. The other edition opens online from that ZIP. The family ZIP keeps every edition together and all selectors relative for offline use. Variants and studies share a family ZIP. Test all paths with `python Tools/Rendering/test_exports.py` after building the site.

## Companion pages

All projects use [the shared viewer](../Tools/Rendering/ARCHITECTURE.md) for a Three.js inspection view, an [optional finished render](../Tools/Rendering/ARCHITECTURE.md#inspect-and-render) and a separate `Notes.html`. The website build regenerates the catalogue’s viewers. Run `python Tools/Rendering/rebuild.py` to regenerate them separately. Use the [inspection viewer](../Tools/Rendering/ARCHITECTURE.md#a-model-you-can-inspect) for a new static model. Follow the [browser checks](../Tools/Rendering/README.md#rebuild) before packaging. The shared header uses relative links and marks the active page with `aria-current="page"`. The builder rewrites Home on both hosted pages and the README link on the notes page. The ZIP retains the local README link and public Home link.

## Sketchbook sections and filters

Projects start in **Drafts** and can stay there indefinitely. Set `released = true` in the [catalogue](catalog.toml) only when a working physical build exists. This moves the project into **Finished builds**. The `archive` flag preserves original drawings independently of build status.

Give each top-level project one or more keys from the catalogue’s `[categories]` table, for example `categories = ["juggling", "runs"]`. The table supplies the names and order of the filters. Related versions stay on the same card and count once. With scripts disabled, both sections and all links remain available. Try `?category=runs&stage=draft#projects` to check a combined filter.

## EigenArts identity

The header starts with the [EigenArts signature](../Branding/EigenArts.svg). Hover over it, tap it or press Enter on the focused logo. The capybara climbs onto the letters and falls asleep. With reduced motion enabled, he appears and disappears immediately. Keep `EigenArts` as the accessible name of the link. See [BRANDING.md](../BRANDING.md) for the artwork, [browser icon](assets/mark.svg) and [sleeping pose](../Branding/EigenArts-capybara.svg).

Click or tap the sleeping capybara to wake him. He climbs down, loses his orange in a forward roll and walks off to the left. A second later he runs back, picks up the orange in his mouth and gallops off to the right. Move the pointer away and back to play it again. On the homepage, Enter on the logo also wakes him. On inner pages the lettering still links home. The sleeping pose carries over between pages in the same tab when session storage is available. Reloading starts with the plain signature.

The builder copies the master to `studio/eigenarts.svg`. The header centres its 1392-unit width on the 1536-unit [animation stage](theme/capybara.html), which places the signature 226 units lower in the stage coordinates. The [animation](assets/capybara.js) keeps the lettering still and holds its final pose for sleep. He comes from the right, turns his back at “igen” and grips the tops of the g and n. His hind paws push off the open tail of the g and the sloping stem of the n. If the drawing changes, check those contacts in both directions, the resting paws, the roll and the orange pickup.

## Perspective previews

The home page uses [WebP renders](assets/previews/) named after each top-level project slug. The dimensioned illustration and the images on individual project pages have separate sources. Pages serves the committed previews, so the website build needs no Blender installation.

After changing a model, use Python 3.13 with the Blender module in a separate rendering environment. From the repository root, render a single card with the following commands.

```powershell
python -m pip install bpy==5.3.1
python website/render_previews.py newton
```

Cord projects use the perspective render from the shared viewer. After updating a lane, refresh its 912 × 600 `Overview.png` in Render mode with the controls hidden. Run `python website/render_previews.py cord-pendulum` with the corresponding slug to make the WebP from that image.

Step Key Puzzle renders directly from its Three.js viewer. For this card install Node.js, Playwright and its Chromium browser, or set `CHROMIUM_PATH` to an installed Chromium executable. From `Projects/Step-Key-Puzzle`, run `node source/previews.cjs --card ../../website/assets/previews/step-key-puzzle.webp` to render it without Blender.

Omit the slug to render all cards. The [renderer](render_previews.py) reuses the project geometry, materials and lighting. It fits the perspective camera to the projected model at each card’s aspect ratio. For a new geometry format, adapt `studio()` to load the assembly. Commit the updated WebP files with the design.

## Local preview

From the repository root with Python 3.13 on Windows, run the following.

```powershell
python -m venv .venv
.venv/Scripts/python -m pip install -r website/requirements.txt
.venv/Scripts/python website/build.py
.venv/Scripts/python -m http.server 8000 --bind 127.0.0.1 --directory site
```

Open [localhost](http://127.0.0.1:8000/). The builder stages the project notes and downloads in `website/generated/`, runs a strict Zensical build and checks local links and fragment identifiers in the generated pages. Change the project files, [catalogue](catalog.toml), [theme](theme/main.html) or [assets](assets/) and run the builder again. Treat `website/generated/` and `site/` as disposable output.
