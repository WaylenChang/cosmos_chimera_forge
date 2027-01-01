"""Publish diagnostic windows and review decisions. No lab mark or source file is modified."""
from rig import *
from audit import EXTRA
def generate():
    props=dict(line.split('|') for line in (HERE/'props.txt').read_text(encoding='utf8').splitlines() if line.strip())
    briefs={k:(prop,move) for k,prop,move in [line.split('|') for line in (HERE/'briefs.txt').read_text(encoding='utf8').splitlines() if line.strip()]}
    decisions=json.loads((HERE/'decisions.json').read_bytes())
    records=json.loads((OUT/'screen.json').read_bytes())
    videos=OUT/'video/manifest.json';m=json.loads(videos.read_bytes())
    assert set(decisions)=={r['key'] for r in m['rows']}
    for row in m['rows']:
        k=row['key'];row['best'],row['status'],row['note']=decisions[k]
        row['note']=row['status']+'　'+row['note']
    videos.write_text(json.dumps(m,ensure_ascii=False),encoding='utf8')
    for r in records:
        k=r['key'];r['weak']=r['coverage']<80
        r['inspected']=r['weak'] or k in EXTRA or len(r['runs'])>1
        if r['weak']:assert k in briefs,k
        verdict='未列入本輪抽看'
        if k in decisions:verdict=decisions[k][2]
        elif k in ['soloSmg','soloBlast','soloShot','soloSide','refn141','refn142','refn144']:verdict='近景裁腳或只見上身，保留上身節奏。'
        elif k=='soloBow':verdict='弓型切換，缺完整收勢，需同一把弓連續拍攝。'
        elif k in ['takeBolt','takeFrost','takeShard','soloFan','soloStaff']:verdict='特效掩蓋武器或局部出框，僅參考施力方向。'
        elif k=='takeSweep':verdict='轉體中有 4 個取樣缺失，保留掃擊方向，停止補幀。'
        elif k=='takeSprint':verdict='跑動受欄杆遮擋，改採同類低持跑位或淨背景演員。'
        elif k.startswith('nio') and r['inspected']:verdict='室內背光及高速轉身。僅保留分段對照，不拼接不同估計器。'
        elif k in ['m59_6','m59_11']:verdict='魔物遮住起跳與迴旋路徑，多模型仍欠缺連續人體。停止推算，改拍跳轉。'
        elif k.startswith(('m56_7','m56_12','m63_8','m63_9','m63_13','m65_14')):verdict='可看起手與收勢，遠景手腕與足部不足以固定握點。'
        elif k.startswith('m') and r['inspected']:verdict='戰鬥遠景，魔物、地形或打擊特效使關節難以連續辨識。只參考節奏。'
        elif k.startswith('refn') and r['inspected']:verdict='背拍與衣物遮擋，僅參考武器方向，缺少清晰雙手。'
        elif r['inspected']:verdict='僅取可見方向與節奏，遮擋、視角或特效使整段關節不可靠。'
        r['reason']=verdict
        if k in briefs:
            prop,move=briefs[k]
            view='side' if prop in ['bow','lance','heavy','carbine','pistol'] else 'front three-quarter'
            r['prompt']=f'One original adult virtual mocap performer in contrasting fitted clothes. Locked {view} camera, even light, plain matte floor, single continuous 4 s shot at normal speed. Keep head, both hands, feet, floor contacts and complete prop in frame with 15% margin. {props[prop]} Face screen right, knees soft, feet staggered. Show a still entrance for 0.5 s, load through the rear hip by 1.1 s, perform the main beats at 1.1–2.8 s. {move} Decelerate naturally by 3.5 s, hold a stable exit to 4 s. Fixed limb and prop lengths. No other actors, effects, trails, cuts, interface, camera motion or time remapping.'
    (OUT/'review.json').write_text(json.dumps(records,ensure_ascii=False,indent=1),encoding='utf8')
    weak=[r for r in records if r['weak']]
    print('report',len(records),len(weak),len(briefs),sum(r['inspected'] for r in records))
if __name__=='__main__':generate()
