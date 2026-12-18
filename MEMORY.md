# Character handoff

1. Follow the [character skill](.agents/skills/blender-anime-character/SKILL.md) and [Drive lookup](docs/pipeline/characters/motion-lessons.md#restore-the-right-inputs). Confirm the current adoption pointers, scripts, models, dependencies and reviews. Verify backup volumes during restoration.
2. [Motion 36](docs/pipeline/characters/motion36-release.md) is the last confirmed viewer Release in this handoff. Editable BLEND adoption is separate. [Motion 40](docs/pipeline/characters/motion40.md) is the latest local body trial. Keep [Motion 39](docs/pipeline/characters/motion39.md) as its control. Neither status establishes Unity acceptance. Do not publish, replace saves or promote experimental gear during preview work.
3. Follow the [integrated review skill](.agents/skills/character-room-review/SKILL.md). The ignored Art directory may be missing from a new checkout. Run this read-only check from the repository root before resuming.

```powershell
python -B tools/acg-character/inspect_character_room.py
```

Review the first unresolved cases in the [handoff](docs/pipeline/characters/motion39.md#next-replays). The user allows slight body overlap from round 38 onward. Preserve natural movement and report new and persistent crossings. Compare all characters without clothing before attributing quality to a rig. Technical transfer requires evidence on the receiving character. A role can contribute no shared technique.
