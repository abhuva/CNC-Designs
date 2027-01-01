"""Regenerate the single lane from the immutable Tracks inventory."""
import sys
from pathlib import Path
import ezdxf
root = Path(__file__).resolve().parents[2]
sys.path.insert(0,str(root/"Tools/Originals"))
from build import PROJECTS, check, board
if __name__ == "__main__":
    ezdxf.options.write_fixed_meta_data_for_testing=True
    check(PROJECTS/"Tracks/v1.0")
    board(PROJECTS/"Cord-Tracks",track=True,cord=True)
