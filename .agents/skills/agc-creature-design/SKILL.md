---
name: agc-creature-design
description: Design original AGC creature families and evolution stages, route morphology tags and prepare production briefs.
---

# Creature design

Before a new concept or line, check Drive `creatures/_designed_prompts/_creature_feature_lookup_table.json` or its Markdown equivalent. Require a unique primary archetype and silhouette. Keep the overlap coefficient for secondary archetypes and visual keywords at or below 60%. If the roster is unavailable, mark uniqueness unverified.

## 1. Base Entity Axis & Anatomy Mapping

Every creature concept begins with one **Base Entity** and one authoritative **Anatomy/Rig Profile** (`anatomy-profiles.js` contract):

| Base Entity | Concept Scope | Default Anatomy Candidates | Rig Strategy |
|---|---|---|---|
| `natural-bio` | Stylized fauna, beast, avian, reptile, aquatic, arthropod | `quadruped`, `avian`, `winged_quadruped`, `aquatic`, `serpentine`, `hexapod`, `octopod`, `tentacled` | Skeletal skinning aligned to biological locomotion |
| `humanoid-bio` | Upright bipedal, demi-human, martial/masked performer | `biped`, `winged_biped` | Biped skinning + secondary chains (hair/cloth/cape) |
| `supernatural-bio` | Mythic beasts, spirits, astral/void lifeforms, chimeras | `winged_quadruped`, `winged_biped`, `serpentine`, `amorphous`, `hybrid` | Multi-chain / shape-key / custom landmark rig |
| `non-bio` | Living artifacts, automata, mineral/clockwork constructs | `object`, `mechanism`, `humanoid_mecha`, `quadruped_mecha`, `multi_leg_mecha` | Rigid parts with explicit pivots or constrained joints |

> If cross-taxa limbs or mechanical + organic parts coexist, declare explicit `anatomy` (or `hybrid` with manual landmark verification) rather than forcing a standard biped rig.

---

## 2. Morphology Routing Table (8 Sub-Skills)

Route to the relevant sub-skill(s) below. Load **only** the selected sub-skill `SKILL.md` files needed for the active creature brief.

| Tag ID | Sub-Skill | Core Morphology Role | High-Synergy Pairings |
|---|---|---|---|
| `bio-element` | [agc-morph-bio-element](../agc-morph-bio-element/SKILL.md) | Elemental organs, aura vents, phase-state limbs | `bio-artifact`, `bio-nature`, `amorphous-astral` |
| `bio-nature` | [agc-morph-bio-nature](../agc-morph-bio-nature/SKILL.md) | Flora symbiosis, crystal/rock shells, ecological camo | `bio-element`, `bio-artifact`, `pure-stylized-bio` |
| `bio-artifact` | [agc-morph-bio-artifact](../agc-morph-bio-artifact/SKILL.md) | Costumes, armor plating, held props, tactical gear | `bio-element`, `bio-nature`, `bio-totem` |
| `bio-totem` | [agc-morph-bio-totem](../agc-morph-bio-totem/SKILL.md) | Abstracted cultural emblems, ritual masks, glyph rings | `bio-element`, `bio-artifact`, `amorphous-astral` |
| `multi-bio` | [agc-morph-multi-bio](../agc-morph-multi-bio/SKILL.md) | Cross-taxa chimeras (2–3 biological clades merged) | `bio-element`, `bio-nature`, `bio-totem` |
| `inanimate-biomimic` | [agc-morph-inanimate-biomimic](../agc-morph-inanimate-biomimic/SKILL.md) | Living tools, vessels, dolls, clockwork/mineral mimics | `bio-element`, `bio-nature`, `amorphous-astral` |
| `amorphous-astral` | [agc-morph-amorphous-astral](../agc-morph-amorphous-astral/SKILL.md) | Slime, vapor, wisp, astral/cosmic/void silhouettes | `bio-element`, `bio-totem`, `inanimate-biomimic` |
| `pure-stylized-bio` | [agc-morph-pure-stylized-bio](../agc-morph-pure-stylized-bio/SKILL.md) | Pure-silhouette exaggeration without external fusion | Solo anchor (or light `bio-nature` ecological cue) |

