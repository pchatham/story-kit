#!/usr/bin/env python3
"""Generate story illustrations from art-direction.md using Gemini."""

from __future__ import annotations

import argparse
import base64
import json
import os
import re
import sys
import time
import urllib.error
import urllib.parse
import urllib.request
from dataclasses import dataclass
from pathlib import Path

GEMINI_ENDPOINT = (
    "https://generativelanguage.googleapis.com/v1beta/models/"
    "{model}:generateContent"
)

H2_RE = re.compile(r"^##\s+(.+?)\s*$")
H3_RE = re.compile(r"^###\s+(.+?)\s*$")


@dataclass
class ReferencePrompt:
    title: str
    character_id: str
    filename: str
    ratio: str
    prompt: str


@dataclass
class ScenePrompt:
    title: str
    filename: str
    ratio: str
    cast: list[str]
    refs: list[str]
    shot: str
    prompt: str


@dataclass
class PromptDocument:
    global_style: str
    global_negative: str
    character_sheet: str
    character_ids: set[str]
    character_details: dict[str, dict[str, str]]
    references: list[ReferencePrompt]
    scenes: list[ScenePrompt]


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(
        description=(
            "Generate reference and scene images from art-direction.md into images/."
        )
    )
    parser.add_argument(
        "--prompt-file",
        default="art-direction.md",
        help="Path to the markdown prompt file.",
    )
    parser.add_argument(
        "--output-dir",
        default="images",
        help="Directory where generated scene PNG files are written.",
    )
    parser.add_argument(
        "--refs-dir",
        default="images/references",
        help="Directory where generated reference PNG files are written.",
    )
    parser.add_argument(
        "--model",
        default=os.environ.get("GEMINI_IMAGE_MODEL", "gemini-3-pro-image-preview"),
        help="Gemini model name used for image generation. Env: GEMINI_IMAGE_MODEL",
    )
    parser.add_argument(
        "--qa-model",
        default=os.environ.get("GEMINI_QA_MODEL", "gemini-2.5-flash"),
        help="Gemini model used for consistency QA. Env: GEMINI_QA_MODEL",
    )
    parser.add_argument(
        "--api-key-env",
        default="GEMINI_API_KEY",
        help="Environment variable that stores the Gemini API key.",
    )
    parser.add_argument(
        "--overwrite",
        action="store_true",
        help=(
            "Overwrite both scene and reference files that already exist. "
            "Equivalent to --overwrite-scenes --overwrite-references."
        ),
    )
    parser.add_argument(
        "--overwrite-scenes",
        action="store_true",
        help="Overwrite scene files that already exist.",
    )
    parser.add_argument(
        "--overwrite-references",
        action="store_true",
        help="Overwrite reference files that already exist.",
    )
    parser.add_argument(
        "--only",
        action="append",
        default=[],
        help="Generate only a specific scene filename, e.g. --only scene07.png.",
    )
    parser.add_argument(
        "--max-retries",
        type=int,
        default=2,
        help="Retry attempts after the initial scene generation on QA failure.",
    )
    parser.add_argument(
        "--min-qa-score",
        type=int,
        default=90,
        help="Minimum QA score (0-100) required to pass.",
    )
    parser.add_argument(
        "--skip-qa",
        action="store_true",
        help="Skip consistency QA checks.",
    )
    parser.add_argument(
        "--manifest-out",
        default="images/.manifest.json",
        help="Path for writing generation manifest JSON.",
    )
    parser.add_argument(
        "--qa-out",
        default="images/.qa.json",
        help="Path for writing QA report JSON.",
    )
    parser.add_argument(
        "--sleep-seconds",
        type=float,
        default=1.0,
        help="Delay between API requests to reduce rate limit pressure.",
    )
    parser.add_argument(
        "--timeout-seconds",
        type=float,
        default=180.0,
        help="HTTP timeout per request.",
    )
    parser.add_argument(
        "--dry-run",
        action="store_true",
        help="Print parsed metadata without calling Gemini.",
    )
    parser.add_argument(
        "--validate-story",
        action="store_true",
        help="Validate cross-file consistency (story file, prompts, and disk images).",
    )
    parser.add_argument(
        "--story-file",
        default="story.md",
        help="Path to the story markdown file (used by --validate-story).",
    )
    parser.add_argument(
        "--background-file",
        default="background.md",
        help="Path to the background markdown file (used by --validate-story).",
    )
    return parser.parse_args()


def load_dotenv(dotenv_path: Path) -> None:
    if not dotenv_path.exists():
        return
    for raw_line in dotenv_path.read_text(encoding="utf-8").splitlines():
        line = raw_line.strip()
        if not line or line.startswith("#") or "=" not in line:
            continue
        key, value = line.split("=", 1)
        key = key.strip()
        value = value.strip().strip("'\"")
        os.environ.setdefault(key, value)


def clean_block(lines: list[str]) -> str:
    cleaned: list[str] = []
    for raw in lines:
        line = raw.rstrip()
        if line.strip() == "---":
            continue
        line = re.sub(r"^\s*>\s?", "", line)
        cleaned.append(line)

    while cleaned and not cleaned[0].strip():
        cleaned.pop(0)
    while cleaned and not cleaned[-1].strip():
        cleaned.pop()

    return "\n".join(cleaned).strip()


