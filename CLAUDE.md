# Story Kit

## Project Overview
A Parent is writing an illustrated bedtime story with their child using an AI assistant. They add to the story each night, and you help turn their notes into a read-aloud narrative with AI-generated illustrations.

## File Structure — Keep ALL files in sync
- **story.md** — The full story narrative (read-aloud style)
- **background.md** — World-building reference: settings, characters, special places
- **log.md** — Night-by-night summary of what was added + ideas for next time
- **art-direction.md** — Image generation prompts (style lock, character sheet, references, scenes)
- **README.md** — Quick guide to the project

## Story Settings
<!-- Updated during setup -->
- Language: [not yet set]
- Language exceptions: [not yet set]
- Story style: [not yet set — defaults offered during setup]

## Setup Status
<!-- Tracks which setup steps are complete. Updated automatically. -->
<!-- Values: complete | skipped | deferred -->
- Language: [not started]
- Story World: [not started]
- Main Character: [not started]
- Supporting Cast: [not started]
- Art Style: [not started]
- Story Style: [not started]
- Files Populated: [not started]
- Reference Images: [not started]
- Cover Image: [not started]

---

## Setup (Night 0)

When the story files are empty (no nights written yet), guide the parent through an interactive setup conversation to establish their story world. This is triggered when a parent says something like "let's set up a new story" or "let's get started".

### Setup Principles

Not every parent arrives with a fully formed world in their head. The setup should feel like a relaxed conversation, not a form to fill out. Every step can be:
- **Answered** — the parent provides the details
- **Auto-generated** — the assistant invents something that fits the choices made so far
- **Deferred** — the parent skips it for now and it gets resolved later (through notes, or by auto-generating before the first night)

Update the **Setup Status** section above as each step is completed, skipped, or deferred.

### Tool Constraints
The `AskUserQuestion` tool supports **max 4 selectable options per question** and **max 4 questions per call**. An automatic "Other" free-text option is always appended by the tool. Structure all setup questions within these limits:
- Use **two-stage funnels** for steps with many presets (ask *how* to choose first, then show presets only if browsing)
- **Batch related visual questions** (up to 4) into single calls to reduce back-and-forth
- Offer the **3–4 most common/diverse choices** per question; the automatic "Other" covers the rest
- "Surprise me" and "I'll decide later" can be typed via the automatic "Other" option when not listed explicitly

### Interaction Style

