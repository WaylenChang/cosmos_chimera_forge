"""Local action proposals. All cue frames are zero-based 30 Hz presentation timestamps."""

MODES = ("two_handed", "dual_wield", "one_hand_shield")
TURNS = dict(turn90_l=90, turn90_r=-90, turn180_l=180, turn180_r=-180)
ALIASES = {
    "turn_left_90": "turn90_l", "turn_right_90": "turn90_r",
    "turn_left_180": "turn180_l", "turn_right_180": "turn180_r",
}


def intents():
    rows = {}

    def put(key, purpose, direction, condition, limitations, *, category="locomotion",
            hand="none", loop=False, modes=MODES, cues=(), events=(), scene=None,
            evidence=None, gate="controls", equipment=None):
        if key in rows:
            raise ValueError(key)
        rows[key] = dict(purpose=purpose, direction=direction, condition=condition,
                         limitations=limitations, category=category, hand=hand, loop=loop,
                         modes=list(modes), cues=cues, events=events, scene=scene or {},
                         evidence=evidence or "motion438/register.csv", gate=gate,
                         equipment=equipment or "free hands, prop sockets stowed")

    put("crouch_enter", "Lower into a crouch", "down, facing unchanged",
        "Standing and grounded with crouch requested", "Blend only after confirming foot support.")
    put("crouch_idle", "Hold a crouch", "stationary, facing forward",
        "Crouched and stationary after entry", "Keep sneak locomotion separate.", loop=True)
    put("crouch_exit", "Rise from a crouch", "up, facing unchanged",
        "Crouched with standing clearance and a stand request",
        "Complete standing before item use, attack or throw.")
    put("jump_start", "Begin a segmented jump", "up along local gravity normal",
        "Grounded jump with segmented traversal enabled",
        "Use instead of a full directional jump. Takeoff signal belongs to the motor.")
    put("jump_loop", "Hold a jump in flight", "airborne, follow motor",
        "Segmented jump and airborne after takeoff",
        "Exit on ground proximity or switch to a long fall.", loop=True)
    put("jump_land", "Recover from a short landing", "down to support",
        "Segmented flight ends with light floor contact",
        "Require a stable ground normal. Exclude heavy landing.")
    put("land_heavy", "Brace on a hard landing", "down, right palm and knee, left boot",
        "Predict hard impact with enough room for the authored terminal drop",
        "Hips own the terminal drop. Coordinate capsule handoff with the motor.",
        gate="scene", evidence="motion667/chr_land_heavy.json")
    for key, heading in {**TURNS, **{a: TURNS[b] for a,b in ALIASES.items()}}.items():
        side = "left" if heading > 0 else "right"
        variant = key in ALIASES
        put(key, f"Turn {abs(heading)} degrees {side}", side,
            "Manual comparison with the paired turn only" if variant else
            f"Stationary turn request of {abs(heading)} degrees to actor {side}",
            "Distinct motion and travel. Do not substitute by name or reuse canonical timing."
            if variant else "Hip yaw is baked. Transfer facing once on exit, avoiding doubled yaw.",
            modes=() if variant else MODES, gate="variant" if variant else "controls",
            scene={"requested_yaw_degrees":heading})
    for key, side in (("strafe_left","left"),("strafe_right","right"),("walk_bwd","backward")):
        put(key, "Walk backward" if key=="walk_bwd" else f"Strafe {side}", side,
            f"Grounded with fixed facing and dominant actor-local {side} movement",
            "Match cycle speed to the motor. Footstep timings require a contact pass.", loop=True)
    for suffix, side in (("l","left"),("r","right")):
        put("hit_shoulder_"+suffix, f"React to a {side} shoulder impact", f"actor {side} shoulder",
            f"Confirmed hit on the {side} upper body without a knockdown",
            "Choose from local impact location. Recovery requires blending.", category="combat_state")
    put("hit_knockback", "Recoil from a heavy hit", "away from a frontal hit",
        "Combat resolver requests a backward knockback",
        "Large hip travel. Resolve collision and recovery ownership before combining with impulses.",
        category="combat_state",gate="scene")
    for suffix,purpose,condition in (
        ("enter","Accelerate into a sprint","Grounded run crosses sprint entry threshold"),
        ("","Sustain a sprint","Grounded forward sprint above the hold threshold"),
        ("exit","Decelerate from a sprint","Grounded sprint ends with braking room")):
        put("sprint"+("_"+suffix if suffix else ""),purpose,"forward",condition,
            "Synchronize stride with actual motor speed and review foot slip.",loop=not suffix)
    put("climb_enter","Begin climbing","toward climbable wall",
        "Wall probe accepts a reachable grip and climb state starts",
        "Hands and boots need wall registration.",gate="scene")
    put("climb_exit","Stop climbing","away from wall onto support",
        "Exit climb onto validated support without mantling",
        "Confirm surface and exit height. Ledge ascent has its own action.",gate="scene")
    put("ledge_hang","Hang from a ledge","toward ledge, hands overhead",
        "Reachable edge with both hands free and feet clear",
        "Physical hand support and entry into the ascent need verification.",loop=True,gate="scene")
    put("ledge_climb_up","Pull onto a ledge","up and forward over edge",
        "Hang secured and destination platform matches the staged shape and clearance",
        "Hips own ascent. Validate capsule relocation and foot transfer.",gate="scene",
        evidence="motion630/667/gear/game-adapter.json")
    put("vault_obstacle","Vault a narrow post","forward past right-hand support",
        "Approach the staged right-side post with matching speed and clear landing",
        "Full-width barriers require a new support test.",gate="scene",
        evidence="motion630/667/gear/game-adapter.json")
    put("fall_freefall","Sustain a long fall","down along gravity",
        "Extended airborne descent outside glide, swim and controlled jump",
        "Transition from predicted surface contact and impact speed.",loop=True)
    for key,purpose,condition in (
        ("emote_greet","Greet a partner","Greeting accepted"),
        ("emote_head_nod","Nod in response","Affirmative dialogue response"),
        ("emote_no","Decline a request","Negative dialogue response")):
        put(key,purpose,"face partner",condition+" while stationary",
            "Turn to the partner before entering the gesture.",category="social")
    for suffix, act, when in (
        ("enter","Sit down","Reserved chair aligned behind the knees"),
        ("idle","Stay seated","Chair occupied and dialogue inactive"),
        ("talk","Speak while seated","Chair occupied and a speech beat begins"),
        ("exit","Stand from a chair","Chair occupied with space ahead to rise")):
        put("sit_chair_"+suffix,act,"forward relative to seat",when,
            "Seat height and hand contacts are unverified. Reserve the chair until exit.",
            category="social",loop=suffix=="idle",gate="scene",scene={"requires":"chair_anchor"})
    for role in ("a","b"):
        giver=role=="a"
        put("coop_pass_drink_"+role,"Offer a cup" if giver else "Receive a cup",
            "right palm under base" if giver else "right hand to handle",
            "Both roles ready, facing each other with one cup and one shared clock",
            "Transfer ownership once. Resolve interrupted transfers against the current owner.",
            category="social",hand="right",gate="pair",equipment="one shared handled cup",
            scene={"pair_role":role},evidence="motion467/body/pair.json")
    for key,action,direction,condition,loop,cues in (
        ("bow_notch","Nock an arrow","right hand to string","Bow equipped and arrow available",False,[(23,"nock_seated")]),
        ("bow_2h_draw","Draw the bow","left hand forward, right hand to face","Arrow seated, hold requested",False,[(4,"draw_start")]),
        ("bow_aim_idle","Hold full draw","along arrow toward target","Full draw and valid aim held",True,[]),
        ("bow_2h_release","Release an arrow","right fingers open, projectile forward","Full draw and committed shot",False,[(6,"fingers_opening"),(8,"arrow_hidden")])):
        put(key,action,direction,condition,
            "Use one projectile authority. Arrow disappearance is a presentation cue only.",
            hand="both",category="ranged",modes=MODES[:1],loop=loop,gate="equipment",
            equipment="longbow",cues=cues,evidence="tools/acg-character/motion443_body.py#L96-L113,L451")
    put("reload_2h","Demonstrate a two-handed reload","forward, both hands on mechanism",
        "Preview only with the fitted heavy crossbow proxy",
        "No ammunition object, reload commit frame or accepted weapon type. Do not change inventory.",
        hand="both",category="ranged",modes=MODES[:1],gate="preview",equipment="heavy crossbow proxy")
    put("shield_break","Lose a broken shield","left shield drops, right hand empty",
        "One-hand shield loadout with empty right hand and a confirmed shield loss",
        "Distinct from guard break. Confirm actual breakage and equipment restoration on interruption.",
        hand="off_shield",category="guard",modes=MODES[2:],gate="equipment",equipment="shield only",
        cues=[(8,"hide_left_shield")])
    def life(key,purpose,direction,condition,limitations,equipment,*,hand="right",**kwargs):
        put(key,purpose,direction,condition,limitations,hand=hand,equipment=equipment,
            category="life_skill",gate="scene",**kwargs)
    life("fish_catch","Lift the catch","both hands pull the rod to chest",
        "Successful reel with line and fish available","Bag handoff remains unspecified.",
        "rod, line and fish", hand="both",cues=[(14,"fish_out_of_water")])
    life("pickup_table","Pick a cup up","right hand to handle on table",
        "Cup at staged table height with reachable handle","Match the cup base and table first.",
        "handled cup",evidence="motion462/body/contracts.json")
    life("putdown","Set a cup down","right hand to table",
        "Holding the matching cup above clear table space","Preserve the cup base as fingers open.",
        "handled cup",evidence="motion462/body/contracts.json")
    life("pickup_kneeling","Retrieve a low item","right hand down, right knee low",
        "Raised bridge grip near ground with kneeling clearance",
        "Knee loading and sleeve clearance require review.","low bridge-handled object",
        evidence="motion462/body/contracts.json")
    life("gather_chop","Chop standing timber","both hands toward trunk",
        "Axe gripped and trunk aligned with staged cutting edge",
        "Check trunk radius and material before allowing resource yield.","axe and timber",
        hand="both",cues=[(23,"edge_contact")],events=[(23,"ev_hit")])
    life("gather_dig","Dig with a spade","both hands, boot to blade",
        "Diggable ground ahead at the staged height",
        "Boot transfer and soil resistance need review. No confirmed yield frame.","spade",hand="both")
    life("cook_chop_prep","Slice ingredients","right hand cuts, left hand steadies",
        "Knife, separated ingredients and worktop aligned",
        "One preparation request spans five cuts. Avoid awarding five recipes.",
        "knife and ingredients",evidence="motion477/body/edge.json")
    life("craft_mix_alchemy","Stir a mixture","right hand high, left low",
        "Stirrer inside the matching cauldron with liquid present",
        "Three cycles per action. Completion belongs to the recipe.","cauldron and stirring rod",
        hand="both",evidence="motion479/validation.json")
    life("craft_water","Water a plant","right hand tips bottle toward soil",
        "Bottle and target soil aligned with the staged stream",
        "Separate water departure from soil arrival. A watering can needs a different grip.",
        "bottle and plant",evidence="motion465/validation.json")
    life("farm_plant","Plant one seed","right pinch to soil, then cover",
        "Valid soil patch with kneeling space and one seed",
        "Create the seed once. Check support and clothing during ground contact.",
        "seed and soil",cues=[(37,"seed_released"),(41,"seed_lands"),(47,"cover_start"),(53,"cover_end")],
        events=[(37,"ev_release")],evidence="motion472/README.md")
    return rows
