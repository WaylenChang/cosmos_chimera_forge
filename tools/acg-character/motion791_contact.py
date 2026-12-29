"""Reuse the 788 mounted mesh check and 787 independent digit and rotation checks."""

import os
import sys
import runpy
from unittest.mock import patch

os.environ["OPENBLAS_NUM_THREADS"] = "1"
from motion791_stage import base, OUT, STAGE, SPEC
import motion787_body as body

if __name__ == "__main__":
    if "--digits" in sys.argv:
        sys.argv.remove("--digits")
        with patch.multiple(body, OUT=OUT, STAGE=STAGE, SPEC=SPEC):
            runpy.run_module("motion787_check", run_name="__main__")
    else:
        with patch.multiple(base, BODY=OUT, OUT=OUT, STAGE=STAGE, SPEC=SPEC):
            runpy.run_module("motion788_contact", run_name="__main__")
