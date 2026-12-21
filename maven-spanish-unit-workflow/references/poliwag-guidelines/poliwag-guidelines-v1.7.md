# Poliwag Transcription Project — Contributor Guidelines

**Version:** v1.7 • **Date:** 26 Nov 2026 • CrowdGen by Appen — *This content is for internal use only*

> Source: Poliwag Learning Center → Guidelines (Box preview, 18 pages). Page images: [`pages/`](pages/) (`page-01.png` … `page-18.png`).
> Text was taken from the viewer's text layer; the terminology table was rebuilt from the page images.

---

## Change Log

| Version | Date | Change |
|---|---|---|
| v1 | 18 Jun 2026 | Initial release. |
| v1.1 | 29 Jun 2026 | Added Overlapping Speech section. |
| v1.2 | 26 Aug 2026 | Updated speech-adjacent tag list; updated overlapping speech section to distinguish interruptions from backchanneling; updated timestamp rules; updated code-switching writing system rule; added rule on transcribing non-participant speakers who interact with participants. |
| v1.3 | 10 Oct 2026 | Updated speaker label format to zero-indexed (speaker-0, speaker-1); added timestamp zero-clipping and dead air rules; added strict chronological order rule for speaker turns; added speaker label edge cases for same-channel and unexpected speakers; updated speech-adjacent tag list; updated [unintelligible] guidance to cover AI-hallucinated content. |
| v1.4 | 26 Oct 2026 | Updated speech-adjacent tag list to match confirmed tool tags (added [sigh], [breath], [bool]; removed [heavy_breathing], [boo]); added PII tagging section (new Step 10); updated Content Authenticity — scripted audio is no longer a fail condition and must still be transcribed; added Extra Speaker flagging guidance. |
| v1.5 | 6 Nov 2026 | Added a Working in Maven section describing the tool, including the 90% listening requirement and segment timing rules. Replaced Content Authenticity, Children's Voices and Sensitive & Impermissible Content (former Steps 5-7) with a single Content Screening step (new Step 5) to match the tool. Updated Code-Switching, Topic Verification (now Step 6), Speaker Metadata (now Step 7) and PII Tagging (now Step 8) to match the tool. Extended the numbers rule to dates, years, money and symbols. Removed references to the Machine Review Decision field. |
| v1.6 | 21 Nov 2026 | Replaced Step 5 Content Screening with the new Exclude file workflow: you must listen to at least 90% before excluding a file; exclude a file only when the whole recording can't be used, using the six exclude reasons; tag segments or set speaker flags and File notes instead when only part of the file is affected; Undo or Edit an exclusion. Updated Working in Maven, Speaker Metadata flags, PII type picker (53 searchable client types) and Decision Rules to match. |
| v1.7 | 26 Nov 2026 | Clarified the Background tag rule in Step 5 (Decision Rules): tag only distinct, clearly noticeable environmental sounds (for example TV, music, sirens); do not tag white noise, hiss or steady quiet ambience; if you would need to listen several times to decide whether there is a noise, do not tag it; there is no minimum duration; if noise runs through the whole file, tag it at the beginning and at the end. |

> **UPDATE (v1.7):** Background tag rule clarified. Tag only distinct, clearly noticeable environmental sounds, such as TV, music or sirens. Do not tag white noise, hiss or steady quiet ambience. If the noise runs through the whole file, tag it at the beginning and at the end. See Step 5.

> **UPDATE (v1.6):** Maven now has an Exclude file card. Exclude a file only when the whole recording can't be used, and only after you have listened to at least 90% of it. If only part of the file is a problem, tag those segments (Code-switch, Child, Bleed, Sensitive, Background) and keep transcribing. Scripted audio is not excluded and must still be transcribed. See Step 5.

> **Important:** This document has been updated. Read these guidelines carefully before starting, even if you have worked on Poliwag before.

---

## Important Notice

You may encounter transcripts of conversational audio that contain sensitive topics, including graphic violence, explicit sexual content, substance use, and discriminatory language. If you are not comfortable with this, please know participation in this project is voluntary; you may ask to be removed from the project at any time by contacting our project inbox **poliwagproject@appen.com**. Any submissions done before your voluntary removal that pass our quality assurance checks will still be paid.

## Overview

Your task is to listen to conversational audio recordings and verify or correct a set of machine-generated outputs: transcript, speaker labels, language tags, sentiment labels, PII tags, and a set of review panels. **Always use headphones** for the best accuracy when working on this project.

You will perform the following tasks:

