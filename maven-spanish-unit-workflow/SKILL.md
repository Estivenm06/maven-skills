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
   - Reviewer feedback: see section 6. These are mandatory checks before every submit.
3. If the panel and a skill disagree, follow the panel and tell the user. If the guidelines cannot be read, say so and stop live edits.
4. Decisions the guidelines leave to a human (child identifiable, profanity severity, ambiguous names) go to the user with the evidence; never decide silently.

## 0b. QA redo units (banner "QA asked you to redo this unit")
1. Read the banner text above `Session 0` in the outer page (`mv.text()`, from "QA asked you to redo" up to "Session"). Save it as `<run>/qa_note.txt`. It is the reviewer's verdict on THIS unit and outranks generic checks.
2. Turn every line into a checklist item for section 6. Example: a note about missing vocalization tags or boundaries that cut off vocalizations means run the vocalization audit (section 6, item 3b) on both channels and fix every uncovered sound.
3. A redo unit keeps earlier work (rows, tags, topics, overruled flags). Re-check it, do not rebuild it. Report each QA line with what was changed for it.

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

## 6. Reviewer feedback checklist (mandatory before submit)
Source: reviewer notes on three prior units (Guidelines v1.6). Each item cites the guideline step the reviewer named.
1. Verbatim, never summary (Step 1). Transcribe every word exactly as spoken, including repetitions, fillers and false starts. A transcript that condenses speech fails. Compare each row's length to its audio duration.
2. Stutters and false starts (Step 1, item 6): separate repeated tokens (`yo yo yo quiero`), NO hyphens or dashes anywhere for disfluencies (`yo- yo` is wrong). Scan every row for `-`, `–`, `—` and remove them from disfluencies.
3. Speech-adjacent sounds (Step 1, item 9): listen to each channel for laughs, coughs, breaths etc. and keep/add the approved tag (`[laugh]`, `[cough]`, ...) inside the segment. Never delete these sounds; segment them, do not remove them.
3b. Vocalization audit. AI Studio full-channel runs miss most breaths and sighs (18 `[breath]` heard against 97 already in the rows), so they cannot prove a tag is missing. Do this instead:
   - `scripts/vocal_scan.py --snapshot S --ch0 ch0.wav --ch1 ch1.wav --out vocal.json` lists sounds on a channel outside all its own rows and louder than the other channel (not bleed), with the row before and after.
   - Type each event with an exact-clip pack (event +-0.5 s, <=12 clips per pack, one send per pack, `references/aistudio_clip_pack_prompt.txt` plus "tag every breath, sigh, laugh, cough and throat clear").
   - Fix: event within ~0.5 s of a same-channel row edge: move that edge to cover it and add the clip's tag at that end of the text. Event far from rows: add a segment with the tag only. Clip says `[silence]` or only speech from the other side: leave it and record it.
   - After each edit check blocking did not rise (an extended edge can create ">0.2 s silence" warnings or ">2 s" blockers); on a new blocker undo and record it.
4. Segment arrangement: no segment shorter than 2 s. Merge same-speaker segments under 2 s with their neighbour (`merge-gap`). Fix this even when the validator only warns. Re-read the merged text so no words are lost.
   - Row button `Merge ↓` ("Merge with next segment") joins the NEXT ROW IN THE LIST, which mixes both channels by time. Use it only when the next list row is the same channel; verify by `(channel,start)` before clicking.
   - The platform measures silence inside the merged segment from the audio, not from the row gap: a 1.88 s row gap became "2.1 s of silence … split here" (blocker). After every merge re-read the count; if blocking rose click the `Undo` button (title "Undo merge") and keep the pair. Pairs under ~1.5 s apart usually merge cleanly.
   - Lone backchannels ("Sí.", "Okay.") 3 s or more from the next same-speaker turn cannot be merged without a >2 s blocker; leave them and list them in the report.
5. Topics (Step 6, item 3): for every topic write in its note box what was said about it, in English, whatever language is spoken. Fill the metadata topic field in English.
6. PII (Step 8): check PII tags are present for real personal data. Do NOT tag publicly available information that does not identify the speaker or anyone personally: brand names, famous people or singers named in general conversation. Remove any such tag.
6a. PII conflict, decided by the user: the panel says tag every named place, the reviewer says do not tag public information that identifies nobody. Place names in general talk (Mesopotamia, Grecia, África, Hawái) stay untagged. Places tied to a person (where someone lives, works, was born) are tagged.
6b. Consistency (reviewer): one participant = one PII tag spelling across the whole file (`{name|Elian}` and `{name|Eliana}` together fails). Proper nouns such as city names (`Arequipa`) spelled the same as earlier mentions. Pick the spelling the audio supports and apply it to every occurrence. Interjection spelling is consistency too: user choice "Okay" (not "Okey") everywhere; one spelling for repeated slang ("Sipi").
6c. Topic notes: English sentences that state only what was said, no dashes, no claims the speakers did not make.
7. Run `spanish-audio-screening-transcription/scripts/scan_unit.py --snapshot <snapshot.json> --out scan.json` (read-only; lists dashes, segments under 2 s with a merge candidate, and PII/proper-noun spelling variants). Fix every finding, rescan until clean.
8. Record in `report.md` the result for each of items 1-6 and the final scan (rows touched, rows checked).

## Maven UI facts (Dec 2026 panel)
- Row `[data-action]` controls: `play`, `set-start-playhead`, `set-end-playhead`, `toggle-editor-size`, `split`, `merge` (Merge ↓), `delete` (✕), `pii-menu`. Text is a `textarea.pw-seg-text`; times are `input[data-field=start|end]`.
- Text edit: focus the textarea and `select()` in `frame.evaluate`, then `page.keyboard.sendCharacter(new)` and `press('Tab')` in `tab.run`; read back the value.
- Page-level `Undo` / `Redo` buttons sit next to Split at playhead; their title names the last action ("Undo merge").
- Save proof: newest `save-draft` from `mv.requests()` is 200 and the page lacks "Your work is not being saved". The captured body can be empty; report 200 plus no warning, and say the body was not visible.
- No "Heard N%" lines in `.pw-section-issue` means both channels passed the listening requirement.
- AI Studio send key: `tab.press('Control+Enter')` works; Puppeteer `page.keyboard.press('Control+Enter')` throws "Unknown key".

## 7. Never
Submit/Skip/Release/Report; edit counters; click screening controls unasked; invent wording; delete unconfirmed rows; retry failed provider requests; claim human review; reuse another unit's findings.
