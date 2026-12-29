"""Index the verified catalog and the accessory checks from one signed replay."""

import csv
import json
import sys
from stage418 import ROOM, HERE, URL, release, catalog
from compare417 import load, EXTRAS

ALIASES = dict(
    zip(
        "Sword Shield Greatsword Axe Dagger Wand Spear MagicStaff Scythe WarBanner Boomerang Pickaxe FishingRod ForgeHammer ForgeTongs ForageSickle Ladle CookingPot GreataxeHammer Longbow HeavyCrossbow HarpoonGun Blowgun Sickle Sling DivingMask DivingRebreather MountSaddle ClimbingRopeCoil OverloadBracer WeaponScabbard GliderWing CaptureCard CaptureCube CaptureBead FieldBeacon FieldTrap ReviveBrazier HealingPotion CreatureTreat ClimbingPiton AdventureHandbook Pack".split(),
        "單手劍 盾 大劍 單手斧 匕首 魔杖 長槍 法杖 大鐮 軍旗 回力鏢 十字鎬 釣竿 鍛造錘 鍛鉗 採集鐮 湯杓 料理鍋 雙手斧 長弓 重弩 魚叉槍 吹箭筒 鎖鐮 投石索 潛水面罩 呼吸器 馬鞍 攀爬繩 指令護腕 劍鞘 滑翔翼 符籙卡 魔術方塊 琉璃珠 信標 陷阱 復甦火盆 藥水 點心 攀岩釘 冒險手冊 背包".split(),
        strict=True,
    )
)
EXTRA = set(
    "weapon_draw weapon_sheathe glide mount_idle mount_run climb_idle climb_move command_attack command_recall command_overload command_point swim_idle swim_move dive_idle dive_move".split()
)


def focus(key, gear):
    for test, note in (
        ("weapon_", "劍身沿鞘口退出，離鞘後再轉向。留意轉向時劍尖與身體的距離。"),
        ("bow_", "左手穩住弓身，右手勾弦，放箭後手指張開。弦與箭尾需另外檢查。"),
        ("sword_shield", "盾面朝前，右手從盾側進攻。留意劍格與盾緣。"),
        ("mount_", "兩手分握韁繩。這裡只檢查鞍具，沒有坐騎接觸面。"),
        ("glide", "兩手分握吊帶把手。檢查翼面與頭頂的間距。"),
        ("climb_", "攀岩釘與繩圈分別固定於手和背包。尚無攀爬牆面。"),
        ("dive_", "檢查面罩與呼吸器在俯身時的方向和固定位置。"),
        ("spear_", "檢查兩手前後順序、槍尖指向與槍尾回收。"),
        ("sweep", "檢查橫掃方向、命中前後的速度與剎停姿勢。"),
        ("mine_", "檢查前手引導、後手發力與鎬尖下落。未接入礦脈。"),
        ("throw_", "檢查離手前後的軌跡與手指張開時機。"),
        ("cannon_", "檢查槍托、前握把與發射軸的相對位置。"),
        ("roll", "確認根骨位移方向、縮身與展開。"),
        ("fish_", "檢查竿尖與持竿方向。未模擬魚線張力。"),
        ("command_", "檢查護腕隨前臂轉向、手勢與目標方向。"),
        ("cook_", "對照鍋口和湯杓的活動範圍。"),
        ("forge", "右手錘擊，左手持鉗。尚無鐵砧或工件。"),
    ):
        if test in key:
            return note
    return (
        "檢查持握、出力、事件與回收。"
        if gear
        else "對照動作目的，檢查支撐、重心和回復。"
    )


FIXES = "idle mine_pick sup_war_banner_plant atk_ranged_arc_l atk_ranged_arc_r".split()


