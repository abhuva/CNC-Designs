from pathlib import Path
import sys
src=Path(__file__).resolve().parent
if not (src/'workshop.py').exists():
    sys.path.insert(0,str(src.parents[2]/'Tools'/'Automata'))
from automata_view import pages

pages(src,dict(
    TITLE="Twin Tides", BADGE="Hand-cranked toy", HEADING="Around the islands",
    GUIDE="Five boats share one crossing. Follow the red boat from the foot of Mount Rainier to the crater of Mount St. Helens.",
    DRIVE="Drive", ONCE="One turn", INPUT="Crank", CHOICE="Boats",
    LIMIT="The motion is calculated. Test one runner at the crossing before fitting the scenery."
))
