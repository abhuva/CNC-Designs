"""Cord lanes. DXF X across the lane, Y measured from the first end, mm."""

LENGTH, WIDTH = 960, 120
INSET = 34.5
STATIONS = (INSET, LENGTH-INSET)
GROOVE = 6.2
OD, ID = 6, 4
SHEET = 12
FLOOR = SHEET - GROOVE  # Measured from the lower face of the middle sheet.
AXIS = SHEET + FLOOR + OD/2
GROOVE_FILE = f"Middle-Upper-{GROOVE:g}mm"
GROOVE_LAYER = f"Upper_{GROOVE:g}mm"
CORD = 3  # Nominal braid. Fit the threading-end tassel after passing the tube.
# Larger allowance for the painted four-lane range. Preserve the earlier magnetic drawings.
SOCKET_PLAY = 1.0


def channels(folder):
    import ezdxf
    # This operation is symmetric when turned over about the long axis.
    doc = ezdxf.new("R2000",units=4)
    doc.layers.add(GROOVE_LAYER)
    for y in STATIONS:
        a,b = y-GROOVE/2,y+GROOVE/2
        doc.modelspace().add_lwpolyline([(-4,a),(WIDTH+4,a),(WIDTH+4,b),(-4,b)],
                                      close=True,dxfattribs={"layer":GROOVE_LAYER})
    output = folder / (GROOVE_FILE + ".dxf")
    doc.saveas(output)
    d = ezdxf.readfile(output)
    assert d.units == 4 and len(d.modelspace())==2 and not d.audit().errors
