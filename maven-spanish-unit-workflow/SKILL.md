---
name: maven-spanish-unit-workflow
description: "Use for Appen Maven (Poliwag) Spanish transcription and QA rework: live guidelines, local or authorized cloud evidence, blocker repair, separate playback, and verified saves."
---

# Maven Spanish Unit Workflow (master checklist)

Orchestrates two detail skills; read them when a step points to them:
- `spanish-audio-screening-transcription` (AI Studio routes 1b, verbatim rules 5, Maven UI facts 6).
- `spanish-transcription-review` (live-edit gate 5, boundary review, blocker clearing 7, reporting 6).

All AI output is `automatic_draft: true`, `human_reviewed: false`. Never Submit, Skip, Release or Report. Never touch listening counters. Screening clicks (Raise, Confirm, Overrule, Child tick and their Undo) belong to the user: press only on explicit instruction.

## 0. Follow the guidelines (every unit, before anything else)
1. The guidelines are binding, not optional. Read them fresh for each unit; never rely on memory.
   - In the Maven frame (`mv.frame("about:srcdoc")`), locate the `details` with the **Instructions** summary and read the instructions for the current mode. Read-only `textContent` also works when the panel is collapsed. Save the instructions to `<run>/instructions.txt`.
   - The panel names the full guidelines: Learning Center `appen-poliwag.workramp.io/trainings`. Point the user to it for anything the panel does not settle.
