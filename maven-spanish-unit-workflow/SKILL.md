---
name: maven-spanish-unit-workflow
description: "Use for any Appen Maven (Poliwag) Spanish transcription unit: end-to-end per-task workflow from guidelines and screening through AI Studio evidence, blocker clearing, audit and report; skip if no Maven unit is open."
---

# Maven Spanish Unit Workflow (master checklist)

Orchestrates two detail skills; read them when a step points to them:
- `spanish-audio-screening-transcription` (AI Studio routes 1b, verbatim rules 5, Maven UI facts 6).
- `spanish-transcription-review` (live-edit gate 5, boundary review, blocker clearing 7, reporting 6).

All AI output is `automatic_draft: true`, `human_reviewed: false`. Never Submit, Skip, Release or Report. Never touch listening counters. Screening clicks (Raise, Confirm, Overrule, Child tick and their Undo) belong to the user: press only on explicit instruction.

## 0. Follow the guidelines (every unit, before anything else)
1. The guidelines are binding, not optional. Read them fresh for each unit; never rely on memory.
   - In the Maven frame (`mv.frame("about:srcdoc")`) read the "Instructions" panel text (`summary`/`details` containing "Instructions"; read-only `innerText`). Save it to `<run>/instructions.txt`.
   - The panel names the full guidelines: Learning Center `appen-poliwag.workramp.io/trainings`. Point the user to it for anything the panel does not settle.
2. Rules confirmed from the panel (re-verify each unit; the panel wins over this list):
   - Child's voice is excluded only when identifiable as a speaker; faint background alone is not enough.
   - Once any screening rule is confirmed the file is excluded, not transcribed; only the exclusion reason is required.
   - Numbers always as words; stutters as separate words; abbreviations without dots; square-bracket tags only (`(laugh)` blocks submit); PII tagged `{name|Ada}` as the platform shows it; speaker-0 is the first voice heard; an extra speaker's brief remarks get their own turn.
   - Timing: >0.2 s silence at an edge is a warning; >2 s at an edge or inside a segment blocks; same speaker must not overlap and should be >=2 s apart (merge, or dismiss if separate turns).
   - Must hear >=90% of each channel before submit (user's job).
3. If the panel and a skill disagree, follow the panel and tell the user. If the guidelines cannot be read, say so and stop live edits.
4. Decisions the guidelines leave to a human (child identifiable, profanity severity, ambiguous names) go to the user with the evidence; never decide silently.

## 1. Identify the unit (read-only)
- Find the tab: `browser.tab("maven_nb")` or `browser.open({name,app:"relay",target:"<id>"})`. Confirm outer text `Unit <uuid>`; the unit changes between tasks, never reuse old run data. Run dir `/tmp/poliwag-unit-<first8>/runN` (umask 077, must not exist).
- Snapshot rows (`.pw-seg[data-idx]`, fields via `[data-field=channel|start|end|speakerIdx|sentiment|language]`, `.pw-seg-text`, flags `li.pw-flag` with `[data-action]`), section issues (`.pw-section-issue`) and `.pw-validation-count`.
- Read the Content screening panel: five rules, machine verdicts, open flags, any "Raised by speaker tick" (exclude mode), speaker metadata Child/Synthetic/Pre-recorded ticks. Report what is set; do not change it.

## 2. Screening
1. Extract both channels (`scripts/extract_audio.js`), normalise mono 16 kHz PCM16, record SHA-256 and duration (within 0.05 s of the page).
2. AI Studio full-channel run, one send per channel (`spanish-audio-screening-transcription` 1b). Tell the user uploads land in their Google Drive. Close the tab after.
3. Compare the five rules per channel with timestamps. Report findings, what the guidelines say, and a recommendation. If anything may exclude the file, STOP and ask; do not transcribe.
4. Exclude: the user clicks Raise/Confirm (or instructs you to); you fill only the reason textarea (`textarea.pw-screen-reason-text`: focus+select, `sendCharacter`, Tab), prove the save, finish. Keep: Overrule open flags only when told, with a short reason.
5. An unexpected pre-set tick (e.g. Child) means exclude mode: ask before undoing it.

## 3. Clear blockers (kept file only)
Follow `spanish-transcription-review` section 7 in order: wording, pairs, gaps, splits, warnings, metadata, persistence proof. Plan with `scripts/aistudio_review.py --snapshot --ch0 --ch1 --out`. Relocate rows by `(channel,start,end)`, never by index or text. Read back every edit; on any new blocker restore and stop that row.

## 4. Post-listening audit (user says both channels were heard)
Clip-pack route (`spanish-audio-screening-transcription` 1b): clips = row interval +-0.5 s, <=12 per pack, 1.000 s silence joins, one send per pack, prompt `references/aistudio_clip_pack_prompt.txt`. Match clip text to rows by content (the model may merge or skip `CLIP k`). Correct only when clip text and full-channel text agree (ratio >= 0.8). Names, tags, fillers and single-source disagreements stay unresolved. Unsupported added rows stay "unconfirmed", never deleted. `Permission denied` or any failure stops remaining packs (`not_attempted`).

## 5. Persistence and report
- Wait 12 s; newest `save-draft` must be 200 with `"status":"ok"`; page must not say "Your work is not being saved". Otherwise one real Retry, recheck; else report unconfirmed and stop edits.
- Final report: guidelines read (source), screening verdicts per channel, decision and who clicked what, blockers/warnings before to after, every changed row old to new, unresolved list, save acknowledgement, Drive notice, statement that evidence is automatic, not listener review.
- Standing requirement: compare drafts with the live page read-only; report per-row differences plus current blockers.

## 6. Never
Submit/Skip/Release/Report; edit counters; click screening controls unasked; invent wording; delete unconfirmed rows; retry failed provider requests; claim human review; reuse another unit's findings.