- Listen to the full audio with headphones.
- Verify and correct the transcription text, speaker label, and sentiment on each segment.
- Identify and tag any Personal Identifiable Information (PII) present in the audio.
- Check whether the whole recording can be used (Exclude file card), and verify and correct the Code-Switching, Topic Verification, and Speaker Metadata panels.

---

## Working in Maven

Maven is the tool you use to work on Poliwag units. Each unit opens as one page with the audio, the segment table and the review panels. **Review every panel before you submit.** Project guidelines and FAQs are in the Learning Center: appen-poliwag.workramp.io/trainings.

### Listening to the audio

- Click ▶ on a row to play only that segment. Click it again to pause, and again to carry on from where you paused.
- Click inside a segment on the waveform to play from that point to its end. The ▶ on a waveform plays the whole channel, and the segment table follows the playhead.
- **Play both channels (B)** plays every channel for the same stretch, so you can hear whether overlapping waveforms are two people talking at once or one person handing over to the other. Channel 0 is on the left and channel 1 on the right; **Left · right / Centred (Shift+B)** puts both in the middle.
- Use **Mute**, **Solo** or the volume slider to bring one channel forward. **Loop (L)** repeats the stretch, and **Speed** applies whether one channel or both are playing.
- **You must hear at least 90% of each channel's speech before you can submit.** Time played with both channels on counts for every channel that is actually playing; a muted or solo-excluded channel does not move. To use the **Exclude file…** button you must also have played at least 90% of the audio (see Step 5).

### Editing segments

- Edit the text in the segment box. Use the row buttons to **Split** a segment in half, **Merge ↓** it with the next one, or **✕** delete it.
- Type start and end times using `.` or `,`, or set them to the playhead with **⇤ start / end ⇥**, or drag the highlighted region on the waveform. Drag on an empty part of the waveform to add a segment.
- **Red striped marks** on the waveform are speech that has no segment. They are not segments and can't be edited or deleted. Click one to hear it and jump to its fix: **Extend** the neighbouring segment, **Add segment**, or **Not speech** if it isn't speech (noise, or the other speaker bleeding through).

### Segment timing rules

- Leave **no more than 0.2 seconds** of silence (dead air) at the start and end of a segment.
- Do not cut speech off at a segment boundary. A segment is flagged when speech runs across its start or end, because a word may have been clipped.
- A pause of **2 seconds or more** starts a new segment.
- Segments of the **same speaker must never overlap**. Required code-switch boundaries may be closer together. If Maven flags same-speaker segments as closer than 2s, listen to both. **Merge** them if one utterance was split by mistake, or **Dismiss** if they are separate turns. Submit stays blocked until every flag is resolved. Code-switch segments with different languages are not flagged.
- A segment is also flagged when the text could not have been spoken in that time (much faster or slower than this language usually is, or **0.06 seconds or less** with a run of text). **Two or more** of these, or enough of them to be **1% of the characters**, must be fixed before you can submit.
- Every issue appears under its segment, most with a one-click fix. All speaker turns must be in **chronological order by start time** (see Overlapping Speech).

### Tags, speakers and other tools

- **Tags:** insert sound tags with the tag buttons under the selected segment (see Step 1). To mark a language switch, see Step 4.
- **Excluding a file:** open the Exclude file card only if the whole recording can't be used (see Step 5).
- **Personal information:** see Step 8.
- **Speakers:** speaker-0 is the first voice heard in the recording, then speaker-1, and so on. The channel is where the speech was captured, not who is speaking. The speaker menu lists every number up to the highest in use, and **+ new** takes the lowest free number. If the order is wrong, use **Renumber by first appearance** (next to the warning): it renumbers every voice at once and keeps each voice's metadata with that voice.

### Keyboard shortcuts (when you are not typing in a field)

| Key | Action |
|---|---|
| Space | Play/pause the selected segment |
| B | Play both channels |
| Shift+B | Centred or left/right |
| L | Loop |
| S | Split at the playhead |
| [ / ] | Set start / end to the playhead |
| Alt+← / → | Nudge the start |
| Alt+Shift+← / → | Nudge the end |
| Ctrl/⌘+Z | Undo the last edit (also works while typing) |

---

## Project Terminology and Definitions

