"""Scope the local Roen and Yeh fitting revision to noncombat, tool-free motion."""
import json

# skeleton_actions.md sections 2.1, life and social. Exclude evasions, commands,
# riding grips, held objects, outcome poses and the automatically mounted piton.
CLIPS = tuple("chr_" + name for name in """
idle idle_long walk run sneak_idle sneak_move crouch_move crouch_jump
jump jump_backward jump_forward jump_left jump_right
swim_idle swim_move dive_idle dive_move fly_idle fly_move glide
interact_pickup gather_forage talk_idle talk_gesture pet_xs pet_s pet_m pet_l pet_xl
""".split())


def replace_once(source, old, new):
    if source.count(old) != 1:
        raise ValueError(f"Expected one occurrence of {old!r}")
    return source.replace(old, new)


def with_scope(source):
    marker = "function harness36("
    if "freeMotion1229" in source:
        raise ValueError("Scope already installed")
    # The cloth pass runs before mountProp. Reject a newly selected prop even
    # before its model loads, and a previous mount until it actually detaches.
    gate = """const freeClips1229 = new Set(%s);
function freeMotion1229(view) {
 const name = view.clip?.name;
 return freeClips1229.has(name) && !view.studioProp && !view.studioPropId &&
  (prop.value === 'off' || (prop.value === 'auto' && tools.length > 0 &&
   !tools.some(item => item.mapped_clips.includes(name))));
}
""" % json.dumps(CLIPS)
    return replace_once(source, marker, gate + marker)