def split_h2_sections(lines: list[str]) -> dict[str, list[str]]:
    sections: dict[str, list[str]] = {}
    current_section: str | None = None
    current_lines: list[str] = []

    for line in lines:
        h2_match = H2_RE.match(line)
        if h2_match:
            if current_section is not None:
                sections[current_section] = current_lines
            current_section = h2_match.group(1).strip().lower()
            current_lines = []
            continue

        if current_section is not None:
            current_lines.append(line)

    if current_section is not None:
        sections[current_section] = current_lines

    return sections


def parse_h3_entries(lines: list[str]) -> list[tuple[str, str]]:
    entries: list[tuple[str, str]] = []
    current_heading: str | None = None
    current_lines: list[str] = []

    for line in lines:
        h3_match = H3_RE.match(line)
        if h3_match:
            if current_heading is not None:
                entries.append((current_heading, clean_block(current_lines)))
            current_heading = h3_match.group(1).strip()
            current_lines = []
            continue

        if current_heading is not None:
            current_lines.append(line)

    if current_heading is not None:
        entries.append((current_heading, clean_block(current_lines)))

    return entries


def parse_metadata_heading(raw_heading: str) -> tuple[str, dict[str, str]]:
    parts = [part.strip() for part in raw_heading.split("|")]
    title = parts[0]
    metadata: dict[str, str] = {}

    for token in parts[1:]:
        if not token:
            continue
        if "=" not in token:
            raise ValueError(
                f"Metadata token must be key=value in heading: {raw_heading}"
            )
        key, value = token.split("=", 1)
        key = key.strip().lower()
        value = value.strip()
        if not key or not value:
            raise ValueError(f"Invalid metadata token in heading: {raw_heading}")
        if key in metadata:
            raise ValueError(f"Duplicate metadata key '{key}' in heading: {raw_heading}")
        metadata[key] = value

    return title, metadata


def parse_csv(value: str) -> list[str]:
    return [part.strip() for part in value.split(",") if part.strip()]


def parse_character_ids(character_sheet_lines: list[str]) -> set[str]:
    ids: set[str] = set()
    for line in character_sheet_lines:
        h3_match = H3_RE.match(line)
        if not h3_match:
            continue
        character_id = h3_match.group(1).strip().lower()
        if not re.fullmatch(r"[a-z0-9_]+", character_id):
            raise ValueError(
                f"Character Sheet heading must be a simple id. Got: {character_id}"
            )
        ids.add(character_id)

    return ids


def parse_character_sheet_details(
    character_sheet_lines: list[str],
) -> dict[str, dict[str, str]]:
    details: dict[str, dict[str, str]] = {}
    for heading, body in parse_h3_entries(character_sheet_lines):
        character_id = heading.strip().lower()
        if not character_id:
            continue

        attrs: dict[str, str] = {}
        for line in body.splitlines():
            match = re.match(r"^\s*-\s*([a-z0-9_]+)\s*:\s*(.+?)\s*$", line, re.I)
            if not match:
                continue
            key = match.group(1).strip().lower()
            value = match.group(2).strip()
            if key and value:
                attrs[key] = value

        details[character_id] = attrs

    return details


def parse_prompt_document(prompt_file: Path) -> PromptDocument:
    lines = prompt_file.read_text(encoding="utf-8").splitlines()
    sections = split_h2_sections(lines)

    required_sections = {
        "global style lock",
        "global negative lock",
        "character sheet",
        "character reference prompts",
        "scene prompts",
    }
    missing_sections = sorted(required_sections - set(sections))
    if missing_sections:
        raise ValueError(f"Missing required section(s): {', '.join(missing_sections)}")

    global_style = clean_block(sections["global style lock"])
    global_negative = clean_block(sections["global negative lock"])
    character_sheet = clean_block(sections["character sheet"])
    character_ids = parse_character_ids(sections["character sheet"])
    character_details = parse_character_sheet_details(sections["character sheet"])

    references: list[ReferencePrompt] = []
    seen_ref_ids: set[str] = set()
    seen_ref_files: set[str] = set()
    for heading, body in parse_h3_entries(sections["character reference prompts"]):
        title, metadata = parse_metadata_heading(heading)
        character_id = metadata.get("id", "").strip().lower()
        if not character_id:
            raise ValueError(f"Reference heading missing id metadata: {heading}")
        if character_id not in character_ids:
            raise ValueError(
                f"Reference id '{character_id}' is not defined in Character Sheet."
            )
        filename = metadata.get("file", f"{character_id}.png").strip()
        ratio = metadata.get("ratio", "1:1").strip()

        if character_id in seen_ref_ids:
            raise ValueError(f"Duplicate reference id: {character_id}")
        if filename in seen_ref_files:
            raise ValueError(f"Duplicate reference filename: {filename}")

        seen_ref_ids.add(character_id)
        seen_ref_files.add(filename)
        references.append(
            ReferencePrompt(
                title=title,
                character_id=character_id,
                filename=filename,
                ratio=ratio,
                prompt=body,
            )
        )

    scenes: list[ScenePrompt] = []
    seen_scene_files: set[str] = set()
    for heading, body in parse_h3_entries(sections["scene prompts"]):
        title, metadata = parse_metadata_heading(heading)

        required_meta = ["file", "ratio", "cast", "refs", "shot"]
        missing_meta = [key for key in required_meta if key not in metadata]
        if missing_meta:
            raise ValueError(
                f"Scene heading missing metadata {missing_meta}: {heading}"
            )

        filename = metadata["file"].strip()
        if filename in seen_scene_files:
            raise ValueError(f"Duplicate scene filename: {filename}")
        seen_scene_files.add(filename)

        cast = parse_csv(metadata["cast"])
        refs = parse_csv(metadata["refs"])
        if not cast:
            raise ValueError(f"Scene cast cannot be empty: {heading}")
        if not refs:
            raise ValueError(f"Scene refs cannot be empty: {heading}")

        unknown_cast = sorted(set(cast) - character_ids)
        if unknown_cast:
            raise ValueError(
                f"Scene cast contains undefined character id(s) {unknown_cast}: {heading}"
            )

        unknown_refs = sorted(set(refs) - seen_ref_ids)
        if unknown_refs:
            raise ValueError(
                f"Scene refs contain undefined reference id(s) {unknown_refs}: {heading}"
            )

        scenes.append(
            ScenePrompt(
                title=title,
                filename=filename,
                ratio=metadata["ratio"].strip(),
                cast=cast,
                refs=refs,
                shot=metadata["shot"].strip().lower(),
                prompt=body,
            )
        )

    return PromptDocument(
        global_style=global_style,
        global_negative=global_negative,
        character_sheet=character_sheet,
        character_ids=character_ids,
        character_details=character_details,
        references=references,
        scenes=scenes,
    )


