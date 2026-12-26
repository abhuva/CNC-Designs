from pathlib import Path
import sys
src=Path(__file__).resolve().parent
if not (src/'workshop.py').exists():
    sys.path.insert(0,str(src.parents[2]/'Tools'/'Automata'))
from automata_view import pages

pages(Path(__file__).resolve().parent,dict(
    TITLE="Three-Gear Cascade", REVISION="R04", BADGE="Mechanical toy", HEADING="Juggling in wood",
    GUIDE="Turn the crank or press Play. Three coloured gears trace a three-ball cascade. Guide shows what steers them through the middle.",
    DRIVE="Drive", ONCE="One turn", INPUT="Crank", CHOICE="Travellers",
    LIMIT="The motion follows the calculated path. Check the handoff with one gear before loading the other two."
))
