# Story Kit
Write an illustrated story with your child (_or anyone!_), one night at a time, assisted by an artificial friend.
Story Kit turns your nightly story notes into a read-aloud narrative (or whatever style you prefer) with _consistent_ images, all saved in markdown files you can keep forever — maybe even make books from them, like I did!

## Origins
Story Development Kit or SDK (_sorry, I couldn't help myself!_) was created to help me build a story with my daughter, but ended up being a tool to help keep track of all the things my daughter and I talked about while we made up stories at bedtime. This eventually evolved to include images to bring the story to life. Adding images into Story Kit introduced additional complexities due to inconsistent generated images from the current state of artificial image generation models — so Story Kit got an image generation QA tool! (_obviously!_)

---
## How it works
_Make up a story!_ — After setting up Story Kit, make up your story each night, in note form.
Provide as much or as little details as you like. It could be just a few bullet points each time. Story Kit then:
- Helps write your story, based on your preferences, filling in any gaps in the provided notes, where appropriate
- Keeps track of the story so far — world building, characters, important items, places and relationships
- Creates images for your story, with new reference images for each new character introduced
- The `illustrate` tool uses `art-direction.md` (created and maintained by Story Kit) to produce consistent images throughout your story
> **Note:** You do not need all the details in your nightly notes — the Story Kit workflow will make some assumptions for which you can tune later.


## What You Need

1. **A Child** — to imagine and write a story with! (or just be creative on your own!)
2. **An AI Friend** — runs the Story Kit workflow (many AI friends are available)
3. **A Gemini API key** — used for image generation (free from [Google AI Studio](https://aistudio.google.com/apikey))
4. **Python 3.10+** — for running the image generation (provides quality assurance to produce consistent imagery throughout)
5. **Notes** — something to make notes with while making up your story!
---
## Quick Start

### 1. Clone this repo

```bash
git clone https://github.com/pchatham/story-kit.git
cd story-kit
```

### 2. Your agentic friend
Story Kit was originally built with Claude Code, but you can use any preferred LLM.
Copy the contents of `CLAUDE.md` to your chosen LLM's instruction file (or just keep it as-is for Claude):

| LLM | Instruction File |
|-----------|-------------------|
| Claude Code | `CLAUDE.md` (already included) |
| ChatGPT Codex | `AGENTS.md` |
| GitHub Copilot | `.github/copilot-instructions.md` |
| Google Gemini | `GEMINI.md` |

> *These files are not included — create them by copying from `CLAUDE.md`.*

### 3. Set up your image generation API key
Story Kit uses Google's Gemini image generation API. No other image generation models have been tested.
1. Create `.env` or rename `.env.example`
2. Update `.env` with your key

```bash
cp .env.example .env
# Edit .env and paste your Gemini API key
```

### 4. Set up your story

Tell your agentic friend:

> _"Let's set up a new story!"_

You will be walked through an interactive setup conversation:
- What kind of world is your story set in?
- Who is the main character? (could be based on your child?)
- Who else is in the story? Friends, family, pets, magical creatures?
- What art style do you want? (Watercolour, crayon, pixel art...)
- How should the story feel? (Warm and adventurous, silly and absurd, gentle and calm...)
- What language variant? (British English, American English, etc.)

Once you've answered, Story Kit will populate all the files, generate character reference images, and create an initial cover image so you can see your story come to life before writing a single word.

> **Note:** Don't worry, you can change the reference images at any time, and you could also provide your own reference images, if you'd prefer!


<img src="example/story.gif" alt="Story Kit example story setup" width="600" />


## How a Typical Night Works

1. Sit down with your child and decide what happens next in the story
2. Jot down a few bullet points (or just tell what happened)
3. Share your notes with your assistant — a few bullet points is all you need
4. Your assistant turns them into story text, updates the world-building files, and creates image prompts
5. Review the text together, then Story Kit generates the illustrations
6. Read the new chapter at bedtime!
7. When your story is complete, tell your assistant _"The story is done!"_ — this triggers re-generation of the cover art for your final review

## Files

| File | What it is |
|------|-----------|
| `story.md` | The story itself  |
| `background.md` | World-building reference: settings, characters, special places|
| `log.md` | What happened each night and ideas for next time |
| `art-direction.md` | Structured image specs: style, character sheet, scene information|
| `CLAUDE.md` | The workflow engine — tells the assistant how to help you |
| `scripts/illustrate.py` | Image generator with Quality Assurance built in |

## Making It Your Own

This is your story. Feel free to:
- Change the art style in `art-direction.md`
- Adjust the story guidelines in `CLAUDE.md` (word count, tone, structure)
- Add your own sections to `background.md`
- Rename files if you prefer different names

The only file you shouldn't edit directly is `scripts/illustrate.py` — it reads from `art-direction.md` automatically.

## Image Generation

The `scripts/illustrate.py` script handles all illustration generation. See [scripts/README.md](scripts/README.md) for full usage details.

> **Note:** Manually running the `illustrate` tool is not necessary, but can be useful if you want to re-create references or specific images.

**Quick commands**
```bash
# Ask your assistant
"please change character X to look like Y and re-create the reference image for my review"

# Validate your prompts without generating anything
python3 scripts/illustrate.py --dry-run

# Generate only specific scenes
python3 scripts/illustrate.py --only scene05.png --only scene06.png

# Regenerate a character reference
python3 scripts/illustrate.py --overwrite-references --only a_character.png
```
---

## Example Story
Check out the _[example/](example/)_ folder to see a complete story, "_The Treetop Island_", and understand what the finished files could look like.
The example files were developed and tuned over about 8 nights with my daughter at bedtime and were turned into a printed book!

![Sample illustration from The Treetop Island](example/example_cover.png)

<p align="center">
  <a href="example/example_book.png">
    <img src="example/example_book.png" alt="Example printed book created with Story Kit" width="500" />
  </a>
  <br />
  <em>Example printed book (click to view full size)</em>
</p>

---

## Tips
I am far from an expert, but these few tips serve me well when using Story Kit with my child:

- **Let them choose names** — Characters named by your child feel more real to them
- **Ask "what happens next?"** — Let them drive the plot; you fill in the details
- **End with a cliffhanger** — "And behind the big rock, they saw... but that's a story for tomorrow night!"
- **Keep it short** — 5–10 bullets of notes can create quite the story!
- **Don't worry about perfection** — The magic is in making it together, and Story Kit can fill in the gaps for you

---

## Licence

This project is licensed under the [MIT Licence](LICENSE).