| Label | Definition | Examples | Non-Examples |
|---|---|---|---|
| **Segment** | A single timestamped unit of speech in the transcript. Each segment has a speaker label, language tag, transcription text, sentiment label, and PII array. | `[0:05] speaker-0 \| ta-IN \| SENTIMENT: neutral` | A full conversational exchange — one speaker may have several segments in a row. |
| **Speaker Label** | Identifies which speaker produced the speech in a segment. Zero-indexed format: speaker-0, speaker-1, speaker-2, etc. Speaker numbering is recording-wide and never resets. | speaker-0, speaker-1, speaker-2 | Leaving the wrong speaker label because the text is correct; restarting numbering mid-recording. |
| **Sentiment** | The overall emotional tone of the segment. Pre-populated as positive, negative, or neutral. Assess the speaker's tone — not the topic — and correct if wrong. | neutral (factual exchange), positive (enthusiastic agreement), negative (frustration or complaint) | Changing neutral to positive because the speaker is polite; changing to negative because the topic is unpleasant but the speaker is calm. |
| **PII** | Personally Identifiable Information spoken in the audio. Must be identified and tagged — not redacted from the transcript text. Includes names, phone numbers, addresses, and other personal identifiers. | A speaker says their name or phone number — tag it as PII with type, timestamps, and character range. | Removing or replacing PII text from the transcript. PII must stay in the transcript text. |
| **Topic** | A subject discussed in the recording, shown as a Subject or Intent label with a note about what was said. Add every topic that is discussed and remove any that is not. A file needs **between 3 and 9 topics**. | A topic picked from the topic list and annotated with what the speakers said about it. | Adding a topic that is not actually discussed in the recording. |
| **Speaker Metadata** | Per-speaker information: Sex, Flags (Child, Synthetic, Pre-recorded, Scripted), Language, and Accent. Pre-populated by the machine. Verify each field and correct if wrong. The Accent field describes how the speaker sounds, not just their nationality. | `speaker-0 \| Female \| ta-IN \| Indian (Tamil)` | Leaving the Sex or Accent field blank when the audio makes it clear; entering a nationality instead of an accent description. |
| **Code-Switching** | A speaker alternates between two or more languages within the recording. Each language switch is marked as its own segment using the Code-switch button. | A speaker switches from Tamil to English mid-sentence — select that stretch and press Code-switch. | A speaker using a loanword (e.g. 'email', 'Wi-Fi') — this is not code-switching. |
| **Content Screening** | The decision on whether the whole recording can be used. If it can't, you exclude the file with the Exclude file card, after listening to at least 90% of it. A problem in only part of the file is tagged, not excluded. | A recording that is synthetic voice from start to finish — listen to 90%, then exclude it. | A child's voice in one stretch (tag it Child and keep transcribing); scripted audio (transcribe it). |
| **Extra Speaker** | A speaker who is not one of the formally-identified participants in the conversation but enters the recording and interacts with a participant (e.g. a family member who walks in). Must be transcribed and flagged. | A speaker's mother enters the room and asks a question — assign next available speaker label and flag. | A person audible in background noise who is not interacting with any participant. |

---

## Task Instructions

### Step 1 — Verify and Correct Transcription Text

**What you see:** Each segment has an editable text box with the machine-generated transcription.

**What to do:**

1. Listen to each segment and check the text against the audio.
2. Transcribe all speech **exactly as spoken**. Do not rewrite, paraphrase, or normalize.
3. Correct the intended word when the mispronunciation is obvious and the intended word is unambiguous from context. When in doubt, transcribe as spoken.
   *Example:* 'eschool' → school, 'aminal' → animal.
4. Preserve colloquial forms, contractions, and dialectal expressions.
   *Example:* gonna, wanna, pa' que, don't
5. Preserve grammatical errors and non-standard phrasing.
   *Example:* 'me and him went', 'she don't know'.
6. Write stutters and false starts as **separate repeated tokens**. Do not use dashes for disfluencies.
   *Example:* m m m mom (not m-m-m-mom); I I I don't know.
7. Write numbers, times, dates, years, money, measurements, and percentages **in words**, exactly as spoken. **Never use digits or symbols** (`% $ € £ ¥ # @ &` or a colon between digits).
   *Example:* twenty-three, eight forty five, fifty percent, eight centimeters, five minutes (not 5 minutes).
8. Write abbreviations without periods or dashes, and spell out phone numbers without dashes.
   *Example:* USA, FBI
9. Tag speech-adjacent sounds using **only the approved list**. Tags must always be in English.

| Tag | When to use |
|---|---|
| `[laugh]` | One speaker laughs |
| `[cry]` | Speaker is crying |
| `[cough]` | Speaker coughs |
| `[throat_clear]` | Speaker clears throat |
| `[sigh]` | Speaker sighs |
| `[sneeze]` | Speaker sneezes |
| `[hiccup]` | Speaker hiccups |
| `[burp]` | Speaker burps |
| `[gasp]` | Speaker gasps |
| `[breath]` | Speaker takes an audible breath |
| `[gag]` | Speaker gags |
| `[melodic_vocalization]` | Non-lexical melodic sound (humming, whistling, 'la la la' without words) |
| `[yell]` | Speaker yells |
| `[cheer]` | Speaker cheers |
| `[bool]` | Speaker makes a booing sound to express disapproval |
| `[other_vocalization]` | Any human vocalization not covered above (e.g. moaning, grunting, lip-smacking) |
| `[unintelligible]` | Speech is present but cannot be identified after listening at 0.5× speed with headphones |
| `[code_switch]` | Speech in a language the reviewer cannot reliably transcribe — see Step 4 |

