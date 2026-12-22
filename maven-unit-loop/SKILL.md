---
name: maven-unit-loop
description: "Use for the Maven Spanish loop: listen to both channels, re-check, submit, next unit; skip if no Maven (Poliwag) unit is open or the user has not asked for the loop."
---

# Maven unit loop (listen, re-check, submit, next)

After a Submit, start the next unit in the same turn: no summary, no "say continue". Pause only on a stop condition (below). Keep going unit after unit; give the short per-unit summary only at a stop or when the user asks.
Runs on top of `skill://maven-spanish-unit-workflow` (read it first; it owns per-unit steps: bind unit, instructions, audio extraction after WaveSurfer decode, AI Studio once per channel, screening, blocker clearing order, metadata, topics, PII, report). This skill adds the last stage and the repeat. The user authorised, for this loop only: real playback in the page, and Submit after a clean re-check. Everything else in the master skill holds.

## Loop, per unit
1. Run `maven-spanish-unit-workflow` per-unit steps through save proof.
2. STOP and ask the user when any screening finding may exclude the file or any Maven flag is open. Raise/Confirm/Overrule/Child tick only on explicit instruction.
   - Standing user instruction (units 98f77179, e10bb499, 799ba9cf): when a Maven flag is open (e.g. Sensitive topic / profanity) and the AI Studio evidence plus the signal checks show no real exclusion, KEEP: press Overrule (keep) with a short factual reason, then transcribe and continue without asking. If the evidence is a genuine exclusion (identifiable child speaker, bleed, real sensitive content, synthetic, pre-recorded) or contradictory, STOP and ask. Signal checks: cross-channel correlation, level of the other channel while this one speaks, F0 in the flagged window.
3. Ready-to-listen test: the ONLY blocking items left are the two `Heard N% of channel-X's speech` lines (voiceprint notices are warnings). Anything else blocking: fix first.
4. Listen once (never loop audio):
   - Click `[data-action="play-both"]` until `aria-pressed="true"`. Leave it on.
   - Playback must start from 0:00 on every unit. Before pressing lane play, make sure the playhead is at `0:00.00` (never leave it where navigation, gap-next or segment plays parked it; those leave it mid-file and the early part stays unheard). If it is not at zero, `▶ Play unheard` seeks to the earliest unheard speech; press lane play from there and keep going to the file end, then repeat `▶ Play unheard` for any channel still under 90%.
   - Start real playback with lane play `aria-label="Play channel 0"`.
   - Poll every 30-60 s: playhead `M:SS.ss / M:SS.ss`, both `Heard N%` lines (`.pw-section-issue`), `aria-pressed`.
   - Playhead stops and a channel is under 90%: click `▶ Play unheard` (`data-action="play-unheard"`) for that channel, then lane play again. Repeat until both Heard lines are gone.
   - If the tab lost focus and playback paused, re-click lane play with play-both still pressed.
5. Re-check before submit (read-only; fix only clear defects):
   - Fresh snapshot saved as `snapshot_pre_submit.json`; blocking must be 0; tally warnings by kind.
   - Read EVERY transcript row (all rows, both channels) and EVERY warning (not only blockers): list each warning kind with its row, decide fix / keep / report, and record the decision in `report.md`. Look for wording that is obviously wrong (English fragments in Spanish audio, truncated added rows, duplicated text across rows, numerals, odd capitalisation, text that does not fit the row duration).
   - Warnings are not ignored: clipped-start/end and edge-silence warnings get the native `extend-clip`/`trim-dead-air` once per edge only when blocking does not rise and row count and text stay unchanged; otherwise list them as unresolved.
   - Reviewer-feedback scan (`skill://maven-spanish-unit-workflow` section 6; run `spanish-audio-screening-transcription/scripts/scan_unit.py --snapshot snapshot_pre_submit.json` and clear every DASH/SHORT/PII/NOUN line): no hyphens/dashes in any row; every stutter/false start written as separate repeated tokens; laughs/coughs/breaths tagged, not removed; no same-speaker segment under 2 s (merge); topic notes in English; no PII tag on brands or famous people; text is verbatim, not a summary.
   - QA redo unit: every line of `qa_note.txt` has a recorded fix (workflow section 0b). Vocalization notes need `vocal_scan.py` run to zero unexplained events (workflow section 6, item 3b).
   - Scan rows for `[OTHER VOICE]`, `(`...`)` tags, stray `{`/`}`, digits/symbols, empty text, tags outside the allowed list, duplicated rows across channels, same-speaker pairs under 2 s, rows with >2 s silence.
   - Save proof: wait 12-14 s; newest current-assignment `save-draft` is 200 (body `"status":"ok"` when visible; the captured body can be empty, then report 200 plus no warning); page lacks `Your work is not being saved`.
   - Submit button (`button`, text `Submit`) enabled.
6. Submit only when step 5 is clean and nothing is on hold: `setDialogs("accept")`, click Submit once, wait 5 s, `setDialogs(null)`. Confirm the page returned to the project list and a new `Unit <uuid>` appears.
7. Write `report.md` in the run dir (counts, changes, warnings, unresolved, AI Studio/Drive notice, `automatic_draft: true`, `human_reviewed: false`); give a short summary.
8. Next unit: bind the new `Unit <uuid>`, wait for audio decode (retry every 15 s up to 5 min), create `/tmp/poliwag-unit-<first8>/run1`, rebuild helpers if the kernel was lost, repeat from step 1.

