"""Heavy handling for Amemori 824, keyed by the mounted loadout.

The common solver owns the two wrists, carrier, branch boundaries and event
clock. See Art/_incoming/motion824/heavy for working-point traces and sources.
"""

# Lateral cuts have the weakest change of speed at contact in 823F. The
# starting values describe that case. Keep one elbow bias per loadout so
# shared attack entries and segmented spins use the same pole preference.
#                              drive  brake  downward bias
_LOAD = {
    "sword_2h": (0.26, 0.23, 0.48),
    "axe_hammer_2h": (0.36, 0.36, 0.88),
    "axe_2h": (0.33, 0.31, 0.84),
    "spear_2h": (0.24, 0.21, 0.72),
    "scythe": (0.28, 0.18, 0.58),
    "staff_2h": (0.25, 0.22, 0.61),
    "banner_2h": (0.22, 0.16, 0.60),
}
_NO_EVENT = {
    "chr_atk_spear_2h_front",
    "chr_atk_spear_2h_ranged",
    "chr_atk_banner_2h_front",
    "chr_atk_banner_2h_ranged",
    "chr_atk_scythe_reap",
    "chr_atk_staff_2h_arc",
    "chr_atk_staff_2h_cone",
    "chr_atk_staff_2h_line",
}


def profile(k, menu):
    """Return the adjustment for one menu row, or None for another family."""
    if menu.get("family") != "heavy":
        return None
    stem = menu["stem"]
    drive, brake, bias = _LOAD[stem]
    if not k.startswith("chr_atk_") or k in _NO_EVENT or "_whirlwind" in k:
        # Keep repeated thrust and spin phases identical across clip seams.
        drive = brake = 0.0
    elif k == "chr_atk_spear_2h_dash":
        # The lance already comes almost to rest at full extension.
        drive, brake = 0.12, 0.03
    elif k.endswith(("_rise", "_backward")):
        # Keep the working end rising past the target.
        drive *= 0.61
        brake *= 0.52
    elif k.endswith(("_front", "_jump", "_roll")) or k == "chr_atk_melee_burst":
        # Vertical strokes already lose most head speed before ground contact.
        drive *= 0.32
        brake *= 0.16
    elif k.endswith(("_sweep", "_dash")):
        # Broad moving sweeps already have a drive and a second exit lobe.
        drive *= 0.46
        brake *= 0.37
    return dict(drive=drive, brake=brake, bias=bias)
