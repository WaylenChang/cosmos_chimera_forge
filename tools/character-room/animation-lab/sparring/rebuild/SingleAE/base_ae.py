import sys
from pathlib import Path
AE_DIR=Path(__file__).resolve().parent
sys.path.insert(0,str(AE_DIR.parent/'SingleAD'))
from base_ad import *
AE=OUT/'SingleAE'
sys.path.insert(0,str(AE_DIR))
