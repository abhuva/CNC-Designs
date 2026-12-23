from pathlib import Path
import json
from jinja2 import Environment, StrictUndefined

src=Path(__file__).resolve().parent
repo=src.parents[1]
notes={
 'Juggleboard':'Compact v1.0 · 600 × 960 × 36 mm · Three 12 mm sheets. Separate the layers to see the repeated lower profile.',
 'Tracks':'Modular v1.0 · 118 × 960 per lane. The files include 360 and 600 mm connectors.',
 'Newton':'The assembled view illustrates the mechanism. Parts 1–8 show the V01 DXF profiles with the thicknesses from their filenames.',
 'Puzzle':'Two identical sets of four pieces on the complete sheet. A single set is shown assembled.',
 'Domino-Board/Originals':'These early drawings predate the current removable board. The deck, plates and rail are separate studies.'
}
env=Environment(undefined=StrictUndefined,keep_trailing_newline=True)
template=env.from_string((src/'viewer.template').read_text(encoding='utf-8'))
display=(src.parent/'Rendering/display.html').read_text(encoding='utf-8')
library=(src/'package/build/three.min.js').read_text(encoding='utf-8')
license_text=(src/'package/LICENSE').read_text(encoding='utf-8')
for dest,info in notes.items():
    folder=repo/'Projects'/dest
    data=(folder/'view.json').read_text()
    model=json.loads(data)
    credit = '<div class="origin">Original idea by Craig Quat (<a href="https://www.quatprops.net/">Quatprops</a>)</div>' if dest in {'Juggleboard', 'Tracks', 'Newton', 'Domino-Board/Originals'} else ''
    html=template.render(
        compact_header=dest=='Juggleboard', title=model['name'],
        multiple_views=len(model['views'])>1,
        credit=credit, display=display, data=data, info=info,
        library=library, license_text=license_text,
    )
    (folder/'Review.html').write_bytes(html.encode())
