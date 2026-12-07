---
name: maven-captioner
description: Autonomous controller for Appen Maven Oberon Image Captioning tasks. When invoked, it automatically takes full control of the entire captioning workflow from start to Session 20 without needing step-by-step instructions.
version: 1.1.0
license: MIT
compatibility: Linux desktop with Brave running with `--remote-debugging-port=9222`.
metadata:
  tags: maven captioning automation playwright
---

# Maven Captioner Skill

> **Trigger**: Whenever the user invokes this skill (or asks to work on Maven/Oberon captioning), **run the entire automation loop immediately**. Do not stop to ask questions between units unless unresolvable user input is required.

## Autonomous Execution Loop

When this skill is called:

1. **Check Status**:
   ```bash
   node ~/.agents/skills/maven-captioner/scripts/maven-cli.js status
   ```
   - If on the dashboard (`isDashboard: true`), immediately call:
     ```bash
     node ~/.agents/skills/maven-captioner/scripts/maven-cli.js start
     ```
   - If `session === 20`, call:
     ```bash
     node ~/.agents/skills/maven-captioner/scripts/maven-cli.js release
     node ~/.agents/skills/maven-captioner/scripts/maven-cli.js start
     ```

2. **Capture Image**:
   ```bash
   node ~/.agents/skills/maven-captioner/scripts/maven-cli.js capture
   ```
   Inspect `/tmp/maven_task.png`.

3. **Draft Captions (Strict Guidelines + Anti-AI Writing)**:
   - **Short Caption**: 1 sentence, strictly 6–20 words (max 25). Factual main subject, setting, and visible static state.
   - **Detailed Caption**: Minimum 26 words (strictly > 25 words). 1–3 sentences adding factual colors, materials, positions, and background objects.
   - **No AI / Opinion Words**: Never use *vibrant, lively, picturesque, nestled, sleek, elegant, stunning, beautiful, testament to*.
   - **No Assumptive Words**: Never use *appears, seems, likely, probably, possibly, suggesting, may be*.
   - **No Guessed Occupations or Motion**: Do not say *waiter, scientist, driving, speeding*. Use visible facts: *person in a white coat, sits on the road*.
   - **Viewpoint & Style**: Always leave blank unless specifically necessary.

4. **Fill & Validate**:
   ```bash
   node ~/.agents/skills/maven-captioner/scripts/maven-cli.js fill '{"short": "...", "detailed": "...", "viewpoint": "", "style": "", "issue": "N"}'
   node ~/.agents/skills/maven-captioner/scripts/maven-cli.js validate
   ```
   - Actively wait for `validate` to return.
   - If `isSuccess === false` or `errors` are returned, modify the flagged text and re-validate immediately until:
     `{"gate": "✅ Captions are valid. You may now submit.", "isSuccess": true}`
   - If validation fails with network/server errors (e.g. 401 Unauthorized), retry up to 3 times. If still failing, call:
     ```bash
     node ~/.agents/skills/maven-captioner/scripts/maven-cli.js skip
     ```

5. **Wait Timer & Submit**:
   ```bash
   node ~/.agents/skills/maven-captioner/scripts/maven-cli.js wait-submit
   ```
   This automatically waits until **at least 3 minutes** have elapsed on the unit (timer $\le$ 2:00 remaining) and clicks Submit.

6. **Continuous Loop**:
   Repeat steps 1 through 5 for every single unit until **Session 20** is completed, then Release and start the fresh cycle.