def to_inline_data_part(image_bytes: bytes, mime_type: str = "image/png") -> dict:
    return {
        "inlineData": {
            "mimeType": mime_type,
            "data": base64.b64encode(image_bytes).decode("ascii"),
        }
    }


def call_gemini(
    *,
    api_key: str,
    model: str,
    parts: list[dict],
    timeout_seconds: float,
    response_modalities: list[str] | None = None,
    generation_config: dict | None = None,
) -> dict:
    endpoint = GEMINI_ENDPOINT.format(model=urllib.parse.quote(model, safe=""))
    payload: dict = {
        "contents": [{"parts": parts}],
    }
    final_generation_config: dict = dict(generation_config or {})
    if response_modalities is not None:
        final_generation_config["responseModalities"] = response_modalities
    if final_generation_config:
        payload["generationConfig"] = final_generation_config

    request_body = json.dumps(payload).encode("utf-8")
    req = urllib.request.Request(
        endpoint,
        data=request_body,
        headers={
            "Content-Type": "application/json",
            "x-goog-api-key": api_key,
        },
        method="POST",
    )

    try:
        with urllib.request.urlopen(req, timeout=timeout_seconds) as resp:
            raw = resp.read().decode("utf-8")
    except urllib.error.HTTPError as exc:
        detail = exc.read().decode("utf-8", errors="replace")
        raise RuntimeError(f"Gemini API returned HTTP {exc.code}: {detail}") from exc
    except urllib.error.URLError as exc:
        raise RuntimeError(f"Network error while calling Gemini: {exc}") from exc

    return json.loads(raw)


def extract_image_bytes(response: dict) -> bytes:
    candidates = response.get("candidates") or []
    for candidate in candidates:
        content = candidate.get("content") or {}
        parts = content.get("parts") or []
        for part in parts:
            inline = part.get("inlineData") or part.get("inline_data")
            if not inline:
                continue
            b64_data = inline.get("data")
            if b64_data:
                return base64.b64decode(b64_data)

    text_parts: list[str] = []
    for candidate in candidates:
        content = candidate.get("content") or {}
        parts = content.get("parts") or []
        for part in parts:
            text = part.get("text")
            if text:
                text_parts.append(text.strip())

    extra = f" Response text: {' | '.join(text_parts)}" if text_parts else ""
    raise RuntimeError(f"Gemini did not return image data.{extra}")


def extract_text(response: dict) -> str:
    text_parts: list[str] = []
    for candidate in response.get("candidates") or []:
        content = candidate.get("content") or {}
        for part in content.get("parts") or []:
            text = part.get("text")
            if text:
                text_parts.append(text)

    if not text_parts:
        raise RuntimeError("Gemini did not return text output.")

    return "\n".join(text_parts).strip()


