from geometry import ROOT
import ezdxf
from ezdxf.addons.drawing import matplotlib as plot
d=ezdxf.readfile(ROOT/'DXF'/'00_Review.dxf')
plot.qsave(d.modelspace(),str(ROOT/'Drawing.png'),dpi=120,size_inches=(13,12))
