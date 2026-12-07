# Poliwag skills

Skills for the Appen Maven (Poliwag) Spanish transcription workflow. Each folder is one skill with a `SKILL.md` entry point.

| Skill | Purpose |
|---|---|
| `maven-spanish-unit-workflow` | Master checklist per unit: guidelines, screening, blocker clearing, audit, persistence, report. Start here. |
| `spanish-audio-screening-transcription` | AI Studio screening routes, verbatim transcription rules, Maven UI facts. Includes `scripts/` (extract audio, AI Studio review, reconcile) and `references/` prompts. |
| `spanish-transcription-review` | Live-edit gate, boundary review, blocker clearing, reporting. |
| `maven-unit-loop` | Listen, recheck, submit, next-unit loop. |
| `maven-captioner` | Oberon image captioning workflow (`scripts/maven-cli.js`, `references/rules_summary.md`). |

## Rules that apply to every skill

- All AI output is `automatic_draft: true`, `human_reviewed: false`.
- Never Submit, Skip, Release or Report a unit.
- Never touch listening counters.
- Screening clicks (Raise, Confirm, Overrule, Child tick, Undo) belong to the user.
- Read the in-page Instructions panel fresh for every unit; the panel wins over the skills.

## Usage

Copy the folders into `~/.agents/skills/` (or your agent's skills directory). Open the Maven unit in a browser with the omp extension connected, then follow `maven-spanish-unit-workflow/SKILL.md`.

The Python tests are in `spanish-audio-screening-transcription/scripts/tests/`.