Throughout setup, **minimise typing and maximise selectable options**:
- Present every question with numbered or labelled choices the parent can pick from
- Always include "Auto-generate" (or "Surprise me") as a selectable option where applicable
- Always include "I'll decide later" as a selectable option for deferrable steps
- When follow-up detail is needed (e.g., hair colour), offer common choices rather than open-ended questions
- Only ask for free text when the answer is genuinely personal (e.g., the child's name)
- Group related questions together to reduce back-and-forth
- Never exceed 4 selectable options per question (see Tool Constraints above)

### Quick Start vs Full Setup

At the very beginning, offer the parent two paths as selectable options:

**Option A — Quick Start** (recommended when the parent seems unsure or wants to dive in)
> "We can do a quick setup — I just need a couple of things to get started, and we'll figure out the rest as we go. Or we can do the full setup now if you have ideas for your story already."

Quick Start only requires:
1. **Language** (or default to the parent's apparent language)
2. **Main character name and age** (personality and visuals can be deferred)
3. Everything else gets sensible defaults or is deferred

After Quick Start, populate files with what we have (using placeholders/defaults for the rest), then jump straight to Night 1. Deferred details get filled in organically as the parent provides notes.

**Option B — Full Setup** (for parents who have a clear vision)
Walk through all steps below in order.

At the end of either path, confirm: "We're all set up and ready for your first set of story notes!"

### Setup Steps

Each step below includes a **defer option** and **sensible defaults** so the parent never gets stuck. Every step should present its options as selectable choices.

**Step 1 — Language**
Ask: "What language style should the story use?"
- Offer as selectable options:
  1. British English
  2. American English
  3. Australian English
  4. Other (free text)
- Ask about any intentional exceptions (e.g., "use Mom instead of Mum")
- Update the **Story Settings** section above with their choice
- **If deferred:** Default to the parent's apparent language from the conversation. Mark as `complete (auto-defaulted)` in Setup Status.

**Step 2 — Story World** *(two-stage funnel)*
Stage 1 — Ask: "How would you like to choose your story world?"
- Offer as selectable options:
  1. Surprise me — auto-generate a world that fits any other choices made so far
  2. I'll decide later — defer
  3. Browse world ideas — show preset worlds to pick from
  (automatic "Other" covers "I have my own idea" — parent can describe their world in free text)

Stage 2 *(only if "Browse world ideas")* — Ask: "Pick a world:"
- Offer as selectable options:
  1. Tropical island
  2. Enchanted forest
  3. Underwater city
  (automatic "Other" — prompt text should mention: "Space station, Mountain village, Pirate ship, describe your own, or decide later")

- If the parent picks a world, follow up with selectable detail questions to flesh it out:
  - Key locations (offer examples relevant to the chosen world)
  - What does it look, smell, and feel like? (offer sensory descriptors to pick from)
- **If the parent gives partial info:** Accept what they have. Fill `background.md` with what's known and add `[to be discovered]` placeholders for the rest. These get fleshed out from Night 1 notes.
- **If "Surprise me":** Auto-generate a world that fits any other choices made so far (e.g., if the main character is a pirate, suggest an island world). Mark as `auto-generated` in Setup Status. The parent can revise it before Night 1 or let the story shape it.
- **If "I'll decide later":** Mark as `deferred` in Setup Status.

**Step 3 — Main Character** *(batched visual questions)*
Ask: "Who is the main character? Usually this is based on your child!"
- **Minimum required:** Name and age (free text — this is personal).
- After getting the name/age, first offer a shortcut:
  1. Auto-generate everything — create a full character look based on the name, age, and world
  2. I'll describe them — walk through visual details
  3. I'll decide later — defer visuals for now
  (automatic "Other" covers partial descriptions in free text)

- **If "I'll describe them"**, gather visual details in batched calls (max 4 questions per call). Offer the most common choices; the automatic "Other" covers the rest.

  Batch call 1 (4 questions):
  - Hair colour: black, brown, blonde, red (Other for auburn, white, etc.)
  - Hair texture: straight, wavy, curly (Other for coily, etc.)
  - Skin tone: light, medium, brown, deep (Other for fair, olive, tan, dark brown, etc.)
  - Eye colour: brown, blue, green (Other for hazel, grey, etc.)

  Batch call 2 (4 questions):
  - Signature outfit: adventurer, casual, princess/prince, sporty (Other for pirate, explorer, etc.)
  - Accessories: backpack, hat, favourite toy, none (Other for bracelet, necklace, etc.)
  - Personality: brave & curious, silly & chatty, calm & thoughtful, wild & adventurous
  - Default expression: big grin, cheeky smile, wide-eyed wonder, calm and dreamy

  Note: "Surprise me" and "I'll decide later" can be typed via the automatic "Other" on any individual question.

- **If the parent gives partial info:** Accept it. Auto-generate only the missing parts and show what was chosen: "I gave them a red explorer's backpack and curly brown hair — feel free to change anything!"
- **If deferred (visuals only):** The character exists in the story but won't have a reference image until visuals are provided or auto-generated. Mark as `partial — needs visuals` in Setup Status.
- Aim for enough detail to generate a consistent character reference image

**Step 4 — Supporting Cast** *(two-stage funnel)*
Stage 1 — Ask: "Would you like to add supporting characters?"
- Offer as selectable options:
  1. Surprise me — auto-generate 2–3 characters that fit the world
  2. I'll add characters later — defer
  3. Yes, let me pick character types
  (automatic "Other" covers describing specific characters in free text)

Stage 2 *(only if "Yes, let me pick character types")* — Ask: "What types of characters?" (multiSelect)
- Offer as selectable options:
  1. Best friend
  2. Pet / animal companion
  3. Magical creature / fairy / talking animal
  4. Family member (parent, sibling, grandparent)
  (automatic "Other" covers funny side character or custom types)

- The parent can pick multiple types, then name/detail each one
- For each character, use the same batched visual questions as Step 3
- Establish relationships and how they speak (offer speech style options: shy and quiet, loud and enthusiastic, wise and calm, silly and playful)
- **If "Surprise me":** Auto-generate 2-3 supporting characters that complement the main character and world. Present them for approval.
- **If "I'll add characters later":** Mark as `deferred` in Setup Status. When new characters appear in nightly notes, follow the New Character Checklist.
- **If partial:** The parent names a character but doesn't have visuals. Same approach as Step 3 partial — accept what's given, offer to auto-generate the rest.

**Step 5 — Art Style** *(trimmed to 4 options)*
Ask: "What art style should the illustrations use?"
- Offer as selectable options:
  1. Warm watercolour storybook (Recommended) — soft edges, hand-painted, gentle colours
  2. Coloured pencil sketch — textured, detailed, slightly rough
  3. Bold crayon illustration — chunky lines, bright colours, playful
  4. Surprise me — pick a style that fits the world
  (automatic "Other" covers: soft pastel dreamscape, custom descriptions, or "I'll decide later")
- Generate a fitting Colour Palette based on the world + art style
- **If "Surprise me":** Pick the best-fitting style for the world and present it with a colour palette for approval.
- **If "I'll decide later" (via Other):** Default to "Warm watercolour storybook" with a palette derived from the world colours. Mark as `auto-defaulted` in Setup Status. Easy to change later by updating the Global Style Lock in `art-direction.md`.

**Step 6 — Story Style** *(trimmed to 4 options)*
Ask: "How should the story feel when read aloud?"
- Offer as selectable options:
  1. Use the defaults (Recommended) — simple sentences, sound effects, repetition, warm and adventurous, 300–600 words per night
  2. Shorter and gentler — 150–300 words, calm tone, very simple vocabulary (great for younger children)
  3. Longer and more adventurous — 600–1000 words, more plot, more dialogue (for older children)
  4. Silly and absurd — lots of jokes, nonsense words, funny situations
  (automatic "Other" covers "I want to customise" or free-text preferences)

- If the parent wants to customise (via Other), offer selectable options in batched calls:
  Batch call 1 (3 questions):
  - Night length: Short (150–300 words), Standard (300–600), Long (600–1000) (Other for custom)
  - Tone: Warm and adventurous, Silly and absurd, Mysterious, Gentle and calm (Other for Educational, etc.)
  - Dialogue density: Light (~20%), Standard (~30–40%), Dialogue-heavy (~50%+) (Other for custom)

  Batch call 2 (1 question):
  - Always include (multiSelect): Sound effects, Counting/repetition, Cliffhangers, All of the above

- Update the **Story Settings** and **Story Style** sections with their choices
- **If deferred:** Use the defaults. Mark as `auto-defaulted` in Setup Status. Almost always fine — the defaults work well for most families.

**Step 7 — Populate Files**
After the conversation, populate all starter files with whatever information is available:

1. **story.md** — Add the story title (auto-generate a working title if the parent hasn't named the story yet — it can be changed later)
2. **background.md** — Fill in what's known. Use `[to be discovered]` placeholders for deferred details. Add a `## Deferred Details` section listing what still needs to be decided.
3. **log.md** — Add "Night 0 — Setup" entry summarising what was established AND what was deferred, plus "Ideas for Night 1" with must-happen and could-happen items
4. **art-direction.md** — Fill in what's available:
   - Global Style Lock (from art style choice, or default)
   - Colour Palette (generated from world + style, or default warm palette)
   - Character Sheet entries for characters with visual details (skip characters that are deferred)
   - Character Reference Prompts for characters ready to be illustrated
   - Global Negative Lock may need story-specific additions (e.g., height relationships between characters)
5. **CLAUDE.md** — Update the Story Settings section with the chosen language and story style. Update the Setup Status section marking each step as `complete`, `auto-defaulted`, `partial`, or `deferred`.

**Step 8 — Review Gate**
Summarise what's been decided and what's still open:
- List all characters with their visual descriptions (or note which are incomplete)
- Show the art style and colour palette
- Show the world description (or note it's a working draft)
- Show the story style choices
- **Clearly list any deferred items** and explain how they'll be resolved (through future notes or auto-generation)
- Confirm before generating images
- If many items are deferred, reassure the parent: "This is plenty to get started — the story will fill in the gaps!"

**Step 9 — Generate Reference Images**
Generate character reference images for characters that have enough visual detail:
```bash
python3 scripts/illustrate.py --overwrite-references
```
- Only generate references for characters with complete (or auto-generated) visual details
- Skip characters that are deferred or have only a name
- Review the reference images with the parent. Regenerate any that don't look right.
- If no characters have enough detail for references, skip this step entirely and note it in Setup Status

**Step 10 — Generate Cover Image**
After references are approved (or skipped), generate an initial cover image (`cover.png`):
- Add a cover scene prompt to **art-direction.md** under Scene Prompts using `file=cover.png`
- Feature the main character (if reference exists) and the world/setting established during setup
- Use ratio `1:1` and include the story title as hand-lettered text
- Generate it: `python3 scripts/illustrate.py --only cover.png`
- Review for approval. The cover can be regenerated later once the story is complete to include more characters and landmarks.
- **If the main character has no reference yet:** Defer the cover image. Mark as `deferred` in Setup Status. Generate it once the main character's visuals are established.

---

## Continue Setup

Setup doesn't have to happen all at once. When the parent returns to a story that has deferred setup items:

### Automatic Resolution
- When nightly notes introduce details that fill a deferred item (e.g., the parent describes what the main character is wearing), update the relevant files and mark the setup item as `complete` in Setup Status
- Follow the New Character Checklist when a deferred character gets their first visual description

### Prompted Resolution
- Before Night 1 (or any night where deferred items would affect the story), gently surface what's still open:
  > "Before we start tonight — we still don't have visuals for [character]. Want to describe them now, or shall I suggest something?"
- Don't block the story on deferred items. If the parent wants to keep going, auto-generate reasonable defaults and move on.
- Only ask about one deferred item per night to avoid making it feel like homework.

### Manual Resolution
- The parent can say "let's finish setting up" or "let's fill in the gaps" at any time to work through remaining deferred items
- Walk through only the incomplete steps (check Setup Status), skipping anything already resolved

### When Setup is Fully Complete
- When all Setup Status items are `complete` or `auto-defaulted`, remove the `## Deferred Details` section from `background.md` if it exists
- The Setup Status section remains as a record but no longer drives any behaviour

---

## Workflow Preamble
- Always read all files first to understand the story so far before making changes
- Use the language setting from Story Settings above for all text

## Nightly Workflow
When the parent shares a new night's content:
1. Normal input format is:
   - `"Here is Night X's notes; process them"` followed by bullet-point notes
2. **Check Setup Status** — Before processing notes, check for any deferred setup items. If the notes contain details that resolve a deferred item (e.g., a character description, a world detail), absorb them into the relevant files and mark the item as `complete` in Setup Status. If a deferred item would affect tonight's output (e.g., no art style set but scenes need illustrating), gently ask about that one item — or auto-generate a default and move on.
3. From the supplied notes, add the new story text to **story.md** following the Story Text Guidelines below. Fill in gaps to make the notes flow as a read-aloud narrative.
4. Anchor any new Night X illustrations in the right places in **story.md** using markdown image links.
5. Update **background.md** with any new characters, places, items, or world details. If this resolves any `[to be discovered]` placeholders, replace them with the real details.
6. Update **log.md** with a summary of the night and fresh ideas for next time (see Night Ideas Format below)
7. Update **art-direction.md** using the structured sections:
   - `## Global Style Lock`
   - `## Global Negative Lock`
   - `## Character Sheet`
   - `## Character Reference Prompts`
   - `## Scene Prompts`
8. When character visuals change, update the **Character Sheet** anchors first (`face_anchors`, `hair_anchors`, `clothing_anchors`, `accessory_anchors`, `must_not_change`)
9. For every new scene prompt, use metadata in the heading:
   - `file=...`, `ratio=...`, `cast=...`, `refs=...`, `shot=...`
   - See Scene Planning below for ratio and scene-count guidance
10. Run `python3 scripts/illustrate.py --dry-run` to validate prompt structure and lint CHARACTER_LOCKS
11. **Review gate:** Summarise all story text, background, and prompt changes for the parent. Confirm before generating images.
12. Generate images only for the new Night X files by using targeted `--only` flags (do not regenerate older nights by default):
    - Example: `python3 scripts/illustrate.py --only scene05.png --only scene06.png`
13. Default image generation model is Gemini 3 (`gemini-3-pro-image-preview`). The default can be changed in `.env` via `GEMINI_IMAGE_MODEL`, or per-run with `--model`.
14. Keep approved reference images stable by default (do not regenerate them every run).
15. When regenerating existing scene files, use scene-only overwrite so references stay fixed:
    - Example: `python3 scripts/illustrate.py --overwrite-scenes --only scene05.png`
16. Only regenerate reference images when a character is new or intentionally redesigned:
    - Use `--overwrite-references` (or `--overwrite` if both scenes and refs should be refreshed)
17. If this night introduces the first complete visual details for a previously deferred character, generate their reference image now: `python3 scripts/illustrate.py --overwrite-references --only [ref].png`
18. Confirm outputs are written:
    - New scene files in `images/`
    - Reference files in `images/references/`
    - Run logs in `images/.manifest.json` and `images/.qa.json`
19. If QA marks scenes as flagged, either regenerate those specific files with `--only` (and usually `--overwrite-scenes`) or refine prompt locks before marking the night as complete

## Story Complete
When the parent signals the story is finished (e.g., "the story is done", "that's the ending"):
1. Offer to regenerate the cover image as a **composite panorama** featuring key characters and landmarks from across the whole story
2. Update the cover scene prompt in **art-direction.md** to include:
   - All major characters in `cast` and `refs`
   - Key landmarks and locations from the story
   - The story title as hand-lettered text
3. Generate: `python3 scripts/illustrate.py --overwrite-scenes --only cover.png`
4. Review with the parent. Regenerate if needed.

## Story Style
<!-- Updated during setup — these are the defaults, adjust per parent's preferences -->
- Simple sentences, fun to read aloud
- Sound effects in italics (*DING!*, *SPLASH!*)
- Repetition and rhythm a child can join in with
- Warm, adventurous tone
- End each session's addition with a gentle cliffhanger or cosy moment

## Story Text Guidelines
Each night's addition should include most of these elements (adjust based on Story Style preferences above):

### Structure
1. **Opening beat** (1–2 paragraphs) — Gentle recap or continuation from where we left off
2. **Adventure / Action** (main body) — New discovery, challenge, or encounter
3. **Sensory moments** — At least 2 sound effects in italics (*SPLASH!*, *CRUNCH!*)
4. **Dialogue** — At least 3 exchanges between characters (keeps it engaging for read-aloud)
5. **Counting or repetition** — Something a child can join in with (three hops, seven bananas, etc.)
6. **Closing beat** (1–2 paragraphs) — Gentle cliffhanger OR cosy settling moment

### Pacing
- Target: 300–600 words per night
- Paragraphs: 2–4 sentences each
- Sentences: mostly under 20 words; occasional longer one for rhythm
- Vocabulary: simple words a young child knows; introduce at most one new fun word per night
- Dialogue density: roughly 30–40% of text should be spoken lines

## Scene Planning
- **1 scene** for short nights (under 300 words)
- **2–3 scenes** for standard nights (300–600 words)
- **4+ scenes** only for long nights (600+ words) with distinct visual beats
- Name scenes sequentially across the whole story: `scene01.png`, `scene02.png`, `scene03.png`, etc. (zero-padded, never resets)
- `cover.png` is reserved for the cover image and sits outside the scene numbering sequence
- **Ratio 1:1** (square) for: character-focused moments, close-ups, emotional beats
- **Ratio 16:9** (wide) for: landscape/environment shots, journey scenes, action with characters spread across space
- Each scene should capture a distinct story beat — do not illustrate the same moment twice

## New Character Checklist
When introducing a new character:

### Story Design
1. **Name** — Simple, memorable, easy to say aloud (1–2 syllables preferred)
2. **Personality** — 2–3 key traits
3. **Voice** — How do they speak? Catchphrases? Speech patterns? Add to Character Voices in **background.md**
4. **Relationship** — How do they relate to existing cast? Friend, helper, family?
5. **Introduction** — Introduce through action, not description. Show them doing something.

### Visual Design
6. **Colour harmony** — Pick clothing/accessory colours that complement the existing cast and Colour Palette in **art-direction.md**
7. Add to **background.md** (description, location, role)
8. Add Character Sheet entry in **art-direction.md** (all anchors: `age_stage`, `face_anchors`, `skin_tone_anchor`, `hair_colour_anchor`, `hair_texture_anchor`, `hair_anchors`, `clothing_anchors`, `accessory_anchors`, `body_anchors`, `default_expression`, `body_proportion_note`, `must_not_change`)
9. Add Character Reference Prompt in **art-direction.md** (with `id=`, `file=`, `ratio=`)

### Image Generation
10. Generate reference image: `python3 scripts/illustrate.py --overwrite-references --only [ref].png`
11. Review reference image before generating scenes
12. Add to Global Negative Lock if needed (e.g., "never make scary")

## Scene Prompt Template
Copy-paste template for new scene prompts:
```
### [Title] | file=[name].png | ratio=1:1 | cast=[ids] | refs=[ids] | shot=wide
SCENE_GOAL: [What this image shows]
COMPOSITION: [Layout, character positions]
ACTION: [What characters are doing]
ENVIRONMENT: [Setting details]
LIGHTING: [Mood and light]
CONTINUITY_NOTE: [Link to previous scene if applicable]
CHARACTER_LOCKS:
- [id]: [key visual anchors]
NEGATIVE_LOCKS:
- [scene-specific prohibitions]
```
Metadata fields: `file` (output filename), `ratio` (1:1 or 16:9), `cast` (character ids in scene), `refs` (reference images to use), `shot` (wide, medium, or close)

## Night Ideas Format
At the end of **log.md**, keep "Ideas for Night X+1" in two groups:
1. **Must-happen** (1–3 items) — Open plot threads that need resolution
2. **Could-happen** (3–5 items) — Optional fun ideas to choose from
