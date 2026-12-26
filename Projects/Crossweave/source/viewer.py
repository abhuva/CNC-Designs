from pathlib import Path
import sys
src=Path(__file__).resolve().parent
if not (src/'workshop.py').exists():
    sys.path.insert(0,str(src.parents[2]/'Tools'/'Automata'))
from automata_view import pages

pages(src,dict(
    TITLE="Crossweave", BADGE="Five counters", HEADING="Change wheels",
    GUIDE="Start with one counter. Turn the crank slowly and follow the red disc across the centre without changing your hand direction.",
    DRIVE="Drive", ONCE="One slot", INPUT="Crank", CHOICE="Counters",
    LIMIT="The guide sets the intended path. Test the crossing at low speed before adding counters."
))