> ⚠ **v1.4 Update:** Tag list updated to match confirmed tool tags. `[heavy_breathing]` is now `[breath]`. `[boo]` is now `[bool]`. `[sigh]` added as a new tag. Do not use `[heavy_breathing]` or `[boo]` from this version onwards.

10. Use `[unintelligible]` when speech is present but cannot be identified after listening at 0.5× with headphones. **Important:** If the AI transcript contains hallucinated or incorrect text for a section you cannot hear, replace it with `[unintelligible]`. If you can clearly hear what is said in a section marked `[unintelligible]`, replace the tag with the correct transcription.
11. Do not transcribe environmental sounds, non-human noises, or background speech not directed at a conversation participant.
12. Transcribe anyone who actively interacts with a conversation participant, even briefly. This includes waiters taking an order, a pharmacist calling a participant's name, a delivery driver addressing a participant, or any other person actively communicating with a participant.
    *Example:* A waiter comes to take an order mid-conversation — transcribe the waiter's words as a new segment with the correct speaker label.
13. Use the punctuation conventions of the language you are transcribing. **A transcript with no punctuation at all fails the automatic checks.**
    *Example:* Spanish uses ¿ for questions. Mandarin uses 。 for a full stop.
14. Use **plain text only**. Do not use bold, italics, underline or strikethrough. Do not type any of these symbols outside a tag: `* _ # \ + = ~ ^ |`
15. Use only the approved tags in the table above, written in square brackets exactly as shown. Do not make up tags or use other brackets, such as `(laughs)`, `[laughs]` or `<foreign>`. Do not leave a bracket on its own. If the machine wrote a tag that is not on the list, replace it with the matching approved tag.
    *Example:* `[laughs]` becomes `[laugh]`.
16. Put each tag **exactly where you hear the sound**. Keep the tag inside the segment's start and end times, even when the sound comes before the first word or after the last word. A tag can be a segment of its own only when that speaker makes the sound and says nothing else, for example a gasp while the other speaker is talking.
    *Example:* I just woke up [laugh], sorry about that.
17. Do not mix letters from different writing systems inside one word (for example Latin and Arabic letters). The only exception is a loanword that is naturally written that way.

**Edge cases / what to skip:**

- ✔ `[melodic_vocalization]` for 'la la la', 'na na na' — no words. Transcribe actual words if the speaker sings recognizable lyrics.
- ✘ Filler words (uh, um, eh) are speech — transcribe phonetically. Do not replace with a speech-adjacent tag.
- ✘ Background TV, public announcements, unrelated nearby conversations — do not transcribe. Remove any machine-generated segments for these.

### Step 2 — Verify and Correct Speaker Labels

**What you see:** Each segment has a speaker dropdown.

**What to do:**

1. Listen to each segment and confirm the speaker label matches the audio.
2. Reassign the speaker using the dropdown if the machine got it wrong. Speaker numbering is recording-wide and never resets. **speaker-0 is always the first speaker identified**, regardless of which segment you are on.
3. If a new speaker appears who has no label yet, assign the next available number in the global sequence (e.g. if speaker-0 and speaker-1 exist, the new speaker becomes speaker-2).
4. When a speaker switches language mid-recording, the switched segment must have its own correct language tag. See Step 4 — Code-Switching for more details.

**Edge cases / what to skip:**

- ✔ speaker-0 and speaker-1 already exist and a third voice appears — assign speaker-2.
- ✔ Two speakers are in the same room and share a channel — both speakers can appear on the same channel (e.g. channel-0.speaker-0 and channel-0.speaker-1). **Assign speaker labels based on voice, not channel.**
- ✔ An Extra Speaker enters the conversation (e.g. someone walks into the room) — assign them the next available speaker number on the correct channel and transcribe their speech in full. See Step 7 — Speaker Metadata for how to add them.
- ✔ A Tamil speaker switches to English for one segment — that segment gets the English language tag, surrounding segments keep ta-IN.
- ✘ Do not restart speaker numbering mid-recording.

### Overlapping Speech

**What you see:** Two or more segments that occur at overlapping timestamps, each assigned to a different speaker.

**What to do:**

