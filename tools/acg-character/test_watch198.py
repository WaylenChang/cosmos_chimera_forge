"""Exercise the survey watchdog without displaying a real interruption alert."""
from unittest.mock import patch
from pathlib import Path
import tempfile,sys,psutil,os
sys.argv=['watch156','alertunit']
os.environ.setdefault('CLOTH_SURVEY_VERSION','198')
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
if w.version=='212':
 from cloth212 import room as player
else:
 from cloth197 import room as player
assert (w.room/'coverage.js').read_bytes()==(player/'travel185.js').read_bytes()
assert w.version in ('198','212')
from progress198 import Progress
with tempfile.TemporaryDirectory(dir=w.room) as root:
 path=Path(root)/'clips.jsonl'
 data=(player/'challenge/clips.jsonl').read_bytes()
 progress=Progress()
 path.write_bytes(data[:-2])
 progress.update(path.parent)
 assert progress.clips==2
 path.write_bytes(data)
 progress.update(path.parent)
 assert (progress.clips,progress.frames)==(3,84)
 with path.open('ab') as f:f.write((player/'faces/clips.jsonl').read_bytes())
 page=progress.update(path.parent)
 assert progress.update(path.parent)==page
 assert progress.clips==6 and progress.frames==162 and '162 / 5,935' in page
 print('Partial line recovery, ETA and 162-frame count passed',progress.frames,progress.affected,progress.width)
