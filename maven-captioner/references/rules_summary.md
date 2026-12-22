# Oberon / Project Origami caption rules (summary)

Sources: `~/Projects/image_captioning_guidelines.md` (version after v5), `~/Projects/1. The Basics – Commonly Missed Requirements.md`, the checklist/FAQ, common-issues and good-vs-bad files in `~/Projects/`. The page and the full guidelines win over this file.

## 1. Lengths and shape
- **Detailed Caption:** 1-3 sentences, at least 26 words (the platform counts strictly over 25). Starts with the main subject; does not open by repeating the Short Caption. Real visible detail only, never filler ("in the frame", "overall", "in view").
- **Short Caption:** one complete sentence, 6-20 words (about 25 maximum). Main subject and what it is doing, key attribute, setting. Not a list of nouns, not two sentences joined.
- Write the Detailed Caption first, then pick the most important parts for the Short Caption.
- Both captions describe the same image and agree: same subject, count, colors, quoted text. Everything important in the Short Caption is also in the Detailed Caption.
- American English, present tense, correct grammar, spelling and punctuation. No repeated words, duplicate sentences or double spaces. Read both aloud once.

## 2. Content rules
- Only what you can point to in the image. If unsure a detail is visible, leave it out.
- No meta wording: "the image shows", "in this photo", "in this wide picture", "a photo of".
- No assumptions: appears, seems, likely, probably, possibly, may/might/could be, suggesting, mostly, "X or Y" guesses, kind of, sort of.
- No guessed jobs, intent, emotions, relationships, setting labels (office, taxi, indoor/outdoor), events or religious identity. Describe clothing and visible actions.
- No motion or speed in still images unless motion blur shows it.
- Time of day and season only with visible evidence; describe the evidence (snow on the ground, a low sun).
- Historic/vintage/antique/old only when printed on the item or aging is clearly visible.
- No opinion or promotional words: beautiful, vibrant, stunning, picturesque, luxury, gourmet, rugged, striking, elegant, sleek.
- No AI patterns: showcasing, nestled, testament to, captivating, intricate details, captures a moment, "It's not X, it's Y", dramatic em dashes.
- Camera terms only when all three hold: visible, distinguishing, caption less accurate without it. Prefer everyday words (view from above, close view, blurred background). Viewpoint and style fields stay blank unless clearly useful.

## 3. Text, numbers and names
- Counts of subjects in words ("two dogs"); unclear counts: several, a few, a group of.
- Printed numbers stay digits exactly as shown, and the validator requires them inside quotes: a label reading "51". Unquoted digits fail with `[unquoted_digit]`.
- Quoted text matches the original exactly, including capitalization and punctuation. Unreadable handwriting: [illegible]. Partly hidden text: say it is partially readable; never guess characters.
- Non-English text: do not transcribe; describe it by language ("French text"). A short exact quote of a number or name printed on it is fine when it identifies the item.
- Watermarks: do not transcribe (exceptions in guidelines 4.7).
- Living people are never named. Historical figures only when clearly depicted and confidently identified. Well-known public landmarks may be named when confidently identified from their features.

## 4. Tags
- PII/PHI: phone numbers, street addresses, ID or account numbers, readable license plates, medical records written in the caption. Transcribe printed personal data exactly and tag it.
- Brand Logo: only when the brand name is readable or the logo is confidently identifiable.
- Political Content, Copyright Material, Sensitive Content, Nudity: as the guidelines define.
- Dense Text / Document Image: only for pages that are almost entirely text (a scanned page). A photo of a scene or object that also shows text gets normal captions and no Dense Text tag.

## 5. Reviewer feedback received
- Describe the scene with direct, visible details. Check spelling, drop meta wording about the picture, and keep the short and detailed captions consistent.
- Check grammar.
- Leave out extra descriptors that are not evident in the image. Describe only what is clearly visible.

## 5b. Writing style
Run every caption through the `avoid-ai-writing` skill (user rule): plain words, no AI tells, detector score 0 with no findings.

## 6. Final check before Submit
1. Detailed Caption has 26 or more words; Short Caption is one sentence of 6-25 words.
2. Restricted wording removed: meta, assumptions, camera jargon, age/provenance, opinion, AI patterns.
3. Every detail visible; no extra descriptors.
4. Digits quoted; quoted text exact.
5. Tags correct.
6. Both captions agree; spelling and grammar checked.
7. avoid-ai-writing detector: score 0, no findings, for both captions.
8. Validation shows "✅ Captions are valid".
