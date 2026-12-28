# Publishing CNC Designs

Pull requests targeting `main` run the full site build and link checks without uploading or deploying a Pages artifact. Merging a pull request into `main` rebuilds [the catalogue](https://abhuva.github.io/CNC-Designs/) and deploys it with [GitHub Actions](https://github.com/abhuva/CNC-Designs/actions/workflows/pages.yml). The workflow can also be started manually. Pages uses the GitHub Actions source.

## About and credits

Edit [about.md](about.md) for Marc’s introduction and [CREDITS.md](../CREDITS.md) for the separate licence and credits page. Older Workshop links redirect to About or to the sharing terms. The [workshop documentation](../Documentation/README.md) and [component library](../Library/README.md) remain in the repository.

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
