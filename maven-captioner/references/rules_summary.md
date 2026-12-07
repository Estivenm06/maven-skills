# Image Captioning Guidelines & Anti-AI Rules Reference

This document summarizes the requirements from `/home/luigiwonka/Projects/` and the `avoid-ai-writing` skill to produce clean, compliant human captions with minimal token overhead.

---

## 1. Caption Requirements

### Short Caption
- **Length**: Single complete sentence, typically 6–20 words (max 25).
- **Content**: Describe primary visible subject, key visible attributes, action/pose, and setting.
- **Tone**: Plain, objective, present tense.

### Detailed Caption
- **Length**: Minimum 26 words (strictly > 25 words).
- **Structure**: 1 to 3 sentences expanding on the short caption with additional visible details (colors, materials, locations, background).
- **Constraint**: Must describe the same image as the short caption without simply copying it.

---

## 2. Anti-AI & Human Writing Rules (avoid-ai-writing summary)

1. **No Opinion or Quality Words**:
   - Never use: *vibrant, lively, picturesque, stunning, gorgeous, beautiful, rustic, sleek, elegant, charming, impressive, testament to, nestled, iconic*.
2. **No Assumptive Language**:
   - Never use: *appears, seems, likely, probably, possibly, suggesting, may be*.
3. **No Camera or Meta Jargon in Captions**:
   - Never use: *the image shows, in this photo, close-up shot, shallow depth of field, wide angle, high-angle, frame*.
   - Use plain descriptions: *seen from above, blurred background, close view*.
4. **No Unsupported Motion or Roles**:
   - Do not claim a car is *driving / speeding* unless motion blur is visible. Use static verbs: *sits on the road, rests, is parked*.
   - Do not invent roles: use *person in a white coat* instead of *scientist/doctor*, *person carrying a tray* instead of *waiter*.
5. **No AI Sentence Formulas**:
   - Avoid *It's not X — it's Y*, *Not only X but also Y*, or theatrical em dashes.

---

## 3. Workflow Fields
- **Image Error**: Select `No (No Issue Identified)` unless corrupted or unidentifiable.
- **Describe visible viewpoint**: Only fill if distinct (e.g. *View from above looking down...*); otherwise **leave blank**.
- **Image style**: Optional; **leave blank** by default.
- **Timer Requirement**: Spend **at least 3 minutes** per unit (remaining timer ≤ 2:00 / 120s) before submitting.
- **Session Target**: Run until **Session 20**, then click **Release**, and click **Start** to begin a fresh batch.
