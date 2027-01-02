import sys
from pathlib import Path
AD_DIR=Path(__file__).resolve().parent
sys.path.insert(0,str(AD_DIR.parent/'SingleAC'))
from base_ac import *
AD=OUT/'SingleAD'
sys.path.insert(0,str(AD_DIR))