def lint_character_locks(doc: PromptDocument) -> list[str]:
    """Check that each scene's CHARACTER_LOCKS mention key sheet anchors."""
    warnings: list[str] = []
    critical_keys = ["clothing_anchors", "accessory_anchors", "must_not_change"]

    # Collect all known character IDs for cross-reference checks
    all_char_ids = set(doc.character_details.keys())

    for scene in doc.scenes:
        # Extract the CHARACTER_LOCKS block from the scene prompt
        locks_text = ""
        in_locks = False
        for line in scene.prompt.splitlines():
            stripped = line.strip()
            if stripped.upper().startswith("CHARACTER_LOCKS"):
                in_locks = True
                continue
            if in_locks:
                if stripped.upper().endswith("_LOCKS:") or stripped.upper().endswith("_REQUIREMENTS:") or stripped.upper().endswith("_NOTE:"):
                    break
                locks_text += " " + stripped.lower()

        if not locks_text.strip():
            warnings.append(f"{scene.filename}: no CHARACTER_LOCKS block found")
            continue

        for char_id in scene.cast:
            attrs = doc.character_details.get(char_id, {})
            if not attrs:
                continue

            for key in critical_keys:
                value = attrs.get(key, "").strip().lower()
                if not value or value == "none":
                    continue

                # Check each comma-separated anchor term
                anchor_terms = [t.strip() for t in value.split(",") if t.strip()]
                for term in anchor_terms:
                    # Extract the key noun phrases to check for
                    # e.g. "bright yellow sundress" -> check "yellow sundress"
                    check_words = [w for w in term.split() if len(w) > 3]
                    if not check_words:
                        continue
                    # Check if at least the key words appear in the locks text
                    found = any(word in locks_text for word in check_words)
                    if not found:
                        warnings.append(
                            f"{scene.filename}: {char_id} — "
                            f"sheet {key} says '{term}' but CHARACTER_LOCKS may be missing it"
                        )

            # body_proportion_note: only warn when the note references another
            # character who is also in this scene's cast (the actual drift risk).
            proportion_note = attrs.get("body_proportion_note", "").strip().lower()
            if proportion_note:
                other_cast = set(scene.cast) - {char_id}
                # Check if the note mentions any other character in the scene
                referenced_peers = [
                    peer for peer in other_cast
                    if peer.replace("_", " ") in proportion_note
                    or peer in proportion_note
                ]
                if referenced_peers:
                    check_words = [w for w in proportion_note.split() if len(w) > 3]
                    found = any(word in locks_text for word in check_words)
                    if not found:
                        warnings.append(
                            f"{scene.filename}: {char_id} — "
                            f"sheet body_proportion_note says '{proportion_note}' "
                            f"but CHARACTER_LOCKS may be missing it "
                            f"(shares scene with {', '.join(referenced_peers)})"
                        )

    return warnings


def build_reference_prompt(doc: PromptDocument, ref: ReferencePrompt) -> str:
    return "\n\n".join(
        [
            "STYLE LOCK:\n" + doc.global_style,
            "NEGATIVE LOCK:\n" + doc.global_negative,
            "CHARACTER SHEET:\n" + doc.character_sheet,
            "REFERENCE SPEC:\n" + ref.prompt,
            (
                "INSTRUCTIONS:\n"
                f"Generate one canonical reference image for character id '{ref.character_id}'.\n"
                "Include only this character, full body visible where possible.\n"
                f"Target aspect ratio {ref.ratio}."
            ),
        ]
    )


def build_cast_identity_lock(doc: PromptDocument, scene: ScenePrompt) -> str:
    lock_lines: list[str] = ["NON-NEGOTIABLE CAST IDENTITY LOCKS:"]
    preferred_keys = [
        "age_stage",
        "skin_tone_anchor",
        "face_anchors",
        "hair_colour_anchor",
        "hair_texture_anchor",
        "hair_anchors",
        "clothing_anchors",
        "accessory_anchors",
        "must_not_change",
    ]

    for character_id in scene.cast:
        attrs = doc.character_details.get(character_id, {})
        if not attrs:
            lock_lines.append(f"- {character_id}: keep character identity exactly consistent.")
            continue

        parts: list[str] = []
        for key in preferred_keys:
            value = attrs.get(key, "").strip()
            if not value or value.lower() == "none":
                continue
            parts.append(f"{key.replace('_', ' ')} = {value}")

        if parts:
            lock_lines.append(f"- {character_id}: " + "; ".join(parts))
        else:
            lock_lines.append(f"- {character_id}: keep character identity exactly consistent.")

    lock_lines.append(
        "Hard rule: no skin tone drift, no hair colour drift, and no hair texture drift."
    )
    return "\n".join(lock_lines)


def build_sheet_supplement_locks(doc: PromptDocument, scene: ScenePrompt) -> str:
    """Auto-generate a supplementary CHARACTER_LOCKS block from Character Sheet entries.

    This supplements the hand-written CHARACTER_LOCKS in each scene prompt so
    that critical visual anchors are never accidentally omitted.
    """
    lock_lines: list[str] = [
        "SUPPLEMENTARY CHARACTER_LOCKS (auto-generated from Character Sheet — always apply):"
    ]
    visual_keys = [
        "clothing_anchors",
        "accessory_anchors",
        "skin_tone_anchor",
        "hair_colour_anchor",
        "hair_texture_anchor",
        "body_proportion_note",
    ]

    for character_id in scene.cast:
        attrs = doc.character_details.get(character_id, {})
        if not attrs:
            continue
        parts: list[str] = []
        for key in visual_keys:
            value = attrs.get(key, "").strip()
            if not value or value.lower() == "none":
                continue
            parts.append(value)
        if parts:
            lock_lines.append(f"- {character_id}: {'; '.join(parts)}")

    return "\n".join(lock_lines)


def build_retry_feedback_block(retry_feedback: list[str] | None) -> str | None:
    if not retry_feedback:
        return None

    cleaned = [issue.strip() for issue in retry_feedback if issue and issue.strip()]
    if not cleaned:
        return None

    lines = ["RETRY FIXES FROM PREVIOUS ATTEMPT:"]
    for issue in cleaned[:6]:
        lines.append(f"- {issue}")
    lines.append("Fix every issue above while preserving the same story moment and composition.")
    return "\n".join(lines)


