"""Exercise the survey watchdog without displaying a real interruption alert."""
from unittest.mock import patch
from pathlib import Path
import tempfile,sys,psutil,os
sys.argv=['watch156','alertunit']
os.environ['CLOTH_SURVEY_VERSION']='184'
import watch156 as w
with tempfile.TemporaryDirectory(dir=w.room) as td:
 w.job=Path(td)
 w.page=w.job/'status.html'
 w.failed=w.job/'failure.txt'
 w.log=w.job/'progress.log'
 w.done=w.job/'complete.json'
 w.status('test')
 assert 'refresh' in w.page.read_text(encoding='utf8')
 with patch.object(w.ctypes.windll.user32,'MessageBoxW') as popup,patch.object(psutil,'Process',side_effect=RuntimeError('test interruption')):
  try:w.guard(1234)
  except RuntimeError as error:assert str(error)=='test interruption'
  assert w.failed.exists() and popup.call_count==1 and 'test interruption' in popup.call_args.args[1]
  assert 'refresh' not in w.page.read_text(encoding='utf8')
  print('Interruption and Windows alert dispatch verified with a mock dialog')
assert (w.room/'coverage.js').read_bytes()==(w.room/'stress.js').read_bytes()
