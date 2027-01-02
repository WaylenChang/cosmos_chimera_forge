import sys
from pathlib import Path
AB_DIR=Path(__file__).resolve().parent
sys.path.insert(0,str(AB_DIR.parent/'SingleAA'))
from base_aa import *
AB=OUT/'SingleAB'
sys.path.insert(0,str(AB_DIR))
