"""One side of the plate and one radial section at actual size on A4."""
from geometry import ROOT, FULL, TRACKS, BALL, WIDTH, R, parameters, COUNT, SPAN, REV
out=[f'''<!doctype html><html lang="en"><meta charset="utf-8"><title>Marble Plate · 1:1 hand check</title>
<style>@page{{size:A4 portrait;margin:0}}body{{margin:0;background:#eee}}svg{{display:block;background:white;margin:auto;font:3.6px Arial,sans-serif;fill:#183e39}}</style>
<svg xmlns="http://www.w3.org/2000/svg" width="210mm" height="296mm" viewBox="0 0 210 296">
<defs><clipPath id="window"><rect x="30" y="46" width="150" height="122"/></clipPath></defs>
<text x="20" y="20" font-size="8">Marble Plate  /  {COUNT} tracks  /  {REV}</text>
<text x="20" y="30">Print on A4 at 100% with margins off. Check the scale bar before trying the spacing.</text>
<text x="20" y="37">Rest a fingertip on each dot, then trace the arcs. Turn the sheet around for your other hand.</text>
<g transform="translate({(140-R)/2:g} 0)">
<g clip-path="url(#window)" fill="none" stroke="#69837c" stroke-width=".34">''']
add=out.append
def circle(x,y,r,colour):
    add(f'<circle cx="{x}" cy="{y}" r="{r}" fill="{colour}"/>')
circle(30,107,R,'#f3eadc')
for t in TRACKS:
    r=t['radius']
    add(f'<circle cx="30" cy="107" r="{t["left"]+WIDTH/2}" stroke="#fff" stroke-width="{WIDTH}"/>')
    add(f'<circle cx="30" cy="107" r="{r}" stroke-dasharray="2 1"/>')
add('</g>')
for t,col in zip(TRACKS,parameters()['colours']):
    circle(30+t['radius'],107,BALL,col)
add(f'''<path d="M70 173v6m0 -3h{SPAN:g}m0 -3v6" stroke="#183e39" stroke-width=".35"/>
<text x="{70+SPAN/2:g}" y="182" text-anchor="middle">{SPAN:g} mm between first and last centres</text></g>
<text x="20" y="198" font-size="5">Radial section  /  centre to rim  /  25 mm overall</text>''')
add(f'<g transform="translate({(140-R)/2:g} 0)">')
pts=' '.join(f'{30+x:.4f},{251-y:.4f}' for x,y in FULL.sampled())
add(f'<polygon points="{pts}" fill="#f3eadc" stroke="#866340" stroke-width=".32"/>')
for t,col in zip(TRACKS,parameters()['colours']):
    circle(30+t['radius'],251-t['ballZ'],BALL,col)
add(f'''<path d="M69 248 L61 259 H47" fill="none" stroke="#183e39" stroke-width=".28"/>
<text x="64" y="261">{TRACKS[0]['floor']:g} mm minimum wood beneath the first groove</text></g>
<path d="M30 274v5m0 -2.5h100m0 -2.5v5" stroke="#183e39" stroke-width=".4"/>
<text x="136" y="278">100 mm scale check</text></svg></html>''')
(ROOT/'Hand-Check.html').write_text('\n'.join(out),encoding='utf-8')