def build(primary, correction=None):
    source = load(primary, "trace")
    assert len(source["clips"]) == 159 and source["summary"]["ticks"] == 5723
    assert load(correction or primary, "served")["studio.js"] == release.digest(
        ROOM / "studio.js"
    )
    patch = {}
    if correction:
        assert load(correction, "mount") == load(primary, "mount")
        assert (
            load(correction, "served")["amemori_sumiha-astra_fit.glb"]
            == load(primary, "served")["amemori_sumiha-astra_fit.glb"]
        )
        patch = load(correction, "trace")["clips"]
        assert set(patch) == {"chr_" + k for k in FIXES}
        assert patch["chr_idle"]["rows"] == source["clips"]["chr_idle"]["rows"]
        assert (primary / "studio.js").exists() and release.digest(
            primary / "studio.js"
        ) == load(primary, "served")["studio.js"]
    if correction:
        from direction418 import directions

        checks = directions(primary, correction)
        assert all(r[-1] == "通過" for r in checks)
    else:
        checks = []
    assert {k[4:] for k, c in source["clips"].items() if c.get("accessories")} == EXTRA
    spec = catalog()
    rows = []
    entries = []
    for key, old in source["clips"].items():
        short = key[4:]
        full = short in EXTRA
        folder = correction if key in patch else primary
        clips = patch if key in patch else source["clips"]
        c = clips[key]
        assert len(c["rows"]) == old["n"] and c["ev"] == old["ev"]
        if full:
            assert c.get("accessories"), key
        if key in spec:
            _, _, events, name = spec[key]
        else:
            events, name = [], EXTRAS[short]
        gear = c["gear"] + c.get("accessories", [])
        if c.get("prop"):
            gear.append(c["prop"])
        if short == "backpack_open":
            gear.append("Pack")
        if short == "cook_camp":
            gear.append("CookingPot")
        labels = [ALIASES.get(k, k) for k in gear]
        ev = "　".join(e["name"] + " @ " + str(e["frame"]) for e in events)
        i = list(clips).index(key)
        hands = c.get("skin", [])
        if hands:
            assert len(hands) == c["n"]
        pads = []
        for j, idx in enumerate(c.get("details", [])):
            label = "右手" if hands[c["ev"]][j][1] == "Right" else "左手"
            pads.append([f"{folder.name}/grip{idx // 20}.jpg", idx % 20, label])
        delta = [
            r[0]
            for sample in hands
            for _, _, g in sample
            for k, r in g.items()
            if k != "Hand"
        ]
        inp = sum(r[1] for sample in hands for _, _, g in sample for r in g.values())
        if delta:
            value = f"{min(delta):.2f} ～ {max(delta):.2f} mm　·　柄內皮膚點 {inp}"
        elif c.get("prop"):
            value = "共用道具的接觸面另計，未納入圓柄量測。"
        else:
            value = "沒有圓柄量測。"
        url = URL + release.ENTRY + "&gait=" + short
        entry = dict(
            id=key,
            name=name,
            gear=labels,
            steps=c["n"],
            time=c["ev"],
            event=ev,
            value=value,
            url=url,
            main=f"{folder.name}/sheet{i // 30}.jpg",
            cell=i % 30,
            pads=pads,
            note=focus(short, gear)
            + (
                "　方向初篩通過（"
                + "、".join(r[3] for r in checks if r[0] == key)
                + "）。"
                if any(r[0] == key for r in checks)
                else ""
            ),
        )
        assert (ROOM / entry["main"]).exists() and all(
            (ROOM / p[0]).exists() for p in pads
        )
        entries.append(entry)
        rows.append(
            [
                key,
                name,
                c["n"],
                ev,
                " + ".join(labels),
                value,
                entry["note"],
                url,
                folder.name,
                load(folder, "served")["studio.js"],
            ]
        )
    with (ROOM / "index418.csv").open("w", encoding="utf-8-sig", newline="") as f:
        csv.writer(f).writerows(
            [
                [
                    "動作",
                    "用途",
                    "步數",
                    "事件",
                    "裝備",
                    "握柄量測",
                    "檢查重點",
                    "試衣間",
                    "測試目錄",
                    "播放器 SHA-256",
                ],
                *rows,
            ]
        )
    doc = (HERE / "index418.html").read_text(encoding="utf8")
    (ROOM / "index418.html").write_text(
        doc.replace(
            "DATA418", json.dumps(entries, ensure_ascii=False).replace("</", "<\\/")
        ),
        encoding="utf8",
    )
    print(
        len(entries),
        "actions",
        sum(bool(x["gear"]) for x in entries),
        "equipped",
        sum(len(x["pads"]) for x in entries),
        "hand views",
    )


if __name__ == "__main__":
    build(ROOM / sys.argv[1], ROOM / sys.argv[2] if len(sys.argv) > 2 else None)
