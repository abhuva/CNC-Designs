from pathlib import Path
import sys
src=Path(__file__).resolve().parent
if not (src/'workshop.py').exists():
    sys.path.insert(0,str(src.parents[2]/'Tools'/'Automata'))
from automata_view import pages

pages(Path(__file__).resolve().parent,dict(
    TITLE="Pole Flip", REVISION="R04", BADGE="Side crank · Three gears", HEADING="Follow the teal gear",
    GUIDE="Turn the handle on the right. Follow one colour as it passes between the wheels, then try it with all three.",
    DRIVE="Drive", ONCE="One turn", INPUT="Crank", CHOICE="Travellers",
    LIMIT="The motion follows the calculated path. Check the handoff with one gear before loading the other two."
))
