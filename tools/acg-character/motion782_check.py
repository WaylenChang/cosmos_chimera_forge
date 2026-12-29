"""Re-use only 747 test mechanisms and the equipment-specific viewing directions."""
from motion782_body import OUT,K,rig,prop
from unittest.mock import patch
import motion747_check as check
import motion747_views as views
if __name__=='__main__':
    with patch.object(check,'OUT',OUT),patch.object(views,'OUT',OUT):
        views.render()
        check.check()