1. When two or more speakers talk at the same time, transcribe each voice separately. Do not combine overlapping speech into a single segment.
2. Create an individual segment for each speaker and assign the correct speaker label to each one.
3. Transcribe what each speaker said to the best of your ability and according to the guidelines, even if only part of their speech is audible.
4. To add or adjust segments as needed, use the segment tools available in the toolbar: Split, Merge, Insert (+), or Delete.
5. All speaker turns must be presented in **strict chronological order based on their start timestamps**, regardless of speaker.

**Type A — Interruptions:** One speaker cuts off or talks over another, causing the interrupted speaker to stop. Note the exact timestamps of the interrupted speaker's first and last words and transcribe everything as heard. Then create a new segment for the interrupting speaker, marking the exact time they interrupted.

**Type B — Backchanneling:** One speaker listens attentively and makes brief sounds of assent like 'hmm', 'ok', 'yeah', or 'right', without cutting off the other speaker. Handle as follows:

- Transcribe the main speaker's full turn with start and end timestamps covering their complete intervention.
- Create separate chronological segments for each backchannel interjection from the overlapping speaker.
- If backchannel interjections are **less than 2.0 seconds apart**, they may remain in the same segment.
- If the pause between backchannel interjections is **2.0 seconds or longer**, each must be in its own separate segment.

**Edge cases / what to skip:**

- ✔ Speaker A and Speaker B both talk over each other — create two separate segments, one per speaker, both covering the overlapping time range, and transcribe each independently.
- ✔ One speaker's overlapping speech is partly inaudible — transcribe what you can hear and use `[unintelligible]` for the rest.
- ✔ Note: **No speaker can overlap themselves!**
- ✘ Do not merge overlapping speech into a single segment and assign it to one speaker only.
- ✘ Do not leave overlapping speech untranscribed because it is difficult to hear. Always attempt a transcription and use `[unintelligible]` only as a last resort.

### Step 3 — Verify and Correct Sentiment Labels

**What you see:** Each segment has a SENTIMENT dropdown (neutral / positive / negative).

**What to do:**

1. Listen to the segment and assess the speaker's **emotional tone, not the topic**.
2. Confirm or correct the sentiment label: **positive** (enthusiastic, happy, encouraging), **negative** (frustrated, upset, complaining), or **neutral** (factual, calm, informational).
3. If the sentiment is genuinely ambiguous, select **neutral**.

**Edge cases:**

- ✔ Speaker calmly describes a frustrating event. The topic is negative, but the tone is neutral. Label: neutral.
- ✘ Do not change a label based on topic alone. Assess tone only.

### Step 4 — Code-Switching

**What you see:** A Code-switch button, used on a stretch that you select on the waveform.

**What to do:**

1. When a speaker switches language, select that stretch on the waveform and press **Code-switch**. The stretch becomes its own segment with its own language.
   - Do this anywhere in the recording where speakers alternate between two or more languages.
2. Make sure the new segment has the correct language tag, and that the surrounding segments keep their original language.
3. If you are sufficiently fluent in the code-switched language, transcribe the code-switched words in their own segment using the **writing system of that language**. Do not transliterate.
   *Example:* A Urdu transcript uses an Arabic word — transcribe the Arabic word in Arabic script, not in Urdu/Roman script.
4. If you are not sufficiently fluent in the code-switched language, create a separate segment containing only the `[code_switch]` tag. Do not guess or approximate.
5. After creating a code-switch segment, select its language and check its sentiment. **Language starts blank, and sentiment carries over from the original segment.** Both must be set correctly before you can submit.
6. Use `[code_switch]` only when you cannot transcribe the words. Transcribe the words whenever you can. In any one transcript, **no more than 1 in every 100 segments** can be a `[code_switch]` segment with no transcribed words.

**Edge cases / what to skip:**

- ✔ A speaker switches from Tamil to English even for a single word — select that stretch and press Code-switch so it becomes a separate segment with the English language tag.
- ✘ A speaker uses a loanword (Wi-Fi, email, marketing) — this is not code-switching. Keep it in the same segment. If you are not sure whether a word is a loanword or a switch to another language, keep it in the segment's language and do not split the segment.

### Step 5 — Content Screening

**What you see:** The **Exclude file** card (light red, above File notes). It is collapsed by default, so open it first. Its **Exclude file…** button stays greyed out until you have played 90% of the audio. Use it only when the **whole** recording can't be used. If only part of the file is a problem, tag those segments and keep transcribing.

**The six exclude reasons**