---

## 3. Multi-Tag Hybrid Mixing Protocol

Choose one primary tag for anatomy, silhouette and locomotion. Add up to two secondary tags with clear attachment sites. Preserve joint clearance, a single palette and at most four body material groups excluding facial flipbooks. Use at most two major silhouette accents.

Treat morphology examples, corpus medians and suggested visual ratios as starting points. Give priority to the brief, roster constraints, rig compatibility and actual readability at game scale.

## 4. Production checks

1. **3-Second Silhouette Rule**: At 100% black fill (`alpha > 0`), the creature must remain identifiable within 3 seconds via macro torso/head proportion plus 1–2 distinct directional protrusions. Keep 2D silhouette fill ratio roughly `0.45–0.65` (avoid solid featureless blobs or fragmented noise).
2. **60-30-10 Color Budget**:
   - `60%` Dominant base tone (low/medium saturation fur, hide, hull, or garment base).
   - `30%` Secondary theme tone (elemental organ, floral mantle, armor trim, or pattern mask).
   - `10%` High-contrast focal accent (eyes/iris, emissive core, crest jewel, weapon edge).
3. **4-Stage Progression Scaling** (`juvenile` → `adolescent` → `adult` → `overload`, matching `Data/schemas/creature.schema.json`):
   - `juvenile` (XS/S): Rounded head-heavy ratio (`1:2`–`1:2.5`), simplified secondary tag hint (bud/spark/collar).
   - `adolescent` (S/M): Lengthened limbs, secondary tag becomes functional organ/gear.
   - `adult` (M/L): Full silhouette span, mature seam transitions, crisp 60-30-10 hierarchy.
   - `overload` (L/XL, `overload_of` adult): Dramatic silhouette expansion (floating rings, unleashed element, unfolded wings/armor) + emissive overdrive without breaking base rig.
4. **2D-to-3D Production Gates**:
   - **2D Concept**: Supply neutral-lit front/3/4 orthographic clarity (`#6B7280`/`#9CA3AF` neutral backdrop) and unoccluded dorsal/joint views (lift capes, wings, or foliage collars in turnaround).
   - **3D Budget**: Target `4k–12k` tris for compact/stylized creatures (`pure-stylized-bio`, `inanimate-biomimic`) and up to `12k–25k` tris for multi-chain `bio-artifact` / `bio-totem` / `multi-bio` rigs; keep rig nodes clean and reserve `alphaMode` (`BLEND`/`MASK`) strictly for hair/feathers/flames/veils.
5. **Originality & Compliance Redlines**:
   - Never copy iconic silhouettes, color-blocked spherical capture-device motifs, or named assets from any existing commercial IP.
   - Sacred, ceremonial, or culturally specific motifs (`bio-totem`) must abstract geometry and set `concept.sensitivity: "review"` for human sign-off.

---

## 5. Actionable Design Brief Output Contract

Use this brief for concept handoff before prompts or JSON. During review report deviations against the same fields.

```yaml
creature_brief:
  base_entity: natural-bio | humanoid-bio | supernatural-bio | non-bio
  primary_tag: <agc-morph-*>
  secondary_tags: [<agc-morph-*>] # 0 to 2 items
  anatomy: <anatomy-profiles.js key>
  stage: juvenile | adolescent | adult | overload
  size_class: XS | S | M | L | XL
  silhouette_hook: "<macro shape + 1-2 directional protrusions>"
  palette_60_30_10:
    dominant_60: "<color + material>"
    secondary_30: "<color + material>"
    accent_10: "<color + emissive/eye focal>"
  fusion_seams: "<how primary & secondary materials/organs meet without clipping joints>"
  shader_rig_flags:
    emissive: true | false
    alpha_cards: true | false
    metallic: true | false
    extra_bone_chains: ["<e.g. cape, tail, flame_crest>"]
  stage_delta: "<concrete visual change vs previous stage>"
  sensitivity: null | review
```
