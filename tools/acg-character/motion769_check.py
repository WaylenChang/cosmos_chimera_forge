"""Full fitted skin and knife check on 769, using 616 geometric fixtures."""
import sys
from unittest.mock import patch
from motion769_body import OUT,evidence
import motion616_check as c
if __name__=='__main__':
    evidence()
    with patch.object(c,'OUT',OUT):c.run('--fast' in sys.argv)