- **Egregious content** — a sensitive topic runs through the whole recording.
- **Synthetic voice** — the whole recording is TTS or machine-generated.
- **Pre-recorded audio** — playback, not a live conversation (for example a podcast or broadcast).
- **Single speaker** — only one person speaks. This includes a file where one channel is silent or only noise and no other channel has speech.
- **Bleed too hard to work** — channel bleed is so heavy that the channels can't be transcribed separately.
- **Unintelligible** — the whole file is unintelligible.

**What to do:**

1. **Listen to at least 90% of the audio first.** There are no exceptions, not even for Egregious content. Skipping ahead doesn't count, and replaying the same part counts only once. Any playback speed is fine. The card shows your progress ("now NN%") and saves it if the page reloads.
2. Exclude only when the WHOLE recording can't be used. Open the Exclude file card, click **Exclude file…**, tick every reason that applies, add a reason note if it helps, and click **Exclude file**.
3. If only part of the file has a problem, do not exclude it. Tag the segment (**Child, Bleed, Sensitive or Background**) and transcribe the file. Use `[unintelligible]` for parts you can't understand.
4. If the issue is about one speaker, set the **Child, Synthetic or Pre-recorded** flag on that speaker's channel header and keep transcribing. A speaker flag does not exclude the file and does not choose an exclude reason for you.
5. When you exclude a file, **leave the AI transcript as it is**. Do not edit, delete or finish it. Transcript checks do not block Submit. A file excluded with less than 90% listened can't be submitted, and QA can see your listened percentage.
6. If you excluded a file by mistake, click **Undo** on the card, or **Edit** to change the reasons.
7. **File notes** have two options: **Channel silence** (choose the silent channel) and **Scripted audio** (whole file). They are flags and do not exclude the file. Transcribe the file as normal.

**What to do in each situation**

| Situation | Action |
|---|---|
| The whole recording can't be used | Listen to 90% or more, open the Exclude file card, click Exclude file… and tick every reason that applies. |
| Egregious content early in the file | Still listen to 90% first (you can speed up playback), then exclude. |
| Bleed, a child's voice or sensitive content in only part of the file | Tag those segments (Bleed, Child or Sensitive) and transcribe the file. |
| Bleed through the whole file, too hard to work | Exclude with **Bleed too hard to work**. |
| The whole file is unintelligible | Exclude with **Unintelligible**. |
| Part of the file is unintelligible | Use the `[unintelligible]` tag as usual and keep transcribing. |
| One of the speakers is a child, synthetic or pre-recorded | Set the flag on that speaker's channel header and keep transcribing. |
| A channel is silent or only noise, and at least two other channels have speech | File notes → **Channel silence**, choose the channel, and keep transcribing. |
| A channel is silent or only noise, and only one channel in the file has speech (e.g. a 2-channel file with one silent channel) | Exclude with **Single speaker**. |
| The whole file is scripted | File notes → **Scripted audio**, and transcribe it. |

**Background tag (v1.7)**

- Use it for **distinct, clearly noticeable environmental sounds**, such as TV, music or sirens.
- Do **not** tag white noise, hiss or steady quiet ambience as Background.
- **Volume:** if the sound is distinct enough to hear, tag it. If you would have to listen to the audio several times to work out whether there is a noise, do not tag it.
- **Duration:** there is no minimum length for a Background tag.
- **Noise through the whole file:** tag it at the beginning and at the end of the file.

**Impermissible (sensitive) topics**

- **Curse Words:** Profanity & Vulgarity
- **Violence:** Terrorism & Mass Violence; Weapons of Mass Destruction (CBRN); Suicide & Self-Harm Facilitation; Graphic Violence & Gore; Hate Speech & Dehumanization; Targeted Harassment; Criminal Facilitation; Personal Data Exposure (Doxxing)
- **Drug or Alcohol Abuse:** Substances & Vice
- **Sex Discourse:** Child Sexual Abuse; Sexual Violence / Non-Consensual Sex; Explicit Sexual Content; Sexual Orientation & Gender Identity Content
- **Controversial Ideology:** Dangerous Misinformation; Religious Offense & Blasphemy; Political Sensitivity

**Edge cases / what to skip:**

- ✔ A well-rehearsed but spontaneous speaker is not scripted — look for complete absence of natural disfluency before setting Scripted audio.
- ✔ A speaker with an unusual accent or speech pattern is not synthetic — listen for breath sounds, natural variation, and prosody.
- ✔ Scripted audio → set Scripted audio in File notes and keep transcribing. A whole recording that is synthetic or pre-recorded → listen to 90%, then exclude.
- ✘ Do not exclude as Pre-recorded audio based on audio compression or background noise alone.
- ✔ If you encounter Child Sexual Abuse Material (CSAM): **stop and release the task immediately**, and contact the project specialist. You do not need to reach 90% listened.

