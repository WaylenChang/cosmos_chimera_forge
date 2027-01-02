import sys
from pathlib import Path
AF_DIR=Path(__file__).resolve().parent
sys.path.insert(0,str(AF_DIR.parent/'SingleAD'))
from base_ad import *
AF=OUT/'SingleAF'
sys.path.insert(0,str(AF_DIR))
