"""Y is the immutable playback and animation source."""
import sys
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parent.parent/'SingleY'))
from build_y import *
Z=OUT/'SingleZ'