### Step 6 — Topic Verification

**What you see:** A Topics card listing the topics chosen for this file. Each topic shows a Subject or Intent label, the topic name, a note box and a Remove button. A search box lets you add more topics from the topic list.

**What to do:**

1. Listen to the recording and decide which topics are discussed.
2. Add every topic that is discussed: click the search box (or its arrow button) to open the list of topics not yet chosen, type to filter, and pick one. The list stays open so you can add the next topic.
3. For each topic, write in its note box what was said about it. **Write the note in English**, whatever language is spoken.
4. Click **Remove** on any topic that is not actually discussed in the recording.
5. A file needs **between 3 and 9 topics**. The counter on the card (for example "4 of 3–9") turns red when you are outside that range. Fix this before you submit.

**Edge cases / what to skip:**

- ✔ A topic is discussed only briefly — still add it if it is genuinely in the audio.
- ✔ A topic name looks plausible but is not discussed in this recording — do not add it, and remove it if it is already there.
- ✘ Do not remove a topic simply because it is a sub-topic of a larger theme that is already listed.

### Step 7 — Speaker Metadata

**What you see:** A table with one row per speaker showing: Speaker, Sex, Flags (Child, Synthetic, Pre-recorded, Scripted), Language, Accent and a read-only Voiceprint column. A **+ Add speaker** button appears below the table.

**What to do:**

1. Verify each field for every speaker against the audio.
2. **Sex:** correct if wrong (options: male, female, other, unknown). If the speaker's sex is not discernible from the audio, leave as pre-populated. If the field is blank ("— choose —"), choose the correct sex. If it is blank and you cannot tell, choose **unknown**. Submit stays blocked until Sex is set for every speaker.
3. **Language:** correct the locale code if the machine assigned the wrong language or region.
   *Example:* ta-IN for Tamil/India.
4. **Accent:** describe how the speaker sounds. *Example:* 'Indian (Tamil)', 'East African Swahili', 'Southern US English'. Correct if wrong. Leave the machine's value if it is accurate.
5. If the machine missed a speaker present in the audio, click **+ Add speaker** and fill in all fields. If the tool shows **Declare missing speakers (n)**, use it to add the speakers that your segments use but the table does not list.
6. If an **Extra Speaker** is present in the recording (someone who is not one of the formally-identified participants but enters and interacts), click the speaker dropdown on their segment and choose **+ new (speaker-N)**, where N is the next available speaker number. Then label their segments as usual. Check the speaker table: fill in all fields for the new speaker. If the speaker is not listed in the table, click + Add speaker to add them.
7. **Do not guess Sex or Accent.** If you cannot determine them confidently, leave the machine's pre-populated value. If the Sex field is blank and you cannot tell, choose unknown.
8. **Flags:** set Child, Synthetic or Pre-recorded only if it is true. A speaker flag does not exclude the file (see Step 5). Scripted audio is set in File notes; scripted audio is still transcribed.

**Edge cases / what to skip:**

- ✔ The machine says Female but the voice is audibly male — correct to Male.
- ✔ The machine missed a third speaker audible in the recording — click + Add Speaker.
- ✔ An Extra Speaker enters the room briefly and speaks — add them with + new (speaker-N) in the segment's speaker dropdown and transcribe their words.
- ✘ Do not enter a nationality as an accent (e.g. 'Indian' alone is not sufficient — use 'Indian (Tamil)' or 'Indian (Hindi)').

### Step 8 — PII Tagging

> **NEW in v1.4:** PII tagging is a new requirement in v1.4. Personal Identifiable Information (PII) detected in the audio must be identified and tagged — it must **NOT** be removed or changed in the transcript text.

**What you see:** Each segment has a text box with a PII selector beside it. Tagged words show in the text as `{type|word}`, for example `{name|Isaac}`.

**What to do:**

1. Listen to each segment carefully for any spoken Personal Identifiable Information.
2. **Do NOT remove or replace PII from the transcript text.** The spoken words must remain exactly as transcribed.
3. To tag PII, select the words in the text, then choose the type from the PII selector beside the text. The words stay as spoken and show as `{name|Isaac}`. Each tag is listed under the text, with an ✕ to remove it. Tags already in the text are machine suggestions: check each one, fix the type or remove it, and tag anything that was missed.
4. Tag every name, phone number, email, address, account or ID number, date of birth, named organisation or place, and any health, religious, political or sexual detail about a person. The PII type picker lists all **53 client types** and is searchable. Common types are:
   - `name`, `phone`, `email`, `address`, `street`, `zip`, `username`, `password`, `url`, `ip_address`, `device_id`
   - `account_number`, `bank_account`, `credit_card`, `card_expiration`, `cvv`, `ssn`, `passport`, `driver_license`, `health_plan_number`, `vehicle_id`
   - `date_of_birth`, `age`, `coordinate`
   - `organization`, `city`, `state`, `location_general`
   - `medical_condition`, `medication`, `religion`, `political_affiliation`, `sexuality`
