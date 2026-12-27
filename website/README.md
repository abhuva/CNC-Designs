# Publishing CNC Designs

Pull requests targeting `main` run the full site build and link checks without uploading or deploying a Pages artifact. Merging a pull request into `main` rebuilds [the catalogue](https://abhuva.github.io/CNC-Designs/) and deploys it with [GitHub Actions](https://github.com/abhuva/CNC-Designs/actions/workflows/pages.yml). The workflow can also be started manually. Pages uses the GitHub Actions source.

## About and credits

Edit [about.md](about.md) for Marc’s introduction and [CREDITS.md](../CREDITS.md) for the separate licence and credits page. Older Workshop links redirect to About or to the sharing terms. The [workshop documentation](../Documentation/README.md) and [component library](../Library/README.md) remain in the repository.

## Add a design

Follow the [public writing guide](../WRITING.md) for project descriptions, captions and notes.

1. Put the complete design in `Projects/Design-Name/` with its README, cover render, offline `Review.html` and `Notes.html`. Use relative links within the project. Keep the third-party licences with the files. Each card image opens the viewer and the link below it opens the project page. Include the top-left Home link from the existing viewer templates. The site builder makes this link relative for local previews and keeps the public URL in ZIP downloads.
2. Add a `[[project]]` entry in [catalog.toml](catalog.toml) and a row to the [repository catalogue](../README.md). For a variant, set `parent` to the main entry’s slug and put the files inside the same project folder. Use the Marble Plate as an example. Set `label` for the short link between versions. For an original drawing set, use `archive = true` and include an `Originals.json` inventory. The build checks the list of DXFs and their SHA-256 digests before packaging.
3. Render the new home page card as described below. Stage the new files with Git before previewing. The builder reads the Git file list to package each project with its source and credits. Both Marble Plate versions travel in the same archive.
4. Preview the site and extracted ZIP. Commit and push your feature branch, then open a pull request against `main`. See [the workflow guide](../AGENTS.md).

## Companion pages

All projects use [the shared layout](../Tools/Rendering/README.md) for a Three.js render and a separate `Notes.html`. Run `python Projects/Contour/source/viewer.py` to generate both pages. Their shared header uses relative links and marks the active page with `aria-current="page"`. The builder rewrites Home on both hosted pages and the workshop link on the notes page. The ZIP retains the local README link and public Home link.

## Sketchbook sections and filters

Projects start in **Drafts** and can stay there indefinitely. Set `released = true` in the [catalogue](catalog.toml) only when a working physical build exists. This moves the project into **Finished builds**. The `archive` flag preserves original drawings independently of build status.

Give each top-level project one or more keys from the catalogue’s `[categories]` table, for example `categories = ["juggling", "runs"]`. The table supplies the names and order of the filters. Related versions stay on the same card and count once. With scripts disabled, both sections and all links remain available. Try `?category=runs&stage=draft#projects` to check a combined filter.

## EigenArts identity

The header uses the [signature with the capybara](assets/eigenarts.png). CSS crops the blank margins. Keep `EigenArts` as the image description. See [BRANDING.md](../BRANDING.md) for when to use the original figure, the signature or the capybara version.

## Perspective previews

The home page uses [WebP renders](assets/previews/) named after each top-level project slug. The dimensioned illustration and the images on individual project pages have separate sources. Pages serves the committed previews, so the website build needs no Blender installation.

After changing a model, use Python 3.13 with the Blender module in a separate rendering environment. From the repository root, render a single card with the following commands.

```powershell
python -m pip install bpy==5.3.1
python website/render_previews.py newton
```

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
