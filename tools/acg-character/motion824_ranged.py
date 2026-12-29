"""824 ranged profiles. Preserve release beats and the original hand assignments."""

# Extra drive and braking for close contact, then downward elbow preference.
# Keep recoil, launches and tether travel on the existing clock. The rise and
# sweep attacks use a carried implement even for the projectile loadouts.
_CARRY = {
    "bow_line": (0.13, 0.08, 0.32),
    "bow_cone": (0.13, 0.08, 0.32),
    "bow_arc": (0.13, 0.08, 0.32),
    "boomerang_throw": (0.20, 0.12, 0.47),
    "dagger_wand_1h_ranged": (0.22, 0.15, 0.40),
    "revolver_1h_line": (0.19, 0.17, 0.41),
    "cannon_2h_line": (0.14, 0.19, 0.54),
    "cannon_2h_cone": (0.14, 0.19, 0.54),
    "cannon_2h_arc": (0.14, 0.19, 0.54),
    "smg_2h_line": (0.17, 0.16, 0.46),
    "sniper_2h_line": (0.13, 0.17, 0.52),
    "marksman_2h_line": (0.15, 0.16, 0.48),
    "rocket_launcher_2h_line": (0.12, 0.17, 0.58),
    "ranged_line": (0.16, 0.15, 0.46),
    "ranged_cone": (0.15, 0.16, 0.48),
    "ranged_arc": (0.14, 0.16, 0.47),
    "burst_target": (0.14, 0.17, 0.51),
    "sickle_chain_throw": (0.12, 0.08, 0.50),
    "blowgun_shot": (0.19, 0.10, 0.38),
    "sling_whirl": (0.09, 0.06, 0.60),
    "harpoon_reel": (0.12, 0.10, 0.48),
    **{
        f"ranged_{kind}_{hand}": (0.18, 0.14, 0.46)
        for kind in ("line", "cone", "arc")
        for hand in ("l", "r")
    },
}


def profile(k, menu):
    """Return tuning for one 823F menu row, including the separate catch."""
    if k == "chr_atk_boomerang_catch":
        return dict(drive=0.0, brake=0.0, bias=_CARRY["boomerang_throw"][2])
    if not menu or menu.get("family") != "mobile":
        return None
    drive, brake, bias = _CARRY[menu["stem"]]
    mode = menu["mode"]
    if not k.startswith("chr_atk_"):
        gain = 0.0
    elif mode in ("rise", "sweep_l", "sweep_r"):
        gain = 1.0
    elif mode in ("jump", "roll") and menu.get("direction") in (
        "backward",
        "left",
        "right",
    ):
        # Rotation and landing already carry momentum through contact.
        gain = 0.65 if mode == "jump" else 0.5
    else:
        gain = 0.0
    return dict(drive=drive * gain, brake=brake * gain, bias=bias)
