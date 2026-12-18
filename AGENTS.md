# Project instructions

- Prioritize correctness, security, one authoritative source, simplicity, then maintainability. Check the worktree before editing. Preserve unrelated changes.
- For character work, start with [MEMORY.md](MEMORY.md), then the [character skill](.agents/skills/blender-anime-character/SKILL.md). Add the [motion skill](.agents/skills/blender-game-motion-extended/SKILL.md) for animation or transitions. Use [character-room-review](.agents/skills/character-room-review/SKILL.md) for integrated playback, viewer changes and regressions. Keep experiments outside adopted assets and player saves.
- Preserve natural human movement. Review slight body overlap in context and record it. Do not restrict motion to improve counts. Keep the single character viewer and its existing controls.
- Keep shared project instructions, lessons and automation in English. Keep localized product text and stable identifiers intact.
- On Windows, reconnect to the existing Chrome session or reuse one dedicated profile across retries. Stop repeated fresh-profile launches. Preserve account lockout policy.
- For work expected to exceed 15 minutes, use an independent job with a live status page or log and failure and interruption alerts. Verify worker, watchdog and actual progress. Hand off the status path, notify on failure and stop manual polling unless asked to supervise. Check live process identity before restarting. A timeout or an old log cannot establish termination.
