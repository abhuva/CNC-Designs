import json
import sys

import cadquery as cq
from profiles import ROOT, SIZES

for name in sys.argv[1:] or SIZES:
    q = json.loads((ROOT / "source" / (name + ".json")).read_text())
    labels = [p[0] for p in q["parts"]] + [
        q["names"][q["demo"][0]],
        "Front matching panel",
    ]
    a = cq.importers.importStep(str(ROOT / (name + ".step"))).val()
    ss = a.Solids()
    print(name, len(ss), "solids, checking validity")
    assert len(ss) == len(labels) == 98
    centre = ss[labels.index("Handle")].BoundingBox().center
    assert (
        abs(centre.x - (q["demo"][1] - q["travel"] / 2)) < 0.001
        and abs(centre.z - q["demo"][2] - 164) < 0.001
    )
    assert all(s.isValid() and s.Volume() > 0 for s in ss)
    bs = [s.BoundingBox() for s in ss]
    print("Checking overlapping bounds")
    errors = []
    for i, b in enumerate(bs):
        for j, c in enumerate(bs[:i]):
            if all(
                min(getattr(b, k + "max"), getattr(c, k + "max"))
                - max(getattr(b, k + "min"), getattr(c, k + "min"))
                > 1e-4
                for k in "xyz"
            ):
                v = ss[i].intersect(ss[j]).Volume()
                if v > 0.001:
                    print("Overlap", labels[i], labels[j], v)
                    errors.append((i, j))
    assert not errors
    print(name, "passed at exported pose")
