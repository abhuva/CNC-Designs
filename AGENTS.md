# CNC Designs agent guide

This is Marc Bielert’s EigenArts sketchbook for movement and play. Read and follow [WRITING.md](WRITING.md) before writing or editing any public text, including catalogue entries, READMEs, viewer text and captions. Start with the movement a person can make and the experience the design should make possible. Keep the distinction between design intent, digital checks and observed physical use.

## Before editing

1. Run `git status --short --branch`. Preserve existing work. Read the [catalogue](README.md), the affected project README, its generators, and relevant checks.
2. Use Git and GitHub. Always work on a feature branch based on current `origin/main` or continue the existing task branch. Push the feature branch and open a pull request against `main` when requested. **Never push directly to main unless the user explicitly asks for a direct push.** A request to publish a design or open a PR does not grant that exception. Leave merging to the user unless asked.
3. **Run CodeRabbit CLI only when the user explicitly requests a review.** Never initiate a review on your own. For a requested pre-commit review, stage the intended files and run `coderabbit review --uncommitted --agent`. For committed branch work use `coderabbit review --committed --base origin/main --agent`. Inspect the actual findings, fix confirmed issues and rerun affected tests. Run a follow-up review only on a new explicit request.
4. Keep experiments in the local Sketchbook if present. It has separate Git history. Promote only the revision selected by the user. Keep private sketches, local paths, credentials, caches and unrelated files out of commits, reviews, ZIPs and the public website.

## Where to look

- [Projects](Projects/) contains portable design folders. [Contour](Projects/Contour/README.md) shows a two-page viewer, [Domino Board](Projects/Domino-Board/README.md) a modular frame and [Marble Plate](Projects/Marble-Plate/README.md) a family with variants.
- [Project template](Templates/Project/README.md), [component library](Library/README.md) and [workshop notes](Documentation/README.md) cover shared parts, [construction](Documentation/Construction-Principles.md), [materials](Documentation/Materials.md) and [CNC tolerances](Documentation/CNC-Tolerances.md).
- [Tools](Tools/README.md) points to [DXF generation](Tools/DXF/README.md), [Three.js rendering](Tools/Rendering/README.md), [verification](Tools/Verification/README.md) and [original drawings](Tools/Originals/README.md).
- [Website guide](website/README.md), [catalogue data](website/catalog.toml), [Zensical configuration](zensical.toml), [theme](website/theme/main.html), [build script](website/build.py) and [Pages workflow](.github/workflows/pages.yml) control [the public site](https://abhuva.github.io/CNC-Designs/).
- Follow [credits](CREDITS.md) and [licence](LICENSE). Keep creator attribution and third-party licences with the work.

## Design and viewer conventions

- Before changing a viewer or adding a project, read and follow the [viewer architecture and interaction rules](Tools/Rendering/ARCHITECTURE.md). Put common controls in the shared viewer. Shift-drag pans in every model, including over interactive parts. After a shared change run `python Tools/Rendering/rebuild.py` and `python Tools/Rendering/test_viewers.py`.
- Follow [BRANDING.md](BRANDING.md) when choosing EigenArts artwork. Use the same E on its own and in the signature. The Juggleboard model uses the full signature. Tracks still uses the earlier figure.
- For two-sided CNC parts, follow the [registration convention](Documentation/Two-Sided-Machining.md). Include paired face drawings, the flip axis, pin and check holes in the waste, and a scrap test.
- Keep dimensions in millimetres. Document stock, hardware, secondary operations, clearances and remaining bench tests. Ask when a missing design decision materially changes the mechanism. Avoid claiming safety, therapeutic benefit or successful physical use from a model.
- Preserve original DXFs byte for byte and check their inventory hashes. For generated projects edit the project source, rebuild only affected outputs, and check that the README, CAD, render and viewer agree.
- Use Three.js for interactive models. Keep `Review.html` usable offline, with a top-left link to the catalogue and [shared controls](Tools/Rendering/README.md). Use a single perspective camera and [Studio / Flat lighting](Tools/Rendering/lighting.html) in the top-right of the viewport, as in Juggleboard. Use the shared Render and Design notes header on both pages, with project controls in the right sidebar. Use the active camera for picking. Check both pages and both lighting modes. Keep companion pages and downloads relative within the exported folder.
- Use Zensical for the static site. Add the README row, catalogue entry and perspective WebP preview for a new project. The image opens the 3D viewer and the link below opens the project page. Keep Draft until there is a working physical build. Only then set `released = true`.
- Follow the [versioning guide](website/README.md#versions-variants-and-studies). Keep one catalogue card per project. Set the build status for each edition separately. Preserve the published files, version URLs and download links when a new edition becomes current.

## Verify and hand off

Run the project's targeted checks first. Stage new project assets explicitly before running `python website/build.py` from the repository root with the [website requirements](website/requirements.txt) installed. Packaging uses Git’s file list and working-tree contents. Keep `website/generated/` and `site/` out of Git.

Preview the generated site and open the extracted ZIP offline. Check desktop and narrow layouts, navigation, controls, drawings and downloads. Run `python Tools/Rendering/test_exports.py` to verify every ZIP can regenerate its pages without the repository. Review `git diff --cached --stat` for unexpected changes. Report the checks run, unresolved limitations and PR link. Merging to main triggers the GitHub Pages build.
