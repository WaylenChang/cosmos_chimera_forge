from pathlib import Path
import sys
AA_DIR=Path(__file__).resolve().parent
sys.path.insert(0,str(AA_DIR.parent/'SingleZ'))
from base_z import *
AA=OUT/'SingleAA'
sys.path.insert(0,str(AA_DIR))