def build_scene_prompt(
    doc: PromptDocument,
    scene: ScenePrompt,
    retry_feedback: list[str] | None = None,
) -> str:
    retry_block = build_retry_feedback_block(retry_feedback)
    sections = [
        "STYLE LOCK:\n" + doc.global_style,
        "NEGATIVE LOCK:\n" + doc.global_negative,
        "CHARACTER SHEET:\n" + doc.character_sheet,
        build_cast_identity_lock(doc, scene),
        build_sheet_supplement_locks(doc, scene),
        "SCENE SPEC:\n" + scene.prompt,
        (
            "SCENE METADATA:\n"
            f"file={scene.filename}\n"
            f"ratio={scene.ratio}\n"
            f"cast={', '.join(scene.cast)}\n"
            f"refs={', '.join(scene.refs)}\n"
            f"shot={scene.shot}"
        ),
        (
            "INSTRUCTIONS:\n"
            "Use the supplied reference images to keep identity consistent.\n"
            "Match clothing, facial features, skin tone, hair colour, and hair texture exactly.\n"
            "Do not introduce unlisted main characters."
        ),
    ]
    if retry_block:
        sections.append(retry_block)

    return "\n\n".join(
        sections
    )


def generate_image(
    *,
    api_key: str,
    model: str,
    prompt: str,
    reference_images: list[bytes],
    aspect_ratio: str | None,
    timeout_seconds: float,
) -> bytes:
    parts: list[dict] = [{"text": prompt}]
    parts.extend(to_inline_data_part(img) for img in reference_images)

    response = call_gemini(
        api_key=api_key,
        model=model,
        parts=parts,
        timeout_seconds=timeout_seconds,
        response_modalities=["IMAGE"],
        generation_config=(
            {"imageConfig": {"aspectRatio": aspect_ratio}}
            if aspect_ratio
            else None
        ),
    )
    return extract_image_bytes(response)


def strip_code_fence(text: str) -> str:
    cleaned = text.strip()
    if cleaned.startswith("```"):
        cleaned = re.sub(r"^```[a-zA-Z0-9_\-]*\n", "", cleaned)
        cleaned = re.sub(r"\n```$", "", cleaned)
    return cleaned.strip()


def parse_qa_response(text: str, min_score: int) -> dict:
    cleaned = strip_code_fence(text)

    data: dict | None = None
    try:
        candidate = json.loads(cleaned)
        if isinstance(candidate, dict):
            data = candidate
    except json.JSONDecodeError:
        data = None

    if data is None:
        pass_match = re.search(r"\b(pass|approved)\b\s*[:=]\s*(true|false)", cleaned, re.I)
        score_match = re.search(r"\bscore\b\s*[:=]\s*(\d{1,3})", cleaned, re.I)
        issues = [line.strip("- ").strip() for line in cleaned.splitlines() if line.strip()]
        data = {
            "pass": pass_match and pass_match.group(2).lower() == "true",
            "score": int(score_match.group(1)) if score_match else 0,
            "issues": issues[:6],
        }

    raw_pass = bool(data.get("pass", False))
    raw_score = int(data.get("score", 0))

    issues_value = data.get("issues", [])
    if isinstance(issues_value, list):
        issues = [str(item).strip() for item in issues_value if str(item).strip()]
    else:
        issues = [str(issues_value).strip()] if str(issues_value).strip() else []

    # Extract sub-scores if present; recalculate effective score as minimum
    sub_scores: dict[str, int] | None = None
    raw_sub = data.get("sub_scores")
    if isinstance(raw_sub, dict):
        sub_scores = {}
        for key, val in raw_sub.items():
            try:
                sub_scores[str(key)] = int(val)
            except (ValueError, TypeError):
                continue
        if sub_scores:
            raw_score = min(sub_scores.values())

    qa_pass = raw_pass and raw_score >= min_score
    result: dict = {
        "pass": qa_pass,
        "raw_pass": raw_pass,
        "score": raw_score,
        "issues": issues,
        "raw_response": cleaned,
    }
    if sub_scores:
        result["sub_scores"] = sub_scores
    return result