2. Rules confirmed from the panel (re-verify each unit; the panel wins over this list):
   - Distinguish a segment or speaker flag from whole-file exclusion. In the applet observed during QA, possible child speech is tagged and still transcribed, heavy bleed only excludes when it makes the file unusable, and one silent channel is a file note. Follow the current panel rather than assuming the same rules across applet versions.
   - Numbers always as words; stutters as separate words; abbreviations without dots; square-bracket tags only (`(laugh)` blocks submit); PII tagged `{name|Ada}` as the platform shows it; speaker-0 is the first voice heard; an extra speaker's brief remarks get their own turn.
   - Timing: >0.2 s silence at an edge is a warning; >2 s at an edge or inside a segment blocks; same speaker must not overlap and should be >=2 s apart (merge, or dismiss if separate turns).
   - Must hear >=90% of each channel before submit (user's job).
3. If the panel and a skill disagree, follow the panel and tell the user. If the guidelines cannot be read, say so and stop live edits.
4. Decisions the guidelines leave to a human (child identifiable, profanity severity, ambiguous names) go to the user with the evidence; never decide silently.

## 1. Identify the unit (read-only)
- Borrow the user's signed-in tab through the browser relay; do not navigate it to reconnect. Confirm `Unit <uuid>` and the current decoded recording. **The same UUID can serve replacement audio.** Bind each artifact to its lane, duration and SHA-256 of the decoded source before reuse or live edits. A changed duration or hash means a fresh private run directory and fresh evidence, not reconciliation against the prior recording.
- Snapshot rows (`.pw-seg[data-idx]`, fields via `[data-field=channel|start|end|speakerIdx|sentiment|language]`, `.pw-seg-text`, flags `li.pw-flag` with `[data-action]`), section issues (`.pw-section-issue`) and `.pw-validation-count`.
- Read whichever content-screening controls the current applet exposes, including section issues and speaker flags. Report their current state; do not assume a speaker flag is a whole-file exclusion.

## 2. Screening
1. Extract both channels (`scripts/extract_audio.js`), normalise mono 16 kHz PCM16, record SHA-256 and duration (within 0.05 s of the page).
2. Choose the authorized route. Local Whisper uses a validated cached checkpoint (pass its absolute path), can run CPU-only on Windows, and needs no key or upload. Its wording and timestamps are automatic drafts, not acoustic screening, proof of silence, speaker identification, or human listening. If the user requests a new transcript as the first step, finish the new draft before changing Maven. Use AI Studio only with explicit upload consent; its uploads land in Google Drive. Use the Gemini API only when authorized; successful authentication does not prove generation is available. A generation timeout or HTTP 503 does not justify an automatic retry or provider switch. If using the Files API, verify uploaded-file deletion separately.
3. Compare the five rules per channel with timestamps. Report findings, what the guidelines say, and a recommendation. If anything may exclude the file, STOP and ask; do not transcribe.
4. If the current guidelines call for whole-file exclusion, leave the exclusion decision and controls to the user; fill only the reason when authorized. A pre-set speaker flag is not proof of exclusion. Leave unexpected flags unchanged and report them.

## 3. Clear blockers (kept file only)
Follow `spanish-transcription-review` section 7 in order: wording, pairs, gaps, splits, warnings, metadata, persistence proof. Plan with `scripts/aistudio_review.py --snapshot --ch0 --ch1 --out`. Relocate rows by `(channel,start,end)`, never by index or text. Read back every edit; on any new blocker restore and stop that row.

### 3a. Local Whisper handoff: assistant handles supported work, user listens
Use this route when the user authorizes local Whisper and reserves playback for themselves. Complete all work supported by the available evidence without waiting for the user to listen. Leave the player and listening counters untouched; do not upload or submit.

1. Read the live instructions and snapshot the current unit. Extract the channels separately, normalize and record each source hash and duration as in sections 1–2. Reuse a draft only if it matches the current audio hashes.
2. Run Whisper on both channels with the validated local checkpoint as described in `spanish-audio-screening-transcription` §1a. Finish and validate the draft before editing. Save the outputs and the recognition ledger with `automatic_draft: true` and `human_reviewed: false`.
3. Recheck the live recording and validation, then compare every row by channel and interval. Use rough Whisper timestamps to locate discrepancies and prepare local clips of flagged gaps with context. A missing Whisper result is not silence, and its timestamps do not justify a boundary change.
4. Apply unambiguous text-only QA fixes under `spanish-transcription-review` §5 without waiting for acoustic screening: remove stray hyphens while preserving spoken fragments and repetitions; use the native PII menu for clear mentions already in the text, without changing their spelling. Keep existing sound tags, wording, and timing intact unless separately supported.
5. In the separately authorized metadata pass, reopen the live panels before entering anything; the user may already have cleared some issues. Verify or add 3–9 topics with notes grounded in the conversation. Preserve existing supported speaker fields; use Maven's `unknown` option for a required field only when the value is genuinely unknown. Transcript vocabulary or place names alone do not identify a regional accent, and two speaker labels do not prove there is no additional voice. Also review per-segment **Sentiment** (`[data-field="sentiment"]`: `positive`, `neutral`, `negative`) from the turn text instead of leaving every row at default `neutral`: keep short backchannels, standard greetings/farewells, and balanced turns `neutral`, set clearly valenced turns to `positive` or `negative` with exact readback, and flag tone-dependent labels for the user to verify while listening.
6. Verify native readback and the save after the final change (§5). Report what was completed and list any remaining blockers separately from warnings. The user handles the 90% listening requirement on each channel. If an extra-speaker answer, an omitted sound tag or turn, or a timing change still lacks acoustic evidence, report it as pending rather than claiming that listening is the only work left.

## 4. Post-listening audit (user says both channels were heard)
Clip-pack route (`spanish-audio-screening-transcription` 1b): clips = row interval +-0.5 s, <=12 per pack, 1.000 s silence joins, one send per pack, prompt `references/aistudio_clip_pack_prompt.txt`. Match clip text to rows by content (the model may merge or skip `CLIP k`). Correct only when clip text and full-channel text agree (ratio >= 0.8). Names, tags, fillers and single-source disagreements stay unresolved. Unsupported added rows stay "unconfirmed", never deleted. `Permission denied` or any failure stops remaining packs (`not_attempted`).

## 5. Persistence and report
- Verify the exact editor readback and a `POST .../save-draft` for the current assignment **after the final change**, including after Undo. Require HTTP 200 and JSON `"status":"ok"`; record `version_number` when returned. The absence of a save-error banner is not a save acknowledgement. On a real save error, use one native Retry and recheck; if still unconfirmed, stop live edits and report it.
- Final report: guidelines read (source), screening verdicts per channel, decision and who clicked what, blockers/warnings before to after, every changed row old to new, unresolved list, save acknowledgement, Drive notice, statement that evidence is automatic, not listener review.
- Standing requirement: compare drafts with the live page read-only; report per-row differences plus current blockers.

## 6. QA rework and separate playback
- **QA delivery checklist (for the user's submission):** Review every required panel even when Maven shows zero blockers. In **Speaker Metadata**, verify speaker/channel assignments, required fields and the extra-speaker answer against evidence. In **Topics**, verify each selected topic and its required note against the conversation; a populated panel is not a verified panel. Across both channels, check disfluency formatting, per-segment sentiment (`positive`/`neutral`/`negative`), missing turns, sound tags and PII annotations against the audio and current instructions. Confirm that the user has listened to at least 90% of each channel and that Maven's listening gates have cleared. Report any incomplete panel or unresolved item instead of marking it verified.
- Expand **All issues** for the detailed list. Section summaries, red row flags, delivery-wide warnings and listening gates are different. A duplicated split can inflate the characters-per-second and delivery totals; fix the text allocation, not the metric.
- A silence split can copy the entire original transcript into both children. Confirm identical text and lineage; use the exact left/right intervals and the gap/context to locate the text break. Replace both texts without losing words, stutters or tags. If the user already split the row, fixing duplicate text does not authorize moving the cut. If the gap and context disagree about a vocal tail, leave its timing unresolved.
- When QA calls out unremoved hyphens, remove stray trailing separators without deleting the spoken fragments or repeated words. Preserve legitimate internal hyphens. Verify both channels and keep unrelated wording and timing unchanged.
- A sound tag such as `[throat_clear]` needs audible evidence; preserve existing tags and never infer a missing event from Whisper or a bare QA note. For a supported personal-information omission, select the exact existing words and pick the actual type in Maven's **PII** menu. The native **Name** choice renders `{name|Ada}`. The tag records the type, not confirmation of the spelling; keep the text unchanged and report uncertain spelling separately. Apply medical tags to details about a person, not generic discussion of a disease.
- Use a native merge only for a supported continuous turn. If a separate reply intervenes and the evidence supports distinct turns, use the pair's separate-turn dismissal instead. Restore a missing short reply only when the current recording supports the wording and channel; the detector alone is not enough. Stop or undo only your last boundary change if it creates a new blocker, changes unrelated data, or fails readback.
- Two labeled speakers do not rule out a third voice. Leave the extra-speaker answer pending without evidence. `voiceprint missing — will be computed at packaging` is a nonblocking automatic-processing notice, not a field to complete.
- When the user asks to listen to channels individually, use the regular player in their existing Chrome tab. Turn **Play both channels** off, verify only the requested channel is actually playing, and wait for it to finish before starting the next. If the user pauses or changes the recording, do not resume or advance automatically. Do not simulate playback, edit counters, treat unattended playback as human review, or submit. Report the actual Maven listening blockers; their disappearance confirms the app's playback threshold was met, not that anyone reviewed the audio.

## 7. Never
Submit/Skip/Release/Report; edit counters; click screening controls unasked; invent wording; delete unconfirmed rows; retry failed provider requests without new authorization; claim human review; reuse evidence from a different recording.
