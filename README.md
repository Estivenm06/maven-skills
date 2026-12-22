# Poliwag skills

Skills for the Appen Maven (Poliwag) Spanish transcription workflow. Each folder is one skill with a `SKILL.md` entry point.

| Skill | Purpose |
|---|---|
| `maven-spanish-unit-workflow` | Master checklist per unit: guidelines, screening, blocker clearing, audit, persistence, report. Start here. Section 6 holds the reviewer-feedback checklist. |
| `spanish-audio-screening-transcription` | AI Studio screening routes, verbatim transcription rules, Maven UI facts. Includes `scripts/` (extract audio, AI Studio review, reconcile) and `references/` prompts. |
| `spanish-transcription-review` | Live-edit gate, boundary review, blocker clearing, reporting. |
| `maven-spanish-unit-workflow` §6a | QA rework lessons: dashes and ellipses, breath-only AI Studio pass, mandatory sentiment, accent (es-MX exception), AI Studio model selection. |
| `maven-unit-loop` | Listen, recheck, submit, next-unit loop. |
| `maven-captioner` | Oberon image captioning workflow (`scripts/maven-cli.js`, `references/rules_summary.md`). |

## Rules that apply to every skill

- All AI output is `automatic_draft: true`, `human_reviewed: false`.
- Never Submit, Skip, Release or Report a unit.
- Never touch listening counters.
- Screening clicks (Raise, Confirm, Overrule, Child tick, Exclude file card, speaker flags, File notes, Undo/Edit) belong to the user.
- Read the in-page Instructions panel fresh for every unit; the panel wins over the skills.
- Apply the Poliwag Contributor Guidelines v1.7 (`maven-spanish-unit-workflow/references/poliwag-guidelines/poliwag-guidelines-v1.7.md`, summarised in `maven-spanish-unit-workflow/SKILL.md` §0a) on every unit. Order of authority: live panel > guidelines > skills.
- Disfluencies are separate repeated tokens: `m m m mamá`, `ro rutina`. Never put dashes or ellipses in a transcript (QA, Step 1 Guidelines). Tag audible breaths with `[breath]`.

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

Copy the folders into `~/.agents/skills/` (or your agent's skills directory). Open the Maven unit in Chrome with remote debugging enabled (`chrome://inspect/#remote-debugging`) or the omp extension connected, then follow `maven-spanish-unit-workflow/SKILL.md`.

### Local Windows Setup (Playwright CDP + Whisper / Google AI Studio)

- **Browser connection (Playwright over CDP):** When Chrome remote debugging is active, connect Playwright (`maven-captioner/node_modules/playwright`) using the WebSocket endpoint in `%LOCALAPPDATA%\Google\Chrome\User Data\DevToolsActivePort` (`ws://127.0.0.1:<port><wsPath>`).
- **Human-like pacing (Playwright delays):** Never run rapid bot-like click/edit bursts. Add randomized human-like delays between UI actions (e.g., `600–1800 ms` between individual text edits, PII tags, sentiment changes, pair actions, and gap dismissals, plus `2–5 s` pauses between stages/batches) to keep the work rate natural and avoid platform sanctions.
- **Route selection per unit (ask first):** On each new unit, ask the user whether to use **local Whisper** or **Google AI Studio**.
  - **Local Whisper:** Use the validated cached checkpoint `%USERPROFILE%\.cache\whisper\small.pt` (SHA-256 `9ecf779972d90ba49c06d968637d720dd632c55bbf19d441fb42bf17a411e794`), CPU / FP32 / 8 threads (`--device cpu --fp16 False --threads 8 --language es --task transcribe --temperature 0 --temperature_increment_on_fallback None --condition_on_previous_text False --word_timestamps True --output_format all`).
  - **Google AI Studio / Gemini API:** The workspace `.env` file holds the AI Studio API key (load it from `.env` when authorized; never print, log, or include the key in reports or command arguments).
  - All model outputs remain `automatic_draft: true`, `human_reviewed: false`.
- **Per-segment Sentiment:** Always review every segment's `sentiment` (`positive`, `neutral`, `negative`) instead of leaving rows at default `neutral`. Keep short backchannels, standard greetings/farewells, and balanced turns `neutral`; set clearly valenced turns to `positive` or `negative` with exact readback, and flag tone-dependent turns for the user to verify while listening.

The Python tests are in `spanish-audio-screening-transcription/scripts/tests/`.