## Rebuild helpers
After a kernel loss rebind: `mv=await browser.tab('maven_nb')`, `F=mv.frame('about:srcdoc')`, `fs=require('fs')`, `sleep`. Redefine only what a step needs:
- `snapshot`: read `.pw-seg` rows with `[data-field=channel|start|end|speakerIdx|sentiment|language]`, `.pw-seg-text`, and `li.pw-flag` (blocking/warnings).
- `markX(js)`: evaluate `js` returning an element, set `data-pwx="1"` on it, `F.click('[data-pwx="1"]')`, remove the attribute.
- `findRow(idx|text)`: locate a `.pw-seg` by index or text.
- `rep(row, old, new)`: replace text in a row's `.pw-seg-text` via real edit.
- `clickAction(row, action)`: click `[data-action=...]` inside a row via `markX`.
- `fillNew`: fill the new-row form (channel, start, end, text).
- `dismissZeroPairs`: dismiss zero-gap pair warnings through their dismiss action.
- `gapRow`, `gapRowD`: locate a gap/silence flag row (and its dismiss control).
- `secCur`, `secClick`: read and click the current section/issue in `.pw-section-issue`.
- `pick`: choose option in a select (metadata, topics).
- `tagPii3`: apply PII tags to selected text.
- `sendCh`, `capCh`: send a channel to AI Studio and capture its response (one send per channel, fresh `new_chat` for ch1, `DUR` = page duration).

## Page facts
- `[data-action="play-both"]` toggles `aria-pressed`.
- `▶ Play unheard` only seeks; real playback starts with `aria-label="Play channel 0"`.
- Counters rise about 10% per 45 s at 1x; never touch them by script or events.
- Submit is `button` text `Submit`; accept dialogs. After Submit the page returns to the project list and the next `Unit <uuid>` appears.

## Stop the loop and ask when
- Screening flag or possible exclusion (child identifiable, sensitive topic, bleed, synthetic, pre-recorded, single speaker).
- A blocker you cannot clear with evidence, a save error that survives one real Retry, AI Studio failure (no retry or provider switch), upload refused, session/login lost.
- Submit stays disabled after both counters are cleared.
- The user says "hold", "do not submit", or "stop".

## Never
Touch counters by script or events; Skip/Release/Report; submit with blocking issues or unsaved work; invent wording; reuse another unit's findings; claim human review of the AI transcript (listening was playback; transcript stays `automatic_draft: true`, `human_reviewed: false`).

## Standing user instructions added later
- Pace: work at a normal rate, not bot-like. After every 5 submitted units the user allowed releasing one untouched unit and then starting a new one. Later the user changed the batch: do 10 units, then stop and wait 30 to 60 minutes (timer), then continue the loop.
- AI Studio empty response (0 characters, no Part A or Part B): inspect the tab first. If the model turn says "Prohibited content", resending gives the same result; use the other channel's evidence only, run signal checks (waveform and envelope cross-correlation between channels) for bleed claims, and say in the report that the failed channel has no AI evidence. If the response is empty for another reason, the user approved ONE resend and the same rule again if it recurs. Never close the AI tab before checking a 0-length read.
- Add rule: skip and delete adds whose text does not come from the AI line at that time (for example truncated text), then dismiss the reopened gap.
- If Maven shows "You've reached the work limit for this project", the loop is finished for now; tell the user.
- Browser rule from the user (everything local, no focus stealing): use the user's Chrome through the relay with ONE persistent background tab for Maven (`maven_nb`) and ONE persistent background tab for AI Studio (`ais_bg`, reuse it with goto, never open or close a tab per channel). omp's own headless Chromium and WebKit do not work: the Maven editor fails there with "TypeError: Illegal invocation" in its postMessage call. Never copy the user's token or cookies into another browser.
- Plan reader pitfall: strip everything after "Part B" from the AI file before building stretch plans or adds; Part B topic lines such as "[2.4-148.0] The speaker..." look like transcript lines and create English rows. If a plan add contains English, delete the row and dismiss the gap.
- Three-channel units exist (rows on channel 0, 1 and 2; extract_audio writes ch2_raw.wav; the metadata labels list three speakers). After extraction, check how many ch*_raw.wav files exist and convert and send every channel to AI Studio once. aistudio_review.py supports only channels 0 and 1: run it once per channel with that channel's rows as channel 0 and all other rows plus the other AI text as channel 1, keep only the channel-0 gaps, and merge. Stretch classification works the same way. Use the generalized `listen()` that parses `channel-(\d)`.

- Kernel loss recovery: `install` from `/tmp/maven_helpers.js`, then `def`/`def2` from `/tmp/maven_listen.js` give `listen` and `warnPass`. Save proof comes from `mv.requests()` (newest `save-draft` is 200). Submit is in the frame: focus the button, press Enter.

- Full helper set after a kernel loss: `install` (`/tmp/maven_helpers.js`), then `def`, `def2` (`/tmp/maven_listen.js`) and `def3`..`def6` (`/tmp/maven_loop.js`: `captureUnit`, `extractAndSend`, `aiOne`, `aiRead`, `readCh1`, `applyGaps`, `stretchStep`, `applyStretch`). Topics: type into `#pw-topic-search`, press Enter, fill the new `.pw-topics-list textarea`. Metadata: `select[data-field=sex]` (press the letter key), `input[data-field=accent]`, radio `pw-extra-speaker-present`. Send in AI Studio with Control down, Enter, Control up. A near-silent added backchannel row (own-channel level under about 32 dB) is deleted and its gap flag dismissed. Unit 80e5eb2c counted as batch unit 1 and 0b78736e as unit 2.
