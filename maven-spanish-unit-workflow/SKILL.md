---
name: maven-spanish-unit-workflow
description: "Use for Appen Maven (Poliwag) Spanish transcription and QA rework: live guidelines, local or authorized cloud evidence, blocker repair, separate playback, and verified saves."
---

# Maven Spanish Unit Workflow (master checklist)

Orchestrates two detail skills; read them when a step points to them:
- `spanish-audio-screening-transcription` (AI Studio routes 1b, verbatim rules 5, Maven UI facts 6).
- `spanish-transcription-review` (live-edit gate 5, boundary review, blocker clearing 7, reporting 6).

All AI output is `automatic_draft: true`, `human_reviewed: false`. Never Submit, Skip, Release or Report. Never touch listening counters. Screening clicks (Raise, Confirm, Overrule, Child tick, the Exclude file card, speaker flags, File notes and their Undo/Edit) belong to the user: press only on explicit instruction.

## 0. Follow the guidelines (every unit, before anything else)
1. The guidelines are binding, not optional. Read them fresh for each unit; never rely on memory.
   - In the Maven frame (`mv.frame("about:srcdoc")`), locate the `details` with the **Instructions** summary and read the instructions for the current mode. Read-only `textContent` also works when the panel is collapsed. Save the instructions to `<run>/instructions.txt`.
   - The panel names the full guidelines: Learning Center `appen-poliwag.workramp.io/trainings`. Point the user to it for anything the panel does not settle.
