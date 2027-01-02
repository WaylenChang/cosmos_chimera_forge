"""Reopen the clearance bank and apply the support pass."""
from repair_i import repair
import sys
if __name__=='__main__':repair(sys.argv[1],ground=True)