def run_consistency_qa(
    *,
    api_key: str,
    qa_model: str,
    scene: ScenePrompt,
    doc: PromptDocument,
    image_bytes: bytes,
    reference_images: list[bytes] | None = None,
    min_score: int,
    timeout_seconds: float,
) -> dict:
    ref_instruction = (
        "Compare the scene image against the supplied character reference images. "
        "Check that skin tone, hair colour, hair texture, clothing, and accessories "
        "match the references exactly."
        if reference_images
        else ""
    )
    qa_prompt = "\n\n".join(
        [
            "You are validating character consistency for a children's storybook illustration.",
            (
                "Check whether cast identity, skin tone, hair colour, hair texture, "
                "clothing anchors, and scene constraints are consistent."
            ),
            ref_instruction,
            (
                'Return strict JSON only:\n'
                '{"pass": bool, "score": int, '
                '"sub_scores": {"skin_tone": int, "hair": int, "clothing": int, '
                '"accessories": int, "composition": int, "style_match": int}, '
                '"issues": [string]}.\n'
                'Each sub_score is 0-100.  The overall "score" should be the minimum '
                'of all sub_scores.'
            ),
            f"Minimum pass score: {min_score}",
            "CHARACTER SHEET:\n" + doc.character_sheet,
            (
                "SCENE METADATA:\n"
                f"title={scene.title}\n"
                f"cast={', '.join(scene.cast)}\n"
                f"refs={', '.join(scene.refs)}\n"
                f"ratio={scene.ratio}\n"
                f"shot={scene.shot}"
            ),
            "SCENE SPEC:\n" + scene.prompt,
            (
                "Scoring guidance:\n"
                "- 90-100: excellent identity consistency\n"
                "- 80-89: acceptable with minor issues\n"
                "- below 80: fail\n"
                "Any skin-tone or hair-colour/type drift should score below 80."
            ),
        ]
    )

    parts: list[dict] = [{"text": qa_prompt}]
    if reference_images:
        for ref_img in reference_images:
            parts.append(to_inline_data_part(ref_img))
    parts.append(to_inline_data_part(image_bytes))

    response = call_gemini(
        api_key=api_key,
        model=qa_model,
        parts=parts,
        timeout_seconds=timeout_seconds,
        response_modalities=None,
    )
    text = extract_text(response)
    return parse_qa_response(text, min_score=min_score)


def write_json(path: Path, payload: dict) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(payload, indent=2), encoding="utf-8")


def validate_story(
    doc: PromptDocument,
    story_file: Path,
    background_file: Path,
    output_dir: Path,
) -> list[str]:
    """Cross-validate story text, art-direction, and files on disk."""
    warnings: list[str] = []

    # 1. Check story image references exist on disk
    if story_file.exists():
        story_text = story_file.read_text(encoding="utf-8")
        image_refs = re.findall(r"!\[.*?\]\(([^)]+\.png)\)", story_text)
        for img_path in image_refs:
            full_path = story_file.parent / img_path
            if not full_path.exists():
                warnings.append(f"Story references missing image: {img_path}")

        # 2. Check every scene prompt has a matching embed in the story
        for scene in doc.scenes:
            expected_pattern = f"images/{scene.filename}"
            if expected_pattern not in story_text:
                warnings.append(
                    f"Scene prompt '{scene.filename}' has no matching "
                    f"![...](images/{scene.filename}) in {story_file.name}"
                )

        # 3. Check character IDs appear in the story text (case-insensitive)
        story_lower = story_text.lower()
        for char_id in sorted(doc.character_ids):
            # Convert ID to likely story name (e.g., bella_mom -> "bella" is covered,
            # but also check the full ID with underscores replaced)
            search_name = char_id.replace("_", " ")
            # For compound IDs like "bella_mom", also check the base name
            base_name = char_id.split("_")[0]
            if search_name not in story_lower and base_name not in story_lower:
                warnings.append(
                    f"Character '{char_id}' in Character Sheet but name not found in {story_file.name}"
                )
    else:
        warnings.append(f"Story file not found: {story_file}")

    # 4. Check background.md characters have Character Sheet entries
    #    Only scan character-bearing sections (not places or items)
    if background_file.exists():
        bg_text = background_file.read_text(encoding="utf-8")
        bg_sections = split_h2_sections(bg_text.splitlines())

        character_sections = []
        for section_name in ("animals", "the families", "characters"):
            if section_name in bg_sections:
                character_sections.extend(bg_sections[section_name])

        if character_sections:
            character_text = "\n".join(character_sections)

            # Only match list-item bold entries (- **Name** — ...)
            # This naturally filters out group headings like **The Willows**
            bg_names = re.findall(
                r"^-\s+\*\*([A-Z][a-zA-Z' ]+?)\*\*",
                character_text,
                re.MULTILINE,
            )

            # Normalise Character Sheet IDs for matching
            sheet_names_lower = {cid.replace("_", " ") for cid in doc.character_ids}
            for cid in doc.character_ids:
                sheet_names_lower.add(cid.split("_")[0])

            # Universal family roles — reusable across any story
            family_roles = {
                "mom", "mum", "dad", "mother", "father",
                "grandma", "grandpa", "nana", "papa", "gran", "granny",
                "uncle", "aunt", "auntie", "cousin",
            }

            for name in bg_names:
                name_lower = name.lower().strip()
                if name_lower in family_roles:
                    continue
                match_name = re.sub(r"^the\s+", "", name_lower)
                found = any(
                    sheet_name in match_name or match_name in sheet_name
                    for sheet_name in sheet_names_lower
                )
                if not found:
                    warnings.append(
                        f"Background entry '{name}' has no matching Character Sheet entry"
                    )

    return warnings