2. Rules confirmed from the panel (re-verify each unit; the panel wins over this list):
   - Distinguish a segment or speaker flag from whole-file exclusion. In the applet observed during QA, possible child speech is tagged and still transcribed, heavy bleed only excludes when it makes the file unusable, and one silent channel is a file note. Follow the current panel rather than assuming the same rules across applet versions.
   - Numbers always as words; stutters as separate words; abbreviations without dots; square-bracket tags only (`(laugh)` blocks submit); PII tagged `{name|Ada}` as the platform shows it; speaker-0 is the first voice heard; an extra speaker's brief remarks get their own turn.
   - Timing: >0.2 s silence at an edge is a warning; >2 s at an edge or inside a segment blocks; same speaker must not overlap and should be >=2 s apart (merge, or dismiss if separate turns).
   - Must hear >=90% of each channel before submit (user's job).
   - Reviewer feedback: see section 6. These are mandatory checks before every submit.
   - **QA note: disfluencies, dashes, ellipses and tags (Step 1 Guidelines; unit 8d7a30d5, task b34c09f4).** Apply all four points to every row on both channels.
     1. **Stutters and false starts are separate repeated tokens.** Write each repeated sound or word as its own token, separated by spaces. Never join them with dashes: `m m m mamá` (not `m-m-m-mamá`), `yo yo yo no sé`, `ro rutina` (not `ro- rutina`).
     2. **Remove every dash and ellipsis from the original text.** This covers trailing `-` (`quería- quiero` → `quería quiero`), leading or trailing `...` and `…` (`rutina- ...porque` → `rutina porque`), and `-`, `–` or `—` used as separators. Keep the cut-off fragment as its own token; never delete it. Legitimate word-internal hyphens, such as loanwords, stay. After the pass, scanning both channels for `-`, `–`, `—`, `...` and `…` outside PII marks must return nothing.
     3. **Use tags when the audio calls for them, especially `[breath]`, but do not overuse them.** Add a tag only for a sound that is clearly audible and worth marking, at its position in the turn. Do not tag every faint inhale or fill rows with tags the audio does not need. Take each position from audio evidence, such as AI Studio lines or the listener, never from a guess. QA flagged missing `[breath]` tags, so check for them, but use the tag only where a breath is actually heard.
     4. **Transcribe the filler that was actually said.** Write `Mhm` when the speaker says *mhm* (closed-mouth backchannel). Do not substitute `Ujú` or another Spanish-looking spelling for it. Use `ajá` or `ujú` only when that is what is actually heard. Check every short backchannel row and filler against the audio instead of copying a model's normalised spelling.
   - **QA rework:** read the "QA asked you to redo this unit" note above the unit (main page, not the iframe) and save it to `<run>/qa_feedback.txt`. Check every QA point on both channels before reporting.
   - **Full Contributor Guidelines v1.7 (26 Nov 2026):** see the note in §0a and the full text in `references/poliwag-guidelines/poliwag-guidelines-v1.7.md`.
3. If the panel and a skill disagree, follow the panel and tell the user. If the guidelines cannot be read, say so and stop live edits.
4. Decisions the guidelines leave to a human (child identifiable, profanity severity, ambiguous names) go to the user with the evidence; never decide silently.

## 0a. Note: Poliwag Contributor Guidelines v1.7 (binding)
Full text: `references/poliwag-guidelines/poliwag-guidelines-v1.7.md`. The page images are in `references/poliwag-guidelines/pages/`. They were captured from the Learning Center (`appen-poliwag.workramp.io`) on 20 Dec 2026.

**Before every unit:** open that file and apply it together with the live Instructions panel. Order of authority: live panel > guidelines v1.7 > this skill. If the Learning Center shows a version newer than v1.7, tell the user and ask them to refresh the reference before starting live edits. Every rule below comes from the guidelines. Check every row on both channels against them before reporting.

**Step 1 — Transcription text**
- Write exactly what is spoken. Do not paraphrase or normalize. Keep colloquial forms (`pa' que`), contractions and grammar errors as spoken. Correct an obvious mispronunciation only when the intended word is unambiguous. When in doubt, write it as spoken.
- Write stutters and false starts as separate tokens (`m m m mamá`). Never use dashes or ellipses.
- Write numbers, times, dates, years, money, measurements and percentages in words. Never use digits or the symbols `% $ € £ ¥ # @ &`, or a colon between digits.
- Write abbreviations without periods or dashes (`USA`). Spell out phone numbers in words with no dashes.
- Use the punctuation conventions of the language: Spanish uses `¿ ¡`. A transcript with no punctuation at all fails the automatic checks.
- Use plain text only. Never use `* _ # \ + = ~ ^ |` outside a tag.
- Use only these approved tags, in English, in square brackets: `[laugh] [cry] [cough] [throat_clear] [sigh] [sneeze] [hiccup] [burp] [gasp] [breath] [gag] [melodic_vocalization] [yell] [cheer] [bool] [other_vocalization] [unintelligible] [code_switch]`.
  - Never use `[heavy_breathing]`, `[boo]`, `[laughs]`, `(laughs)` or `<foreign>`, and never leave a lone bracket. Replace a tag that is not on the list with the matching approved tag.
  - Put each tag exactly where the sound is heard, inside the segment's times. A tag can be its own segment only when that speaker makes the sound and says nothing else.
- Use `[unintelligible]` only after re-listening at 0.5× with headphones. Replace AI-hallucinated text you cannot hear with `[unintelligible]`. Replace `[unintelligible]` with the words when they are clearly audible.
- Fillers (`eh`, `mm`, `mhm`) are speech: transcribe them phonetically and never replace them with a tag.
- Do not transcribe background TV, announcements or unrelated nearby talk, and remove machine segments for them. Do transcribe anyone who interacts with a participant (a waiter, a family member who walks in).
- Do not mix writing systems inside one word, except for a loanword normally written that way.

**Step 2 — Speakers and overlap**
- Speaker numbering is zero-indexed and covers the whole recording without resetting: speaker-0 is the first voice heard. A new voice gets the next free number. Assign labels by voice, not channel; two speakers can share a channel.
- Transcribe overlapping voices as separate segments, one per speaker. Segment start times must be in strict chronological order. No speaker can overlap themselves.
- Backchannels go in their own segments. Interjections less than 2.0 s apart may share a segment; a gap of 2.0 s or more means separate segments.

**Segment timing (Maven)**
- Leave at most 0.2 s of dead air at a segment edge, and never clip speech.
- A pause of 2 s or more starts a new segment.
- Never overlap segments from the same speaker. When Maven flags same-speaker segments less than 2 s apart, Merge if it was one utterance split by mistake, or Dismiss if they are separate turns.
- Implausible-rate flags (including segments of 0.06 s or less that contain text) must be fixed when there are 2 or more of them, or when they reach 1% of the characters.
- Fix red striped marks (speech with no segment) with Extend, Add segment or Not speech.

**Step 3 — Sentiment:** judge the speaker's tone, not the topic. Use `neutral` when it is genuinely ambiguous.

**Step 4 — Code-switching**
- Select the stretch and press Code-switch, even for a single word.
- The new segment's language starts blank and its sentiment is copied from the original segment. Set both before submitting.
- Transcribe the switched words in that language's own script; never transliterate.
- Use a `[code_switch]`-only segment only when the words cannot be transcribed, and in no more than 1 of every 100 segments.
- A loanword is not a switch. If unsure, keep the segment's language and do not split.

**Step 5 — Content screening (Exclude file card)**
- Exclude a file only when the whole recording can't be used, and only after at least 90% of it has been played. The six reasons: Egregious content, Synthetic voice, Pre-recorded audio, Single speaker, Bleed too hard to work, Unintelligible.
- **The Exclude file card, its Undo/Edit, segment tags, speaker flags and File notes all belong to the user.** Recommend an action with evidence; never click them unasked.
- A problem in only part of the file is tagged (Child, Bleed, Sensitive, Background), not excluded, and transcription continues.
- A problem with one speaker gets a flag (Child, Synthetic or Pre-recorded) on that speaker's channel header.
- File notes are Channel silence (choose the channel) and Scripted audio. Scripted audio is never excluded and is always transcribed.
- A silent channel when only one channel has speech means exclude with Single speaker. When at least two other channels have speech, use File notes → Channel silence.
- An excluded file keeps its AI transcript untouched: do not edit or finish it.
- **Background tag (v1.7):** tag only distinct, clearly noticeable sounds (TV, music, sirens). Never tag white noise, hiss or steady quiet ambience. If a noise needs several listens to confirm, do not tag it. There is no minimum duration. A noise that runs through the whole file is tagged at the beginning and at the end.
- Do not mark Pre-recorded on compression or background noise alone. An unusual accent is not synthetic. Fluent spontaneous speech is not scripted.
- **CSAM:** stop all work immediately and tell the user to release the task and contact the project specialist. The 90% rule does not apply.

**Step 6 — Topics:** a file needs 3 to 9 topics. Notes are always written in **English**. Remove topics that are not discussed. Keep sub-topics. Add a topic even if it is mentioned only briefly.

**Step 7 — Speaker metadata**
- Sex (`male`, `female`, `other`, `unknown`) is required for every speaker. When the field is blank and the sex cannot be told from the audio, choose `unknown`. Never guess Sex or Accent.
- Language is a locale code.
- Accent describes how the speaker sounds, not a bare nationality (`Indian (Tamil)`, not `Indian`).
- Add missing speakers with + Add speaker or Declare missing speakers. Add an extra speaker with + new (speaker-N) and fill in all their fields.

**Step 8 — PII**
- Tag PII; never remove or alter the words. Tags render as `{type|word}`.
- Treat existing tags as machine suggestions: verify, retype or remove each one.
- Tag names, phone numbers, emails, addresses, account/ID numbers, date of birth, named organisations or places, and health, religious, political or sexual details about a person.
- Do not tag brands, famous names in general conversation, or a place that does not identify anyone.
- The picker has 53 types. Common ones: `name phone email address street zip username password url ip_address device_id account_number bank_account credit_card card_expiration cvv ssn passport driver_license health_plan_number vehicle_id date_of_birth age coordinate organization city state location_general medical_condition medication religion political_affiliation sexuality`.

**Quality, priority and escalation**
- Correct only what is wrong; keep accurate machine output.
- Review every panel: Exclude file card, Code-Switching, Topics, Speaker Metadata and PII.
- Transcription accuracy and speaker labels come before all other corrections.
- When rules seem to conflict, re-read the relevant section, then ask the user, who can contact the project specialist at poliwagproject@appen.com.
- Audio that won't play or is in the wrong language goes to the Technical Error panel, after waiting at least 1 minute. That panel is the user's action.

## 0b. QA redo units (banner "QA asked you to redo this unit")
1. Read the banner text above `Session 0` in the outer page (`mv.text()`, from "QA asked you to redo" up to "Session"). Save it as `<run>/qa_note.txt`. It is the reviewer's verdict on THIS unit and outranks generic checks.
2. Turn every line into a checklist item for section 6. Example: a note about missing vocalization tags or boundaries that cut off vocalizations means run the vocalization audit (section 6, item 3b) on both channels and fix every uncovered sound.
3. A redo unit keeps earlier work (rows, tags, topics, overruled flags). Re-check it, do not rebuild it. Report each QA line with what was changed for it.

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

### QA rework and separate playback
- **QA delivery checklist (for the user's submission):** Review every required panel even when Maven shows zero blockers. In **Speaker Metadata**, verify speaker/channel assignments, required fields and the extra-speaker answer against evidence. In **Topics**, verify each selected topic and its required note against the conversation; a populated panel is not a verified panel. Across both channels, check disfluency formatting, per-segment sentiment (`positive`/`neutral`/`negative`), missing turns, sound tags and PII annotations against the audio and current instructions. Confirm that the user has listened to at least 90% of each channel and that Maven's listening gates have cleared. Report any incomplete panel or unresolved item instead of marking it verified.
- Expand **All issues** for the detailed list. Section summaries, red row flags, delivery-wide warnings and listening gates are different. A duplicated split can inflate the characters-per-second and delivery totals; fix the text allocation, not the metric.
- A silence split can copy the entire original transcript into both children. Confirm identical text and lineage; use the exact left/right intervals and the gap/context to locate the text break. Replace both texts without losing words, stutters or tags. If the user already split the row, fixing duplicate text does not authorize moving the cut. If the gap and context disagree about a vocal tail, leave its timing unresolved.
- When QA calls out unremoved hyphens, dashes or ellipses, remove them all: trailing `-` (`quería- quiero` → `quería quiero`), stutter dashes (`m-m-m-mamá` → `m m m mamá`), and `...` or `…` anywhere (`rutina- ...porque` → `rutina porque`). Keep each spoken fragment and repetition as its own token. Preserve legitimate word-internal hyphens such as loanwords. After the pass, a scan of both channels for `-`, `–`, `—`, `...` and `…` outside PII marks must return nothing. Keep unrelated wording and timing unchanged.
- When QA says a tag such as `[breath]` is missing, get per-channel audio evidence (AI Studio with the updated prompt, or the listener). Insert the tag at the matched word position inside the owning row, and record each insertion's evidence line. Do not add a tag on Whisper evidence, and do not spread tags across rows without evidence.
- A sound tag such as `[throat_clear]` needs audible evidence; preserve existing tags and never infer a missing event from Whisper or a bare QA note. For a supported personal-information omission, select the exact existing words and pick the actual type in Maven's **PII** menu. The native **Name** choice renders `{name|Ada}`. The tag records the type, not confirmation of the spelling; keep the text unchanged and report uncertain spelling separately. Apply medical tags to details about a person, not generic discussion of a disease.
- Use a native merge only for a supported continuous turn. If a separate reply intervenes and the evidence supports distinct turns, use the pair's separate-turn dismissal instead. Restore a missing short reply only when the current recording supports the wording and channel; the detector alone is not enough. Stop or undo only your last boundary change if it creates a new blocker, changes unrelated data, or fails readback.
- Two labeled speakers do not rule out a third voice. Leave the extra-speaker answer pending without evidence. `voiceprint missing — will be computed at packaging` is a nonblocking automatic-processing notice, not a field to complete.
- When the user asks to listen to channels individually, use the regular player in their existing Chrome tab. Turn **Play both channels** off, verify only the requested channel is actually playing, and wait for it to finish before starting the next. If the user pauses or changes the recording, do not resume or advance automatically. Do not simulate playback, edit counters, treat unattended playback as human review, or submit. Report the actual Maven listening blockers; their disappearance confirms the app's playback threshold was met, not that anyone reviewed the audio.

### 6a. QA rework lessons (unit 8d7a30d5, December 2026)
Do every item below in a QA rework, even when QA names only one issue. Missing any of them sends the unit back.
1. **Dashes, ellipses and fillers:** see the QA note in §0.2. Remove every `-`, `–`, `—`, `...` and `…`, keeping fragments as separate tokens. Scan all rows on both channels afterwards; the result must be zero. Check that backchannels are spelled as heard: `Mhm`, not `Ujú`.
2. **`[breath]` tags, using one AI Studio send per channel.** The general channel prompt may return no breaths at all (ch0 returned 0). When breaths are missing, make one breath-only send per channel with `spanish-audio-screening-transcription/references/aistudio_breath_prompt.txt`. It returns `[t] words before [breath] words after` lines.
   - Insert a tag only where that context matches a single position inside one row: 3 words before plus 2 after, or 2 before plus 3 after.
   - Skip a breath that falls at a row boundary or inside a phrase (for example `a la [breath] mejor`), and list it as unresolved.
   - Never place a breath from timestamps, which can be invalid.
3. **Per-segment sentiment is mandatory.** It is not optional metadata. A unit with every row `neutral` is a QA miss.
   - Keep backchannels, greetings, farewells and balanced turns `neutral`.
   - Set clearly valenced turns to `positive` (for example "qué bueno", "me ayudó", "me dio mucho gusto") or `negative` (for example "es estresante", "no es agradable", "malas decisiones").
   - Record the reason for each change and the tone-dependent rows in `sentiment_plan.json`.
   - UI: focus the row's `[data-field="sentiment"]` select, type the first three letters (`pos`, `neu` or `neg`), press Tab, and read the value back.
4. **Accent is required for every speaker.** Speaker Metadata has an empty text input per speaker, with placeholder `e.g. "East African Swahili"`, after the language input. Fill it from the AI Studio Part B dialect answer and its cited items.
   - If the unit language is `es-MX` (header `ES-MX`), the panel wins over the "never Mexican" project rule: use `Mexican Spanish`, or a specific region only with at least 3 cited regional items.
   - On other es-419 projects, keep the non-Mexican rule.
   - Keep existing sex, language and extra-speaker values when they are supported.
5. **Topics:** verify that the existing topics and notes match the conversation; do not skip this because the panel is already filled.
6. **AI Studio UI (December 2026):**
   - The playground default can be a video model (`gemini-omni-*`), which cannot transcribe. Open `https://aistudio.google.com/u/2/prompts/new_chat?model=gemini-3.8-flash` and confirm `ms-model-selector` shows `gemini-3.8-flash`. The selector is only present after **Toggle run settings panel**.
   - Close the settings sidebar (Escape, or click `.sidebar-overlay`) before clicking **Insert images, videos, audio, or files**; otherwise the overlay intercepts the click.
   - Upload is ready when the page shows the file name plus `30,386 tokens` (for about 950 s of audio).
7. **Validate AI Studio timestamps.** One channel returned times up to 1545 s on a 949 s file. Such a run fails timing validation. Use it only for word-anchored evidence such as wording or tag positions, and report it.

## Maven UI facts (Dec 2026 panel)
- Row `[data-action]` controls: `play`, `set-start-playhead`, `set-end-playhead`, `toggle-editor-size`, `split`, `merge` (Merge ↓), `delete` (✕), `pii-menu`. Text is a `textarea.pw-seg-text`; times are `input[data-field=start|end]`.
- Text edit: focus the textarea and `select()` in `frame.evaluate`, then `page.keyboard.sendCharacter(new)` and `press('Tab')` in `tab.run`; read back the value.
- Page-level `Undo` / `Redo` buttons sit next to Split at playhead; their title names the last action ("Undo merge").
- The captured `save-draft` body can be empty. Report the 200 and say the body was not visible.
- No "Heard N%" lines in `.pw-section-issue` means both channels passed the listening requirement.
- AI Studio send key: `tab.press('Control+Enter')` works; Puppeteer `page.keyboard.press('Control+Enter')` throws "Unknown key".

## 7. Never
Submit/Skip/Release/Report; edit counters; click screening controls unasked; invent wording; delete unconfirmed rows; retry failed provider requests without new authorization; claim human review; reuse evidence from a different recording.