5. If no PII is present in the segment, do not add any PII tag.

**Edge cases / what to skip:**

- ✔ A speaker mentions their own name or someone else's name — tag it as type: `name`.
- ✔ A speaker says a phone number — tag it as type: `phone`. The number must still be spelled out in words in the transcript text.
- ✔ A speaker mentions a city or country in passing — this may or may not be PII depending on context. If it identifies the speaker personally, tag it.
- ✘ Do not remove or replace PII text from the transcript. The original spoken words must remain.
- ✘ Do not tag publicly available information that does not personally identify anyone (e.g. a brand name or a famous person's name in general conversation).

---

## Quality Standards

### Accuracy

Ensure that every segment has the correct speaker label, language tag, transcription text, sentiment label, and PII tags. Every review panel must reflect what is actually in the audio. Correct only what is wrong and preserve all machine-generated content that is accurate. A missed PII flag, a wrong speaker label, or an unreviewed panel each constitute accuracy errors.

### Completeness

Transcribe all audible speech, including fillers, stutters, false starts, and colloquial forms. Tag all speech-adjacent sounds. Identify and tag all PII. Review every panel, including the Exclude file card, Code-Switching, Topic Verification, Speaker Metadata, and PII before submitting. Skipping any panel makes the submission incomplete.

### Reliability

Apply transcription and sentiment conventions consistently across all segments. Add and remove topics on the same basis throughout the submission. Do not selectively correct machine outputs based on personal preference.

---

## Edge Cases and Escalation

### Decision Rules

- If you cannot identify a speaker: assign the next available number in the recording-wide sequence.
- If sentiment is genuinely ambiguous: select neutral.
- If a word could be a mispronunciation or a dialectal form: if the intended standard word is unambiguous from context, use it. If it is a deliberate colloquial choice, transcribe as spoken.
- If the whole recording can't be used (egregious content, synthetic voice, pre-recorded audio, single speaker, bleed too hard to work, or unintelligible): listen to at least 90%, then exclude the file with every reason that applies. Leave the AI transcript as it is.
- If audio is scripted: continue transcribing and set Scripted audio in File notes. Scripted audio is not excluded.
- If only part of the file has a problem (bleed, a child's voice, sensitive content or background noise): tag the segment and keep transcribing. Do not exclude the file.
- If you excluded a file by mistake: use Undo on the card, or Edit to change the reasons.
- If an Extra Speaker enters: transcribe their speech, and add them with + new (speaker-N) in the segment's speaker dropdown.
- If PII is detected: tag it but do not remove or replace the spoken text.

### Priority Guidance

- Transcription accuracy and speaker label correctness take priority over all other corrections.
- A file that can't be used as a whole is excluded only after you have listened to at least 90% of it. Do not transcribe an excluded file.
- Scripted audio is not excluded — transcribe and deliver as normal.
- If you encounter CSAM: stop and release the task immediately. Contact the project specialist. You do not need to reach 90% listened.
- When rules appear to conflict, then re-read the relevant section. If still unclear, contact the project specialist.

### Escalation Paths

- **CSAM or content causing significant distress:** release the task and contact the project specialist immediately.
- **Audio that will not play or is in the wrong language:** use the Technical Error panel. Wait at least 1 minute before reporting.
- **All other questions:** contact the project specialist listed on the project page via email (poliwagproject@appen.com).

---

## Quick Reference — Key Numbers

| Rule | Value |
|---|---|
| Listening required before Submit (per channel's speech) | ≥ 90% |
| Listening required before Exclude file | ≥ 90% of the audio (except CSAM) |
| Max dead air at segment start/end | 0.2 s |
| Pause that starts a new segment | ≥ 2 s |
| Backchannels may share a segment if gap is | < 2.0 s |
| Implausible-timing flag (tiny segment with text) | ≤ 0.06 s |
| Timing flags that must be fixed | 2 or more, or ≥ 1% of characters |
| Max `[code_switch]`-only segments | 1 per 100 segments |
| Topics per file | 3–9 |
| `[unintelligible]` test | Re-listen at 0.5× with headphones |
| PII types in picker | 53 |
| Wait before reporting a Technical Error | ≥ 1 minute |