def main() -> int:
    load_dotenv(Path(".env"))
    args = parse_args()

    prompt_file = Path(args.prompt_file)
    if not prompt_file.exists():
        raise SystemExit(f"Prompt file not found: {prompt_file}")

    doc = parse_prompt_document(prompt_file)

    overwrite_scenes = args.overwrite or args.overwrite_scenes
    overwrite_references = args.overwrite or args.overwrite_references

    only_filenames = {name.strip() for name in args.only if name.strip()}
    scenes = doc.scenes
    if only_filenames:
        scenes = [scene for scene in scenes if scene.filename in only_filenames]
        if not scenes and not overwrite_references:
            raise SystemExit("No scene prompts matched the filenames passed via --only.")

    refs_dir = Path(args.refs_dir)
    if overwrite_references and not only_filenames:
        # When explicitly regenerating references without --only, include all defined refs
        references = list(doc.references)
    else:
        required_ref_ids = {ref_id for scene in scenes for ref_id in scene.refs}
        # Always include references that are missing on disk, even if no scene uses them yet
        for ref in doc.references:
            if not (refs_dir / ref.filename).exists():
                required_ref_ids.add(ref.character_id)
        # When --only targets reference filenames directly, include those refs too
        if only_filenames and overwrite_references:
            for ref in doc.references:
                if ref.filename in only_filenames:
                    required_ref_ids.add(ref.character_id)
        references = [ref for ref in doc.references if ref.character_id in required_ref_ids]

    output_dir = Path(args.output_dir)
    output_dir.mkdir(parents=True, exist_ok=True)
    refs_dir.mkdir(parents=True, exist_ok=True)

    print(f"Parsed {len(references)} reference prompt(s) and {len(scenes)} scene prompt(s).")
    for ref in references:
        print(f"- ref {ref.character_id} -> {refs_dir / ref.filename} ({ref.ratio})")
    for scene in scenes:
        print(f"- scene {scene.filename} ({scene.ratio}) cast={','.join(scene.cast)}")

    manifest: dict = {
        "prompt_file": str(prompt_file),
        "model": args.model,
        "qa_model": args.qa_model,
        "references": [],
        "scenes": [],
    }
    qa_report: dict = {
        "prompt_file": str(prompt_file),
        "qa_model": args.qa_model,
        "min_qa_score": args.min_qa_score,
        "skip_qa": args.skip_qa,
        "results": [],
    }

    if args.dry_run:
        # Lint CHARACTER_LOCKS against Character Sheet
        lint_warnings = lint_character_locks(doc)
        if lint_warnings:
            print(f"\nCHARACTER_LOCKS lint: {len(lint_warnings)} warning(s):")
            for warning in lint_warnings:
                print(f"  ⚠ {warning}")
        else:
            print("\nCHARACTER_LOCKS lint: all scenes pass.")

        # Check for missing reference image files on disk
        missing_ref_files: list[str] = []
        for ref in doc.references:
            ref_path = refs_dir / ref.filename
            if not ref_path.exists():
                missing_ref_files.append(f"{ref.character_id} ({ref_path})")
        if missing_ref_files:
            print(f"\nMissing reference images: {len(missing_ref_files)}")
            for entry in missing_ref_files:
                print(f"  ⚠ {entry}")
        else:
            print(f"\nAll {len(doc.references)} reference images present on disk.")

        # Cross-file validation (also runs with --validate-story)
        story_warnings = validate_story(
            doc,
            Path(args.story_file),
            Path(args.background_file),
            output_dir,
        )
        if story_warnings:
            print(f"\nCross-file validation: {len(story_warnings)} warning(s):")
            for warning in story_warnings:
                print(f"  \u26a0 {warning}")
        else:
            print("\nCross-file validation: all checks pass.")

        print("\nDry run complete. No API calls were made.")
        return 0

    if args.validate_story:
        story_warnings = validate_story(
            doc,
            Path(args.story_file),
            Path(args.background_file),
            output_dir,
        )
        if story_warnings:
            print(f"Cross-file validation: {len(story_warnings)} warning(s):")
            for warning in story_warnings:
                print(f"  \u26a0 {warning}")
            return 1
        print("Cross-file validation: all checks pass.")
        return 0

    api_key = os.getenv(args.api_key_env, "").strip()
    if not api_key:
        raise SystemExit(
            f"Missing API key in ${args.api_key_env}. "
            "Set it in your shell or create a .env file."
        )

    hard_failures = 0
    flagged_scenes = 0
    refs_generated = 0
    refs_skipped = 0
    refs_failed = 0
    scenes_passed = 0
    scenes_skipped = 0
    scenes_failed = 0

    ref_paths: dict[str, Path] = {}
    for index, ref in enumerate(references, start=1):
        destination = refs_dir / ref.filename
        ref_paths[ref.character_id] = destination
        ref_record = {
            "id": ref.character_id,
            "file": str(destination),
            "status": "",
        }

        if destination.exists() and not overwrite_references:
            ref_record["status"] = "skipped_exists"
            manifest["references"].append(ref_record)
            refs_skipped += 1
            print(f"[ref {index}/{len(references)}] Skipping existing file: {destination}")
            continue

        print(f"[ref {index}/{len(references)}] Generating {destination} ...")
        try:
            image_bytes = generate_image(
                api_key=api_key,
                model=args.model,
                prompt=build_reference_prompt(doc, ref),
                reference_images=[],
                aspect_ratio=ref.ratio,
                timeout_seconds=args.timeout_seconds,
            )
            destination.write_bytes(image_bytes)
            ref_record["status"] = "generated"
            refs_generated += 1
            print(f"[ref {index}/{len(references)}] Wrote {destination}")
        except Exception as exc:  # noqa: BLE001
            ref_record["status"] = "failed"
            ref_record["error"] = str(exc)
            hard_failures += 1
            refs_failed += 1
            print(
                f"[ref {index}/{len(references)}] Failed to generate {destination}: {exc}",
                file=sys.stderr,
            )

        manifest["references"].append(ref_record)
        if index < len(references) and args.sleep_seconds > 0:
            time.sleep(args.sleep_seconds)

    max_attempts = max(1, args.max_retries + 1)

    for index, scene in enumerate(scenes, start=1):
        destination = output_dir / scene.filename
        scene_record = {
            "title": scene.title,
            "file": str(destination),
            "status": "",
            "attempts": [],
        }

        if destination.exists() and not overwrite_scenes:
            scene_record["status"] = "skipped_exists"
            manifest["scenes"].append(scene_record)
            scenes_skipped += 1
            print(f"[scene {index}/{len(scenes)}] Skipping existing file: {destination}")
            continue

        reference_images: list[bytes] = []
        missing_refs: list[str] = []
        for ref_id in scene.refs:
            ref_path = ref_paths.get(ref_id)
            if not ref_path or not ref_path.exists():
                missing_refs.append(ref_id)
                continue
            reference_images.append(ref_path.read_bytes())

        if missing_refs:
            hard_failures += 1
            scenes_failed += 1
            scene_record["status"] = "failed_missing_refs"
            scene_record["missing_refs"] = missing_refs
            manifest["scenes"].append(scene_record)
            print(
                f"[scene {index}/{len(scenes)}] Missing references for {destination}: "
                + ", ".join(missing_refs),
                file=sys.stderr,
            )
            continue

        print(f"[scene {index}/{len(scenes)}] Generating {destination} ...")
        final_image_bytes: bytes | None = None
        scene_passed = False
        retry_issues: list[str] = []

        for attempt in range(1, max_attempts + 1):
            attempt_record = {"attempt": attempt}
            try:
                image_bytes = generate_image(
                    api_key=api_key,
                    model=args.model,
                    prompt=build_scene_prompt(
                        doc,
                        scene,
                        retry_feedback=retry_issues if attempt > 1 else None,
                    ),
                    reference_images=reference_images,
                    aspect_ratio=scene.ratio,
                    timeout_seconds=args.timeout_seconds,
                )
                final_image_bytes = image_bytes
            except Exception as exc:  # noqa: BLE001
                attempt_record["generation_error"] = str(exc)
                scene_record["attempts"].append(attempt_record)
                if attempt < max_attempts and args.sleep_seconds > 0:
                    time.sleep(args.sleep_seconds)
                continue

            if args.skip_qa:
                attempt_record.update({"pass": True, "score": 100, "issues": []})
                scene_record["attempts"].append(attempt_record)
                scene_passed = True
                break

            try:
                qa_result = run_consistency_qa(
                    api_key=api_key,
                    qa_model=args.qa_model,
                    scene=scene,
                    doc=doc,
                    image_bytes=image_bytes,
                    reference_images=reference_images,
                    min_score=args.min_qa_score,
                    timeout_seconds=args.timeout_seconds,
                )
                attempt_record.update(
                    {
                        "pass": qa_result["pass"],
                        "raw_pass": qa_result["raw_pass"],
                        "score": qa_result["score"],
                        "issues": qa_result["issues"],
                    }
                )
            except Exception as exc:  # noqa: BLE001
                attempt_record.update(
                    {
                        "pass": False,
                        "score": 0,
                        "issues": [f"QA request failed: {exc}"],
                    }
                )

            scene_record["attempts"].append(attempt_record)
            if attempt_record["pass"]:
                scene_passed = True
                break
            retry_issues = attempt_record.get("issues", [])

            if attempt < max_attempts and args.sleep_seconds > 0:
                time.sleep(args.sleep_seconds)

        if final_image_bytes is None:
            hard_failures += 1
            scenes_failed += 1
            scene_record["status"] = "failed_generation"
            manifest["scenes"].append(scene_record)
            qa_report["results"].append(scene_record)
            print(
                f"[scene {index}/{len(scenes)}] Failed to generate {destination}.",
                file=sys.stderr,
            )
            continue

        destination.write_bytes(final_image_bytes)
        if scene_passed:
            scene_record["status"] = "generated_passed"
            scenes_passed += 1
        else:
            flagged_scenes += 1
            scene_record["status"] = "generated_flagged"

        manifest["scenes"].append(scene_record)
        qa_report["results"].append(scene_record)

        print(f"[scene {index}/{len(scenes)}] Wrote {destination} ({scene_record['status']})")
        if index < len(scenes) and args.sleep_seconds > 0:
            time.sleep(args.sleep_seconds)

    write_json(Path(args.manifest_out), manifest)
    write_json(Path(args.qa_out), qa_report)

    # Generation summary
    print("\n=== Generation Summary ===")
    print(
        f"References: {refs_generated} generated, "
        f"{refs_skipped} skipped, {refs_failed} failed"
    )
    print(
        f"Scenes:     {scenes_passed} passed QA, "
        f"{flagged_scenes} flagged, "
        f"{scenes_skipped} skipped, {scenes_failed} failed"
    )
    print("==========================\n")

    if flagged_scenes:
        print(
            f"Finished with {flagged_scenes} flagged scene(s) for manual review.",
            file=sys.stderr,
        )

    if hard_failures:
        print(f"Finished with {hard_failures} hard failure(s).", file=sys.stderr)
        return 1

    print("Finished successfully.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
