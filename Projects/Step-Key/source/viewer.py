from pathlib import Path
import sys
src=Path(__file__).resolve().parent
if not (src/'workshop.py').exists():
    sys.path.insert(0,str(src.parents[2]/'Tools'/'Automata'))
from automata_view import pages

pages(src,dict(
    TITLE="Step Key", BADGE="Four 16 mm marbles", HEADING="One press, one step",
    GUIDE="Press the broad key, wait for the marble to roll, then let go. Follow the red marble back to the first step.",
    DRIVE="Return", ONCE="Press once", INPUT="Stroke", CHOICE="Marbles",
    LIMIT="The lever drives the comb. Marble travel is illustrative. Actual timing depends on the cut, finish and how long you hold the key."
))
