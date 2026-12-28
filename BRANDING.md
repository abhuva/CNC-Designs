# EigenArts · The E and the signature

**Marc Bielert chose this design on 27 December 2026.**

I want the figure to read as someone in motion and as the first letter of **EigenArts**. The smooth lower curve makes the E easier to read. The shorter oval looks more like a head. The same E now works on its own and in the full name.

In German, *Eigenart* means a distinctive quality or character. The orange **Arts** brings out the second reading. In black, the capital A marks the start of *Arts*. The same tapering strokes run through the whole name.

## Artwork

[EigenArts.svg](Branding/EigenArts.svg) is the editable master. The E, *igen* and *Arts* have separate groups. Each letter has an outline, so opening the file requires no fonts. The PNGs have transparent backgrounds.

| Use | SVG | PNG |
| --- | --- | --- |
| Full signature | [Colour](Branding/EigenArts.svg) | [4176 × 1332](Branding/EigenArts.png) |
| Full signature in one ink | [Black](Branding/EigenArts-black.svg) | [4176 × 1332](Branding/EigenArts-black.png) |
| E on its own | [Colour](Branding/EigenArts-mark.svg) | [2060 × 2060](Branding/EigenArts-mark.png) |
| E in one ink | [Black](Branding/EigenArts-mark-black.svg) | [2060 × 2060](Branding/EigenArts-mark-black.png) |
| Sleeping capybara | [Colour](Branding/EigenArts-capybara.svg) | [4176 × 1368](Branding/EigenArts-capybara.png) |

![EigenArts with the sleeping capybara](Branding/EigenArts-capybara.svg)

## Details to keep

- The long axis of the head rises **42°** to the right. It is **22% shorter** than the first custom lettering study. The short axis and centre stay fixed. In the master, the ellipse has radii 41.5 and 30.91. SVG uses a negative rotation because its y axis points down.
- The E and *igen* use indigo `#170950`. The head and all four letters of *Arts* use orange `#ff6800`. The [browser icon](website/assets/mark.svg) uses a white E on indigo and keeps the orange head.
- The figure supplies the first letter. Write **EigenArts** in plain text and image descriptions. Use **Halle** separately when the location matters. *Gemeinsam in Bewegung* can stand on its own as a quote.
- The [website](website/README.md#eigenarts-identity) starts with the plain signature. The capybara is optional.

## Workshop

The [Juggleboard model](Projects/Juggleboard/Stamp.png) uses the full signature along one short edge. [Tracks v2.0](Projects/Tracks/Stamp.png) uses the standalone E between the dowels at one end. The [underside](Projects/Tracks/Underside.png) carries the signature on one rail and “Magnets V2.0” on the other. The [version lettering](Tools/Originals/Tracks-label.svg) keeps the lowercase strokes of the signature with smaller capitals. Only engrave that label on tracks containing magnets. The original drawings stay unchanged. The fine strokes need a trial cut.

## Rebuilding the exports

The site builder copies the master directly into the website. It needs no graphics software. To refresh the other files after a change, build the site first and then run `node Branding/export.cjs` from the repository root with Playwright and its Chromium browser installed. Set `CHROMIUM_PATH` to use another local Chromium executable. The exporter reads the sleeping pose from the built site. It also writes the browser icon, so rebuild the site after changing that icon.
