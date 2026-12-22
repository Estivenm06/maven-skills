# Poliwag skills

Skills for the Appen Maven (Poliwag) Spanish transcription workflow. Each folder is one skill with a `SKILL.md` entry point.

| Skill | Purpose |
|---|---|
| `maven-spanish-unit-workflow` | Master checklist per unit: guidelines, screening, blocker clearing, audit, persistence, report. Start here. Section 6 holds the reviewer-feedback checklist. |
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

## Scripts (`spanish-audio-screening-transcription/scripts/`)

| Script | Use |
|---|---|
| `scan_unit.py` | Pre-submit scan of a snapshot: dashes, segments under 2 s, PII and proper-noun spelling variants. |
| `vocal_scan.py` | Audio scan for sounds outside any own-channel row (missed vocalizations, short boundaries). |
| `aistudio_review.py` | Plans blocker-clearing actions from AI Studio channel transcripts. |
| `extract_audio.js` | Dumps the decoded channel WAVs from the open Maven tab. |

## Editing the skills

`~/.agents/skills/` is what the agent loads. This folder is the export. Edit one, then copy to the other and rebuild `skills.zip`, so the two never drift.

## Usage

Copy the folders into `~/.agents/skills/` (or your agent's skills directory). Open the Maven unit in a browser with the omp extension connected, then follow `maven-spanish-unit-workflow/SKILL.md`.

The Python tests are in `spanish-audio-screening-transcription/scripts/tests/`.
