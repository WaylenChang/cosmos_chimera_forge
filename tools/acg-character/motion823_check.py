"""Reopen the packed study and apply the original screens without changes."""

from unittest.mock import patch
import motion822_check as audit
import motion822_direction as direction
from motion823_stage import OUT, STAGE, TAG, META, base, frozen

if __name__ == "__main__":
    with patch.multiple(
        audit, OUT=OUT, STAGE=STAGE, META=META, base=base, profile=frozen
    ):
        audit.audit()
    with patch.multiple(direction, OUT=OUT, STAGE=STAGE, TAG=TAG):
        direction.check()
