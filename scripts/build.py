#!/usr/bin/env python3
"""Zero-dependency static site generator for the Recovery Data Pipeline reference.

Compiles Markdown files in `content/` plus `static/` and `assets/` into `dist/`.
Protects LaTeX math ($...$ and $$...$$) from Markdown inline formatting, parses
semantic documentation directives, extracts right-sidebar TOCs, and emits a
client-side search index.
"""
from __future__ import annotations

import html
import json
import os
import posixpath
import re
import shutil
from pathlib import Path
from typing import Any

ROOT = Path(__file__).resolve().parents[1]
SITE_JSON = ROOT / "site.json"
CONTENT_DIR = ROOT / "content"
STATIC_DIR = ROOT / "static"
ASSETS_DIR = ROOT / "assets"
DIST_DIR = ROOT / "dist"


def slugify(text: str) -> str:
    clean = re.sub(r"<[^>]+>", "", text)
    clean = re.sub(r"[^a-zA-Z0-9\s-]", "", clean).strip().lower()
    return re.sub(r"[\s-]+", "-", clean) or "section"


def rel_url(from_output: str, to_output: str) -> str:
    """Compute a clean relative URL from one HTML page path to another asset/page."""
    from_dir = posixpath.dirname(from_output) or "."
    rel = posixpath.relpath(to_output, from_dir)
    return rel


def parse_frontmatter(raw: str) -> tuple[dict[str, str], str]:
    if not raw.startswith("---\n"):
        return {}, raw
    end = raw.find("\n---\n", 4)
    if end == -1:
        return {}, raw
    meta_block = raw[4:end]
    body = raw[end + 5 :]
    meta: dict[str, str] = {}
    for line in meta_block.splitlines():
        line = line.strip()
        if not line or line.startswith("#") or ":" not in line:
            continue
        k, v = line.split(":", 1)
        meta[k.strip()] = v.strip().strip('"').strip("'")
    return meta, body


class InlineRenderer:
    """Render inline Markdown while preserving KaTeX math and inline code verbatim."""

    def __init__(self, current_output: str) -> None:
        self.current_output = current_output

    def render(self, text: str) -> str:
        placeholders: list[str] = []

        def hold(snippet: str) -> str:
            idx = len(placeholders)
            placeholders.append(snippet)
            return f"\x00PH{idx}\x00"

        # 1. Protect inline code `...`
        def _code_repl(m: re.Match[str]) -> str:
            return hold(f"<code>{html.escape(m.group(1))}</code>")

        text = re.sub(r"`([^`]+)`", _code_repl, text)

        # 2. Protect display math $$...$$ (if used inline) and inline math $...$
        def _math_display_repl(m: re.Match[str]) -> str:
            return hold(f'<span class="math-display">\\[{html.escape(m.group(1).strip())}\\]</span>')

        text = re.sub(r"\$\$(.+?)\$\$", _math_display_repl, text)

        def _math_inline_repl(m: re.Match[str]) -> str:
            return hold(f'<span class="math-inline">\\({html.escape(m.group(1))}\\)</span>')

        text = re.sub(r"(?<!\\)\$(?!\s)([^\$\n]+?)(?<!\s)\$", _math_inline_repl, text)

        # Escape HTML outside protected tokens
        text = html.escape(text)
        # Unescape escaped dollar signs \$
        text = text.replace("\\$", "$")

        # Footnote asterisk links [*](#fn-...) or [\*](#fn-...) protected from italic parsing
        def _fn_link_repl(m: re.Match[str]) -> str:
            href = "#" + m.group(1)
            return hold(f'<a class="fn-ref" href="{html.escape(href, quote=True)}" aria-label="Footnote">*</a>')

        text = re.sub(r"\[\\?\*\]\(#([^)]+)\)", _fn_link_repl, text)
        # Literal escaped asterisks \* protected from italic parsing
        text = re.sub(r"\\\*", lambda _: hold("*"), text)

        # Markdown links [label](href)
        def _link_repl(m: re.Match[str]) -> str:
            label = m.group(1)
            href = m.group(2)
            if not re.match(r"^(https?://|mailto:|#)", href):
                href = rel_url(self.current_output, href.lstrip("/"))
            return f'<a href="{html.escape(href, quote=True)}">{label}</a>'

        text = re.sub(r"\[([^\]]+)\]\(([^)]+)\)", _link_repl, text)

        # Bold **...**, Italic *...*, and Red highlight {red:...}
        text = re.sub(r"\{red:([^}]+)\}", r'<span class="text-red">\1</span>', text)
        text = re.sub(r"\*\*([^*]+)\*\*", r"<strong>\1</strong>", text)
        text = re.sub(r"(?<!\*)\*([^*]+)\*(?!\*)", r"<em>\1</em>", text)

        # Restore placeholders
        for idx, snippet in enumerate(placeholders):
            text = text.replace(f"\x00PH{idx}\x00", snippet)
        return text


def render_markdown(
    body: str,
    current_output: str,
    site: dict[str, Any],
) -> tuple[str, list[dict[str, Any]], str]:
    """Convert Markdown + semantic directives into HTML, TOC entries, and plain search text."""
    inline = InlineRenderer(current_output)
    lines = body.splitlines()
    n = len(lines)
    i = 0
    out: list[str] = []
    toc: list[dict[str, Any]] = []
    seen_ids: dict[str, int] = {}
    plain_parts: list[str] = []

    def unique_id(title: str) -> str:
        base = slugify(title)
        cnt = seen_ids.get(base, 0)
        seen_ids[base] = cnt + 1
        return base if cnt == 0 else f"{base}-{cnt}"

    def render_section_cards(group_name: str, grid_cols: str = "") -> str:
        group = next((g for g in site["sections"] if g["group"] == group_name), None)
        if not group:
            return ""
        cards = []
        for item in group["items"]:
            if item.get("skip_card") or item["output"] == current_output:
                continue
            badge = html.escape(item.get("badge") or item.get("robot") or "")
            title = html.escape(item["nav_title"])
            summary = html.escape(item.get("card_summary", ""))
            badge_html = f'<div class="nav-card-badge">{badge}</div>' if badge else ""
            if item.get("coming_soon"):
                cards.append(
                    f'<div class="nav-card coming-soon">'
                    f'{badge_html}'
                    f'<div class="nav-card-title">{title}</div>'
                    f'<p class="nav-card-desc">{summary}</p>'
                    f'</div>'
                )
            else:
                href = rel_url(current_output, item["output"])
                cards.append(
                    f'<a class="nav-card" href="{href}">'
                    f'{badge_html}'
                    f'<div class="nav-card-title">{title}</div>'
                    f'<p class="nav-card-desc">{summary}</p>'
                    f'</a>'
                )
        extra_cls = f" {grid_cols}" if grid_cols else ""
        return f'<div class="card-grid{extra_cls}">' + "".join(cards) + "</div>"

    def render_stage_cards() -> str:
        return render_section_cards("Recovery Pipeline")

    def render_task_cards() -> str:
        return render_section_cards("Benchmark Tasks", "card-grid-2")

    def render_directive(header: str, inner_lines: list[str]) -> str:
        parts = header.split(None, 2)
        kind = parts[0] if parts else "note"
        arg1 = parts[1] if len(parts) > 1 else ""
        arg2 = parts[2] if len(parts) > 2 else ""

        if kind == "stage-cards":
            return render_stage_cards()
        if kind == "task-cards":
            return render_task_cards()
        if kind == "section-cards":
            grp = (arg1 + (" " + arg2 if arg2 else "")).strip()
            return render_section_cards(grp)
        if kind == "section-cards-2":
            grp = (arg1 + (" " + arg2 if arg2 else "")).strip()
            return render_section_cards(grp, "card-grid-2")

        if kind == "equation":
            # Supports display math followed by optional `chips:` lines (`symbol | meaning`)
            tex_lines: list[str] = []
            chips: list[tuple[str, str]] = []
            in_chips = False
            for ln in inner_lines:
                s = ln.strip()
                if s.lower() == "chips:":
                    in_chips = True
                    continue
                if in_chips:
                    if not s:
                        continue
                    if "|" in s:
                        sym, desc = s.split("|", 1)
                        chips.append((sym.strip(), desc.strip()))
                    else:
                        chips.append((s, ""))
                else:
                    tex_lines.append(ln)
            tex = "\n".join(tex_lines).strip()
            chip_html = ""
            if chips:
                items = []
                for sym, desc in chips:
                    if desc:
                        items.append(
                            f'<span class="var-chip"><span class="var-sym">{inline.render(sym)}</span>'
                            f'<span class="var-sep">·</span><span class="var-desc">{inline.render(desc)}</span></span>'
                        )
                    else:
                        items.append(f'<span class="var-chip">{inline.render(sym)}</span>')
                chip_html = '<div class="var-chips">' + "".join(items) + "</div>"
            label_html = f'<div class="equation-label">{html.escape((arg1 + (" " + arg2 if arg2 else "")).strip())}</div>' if arg1 else ""
            return (
                f'<div class="equation-card">'
                f'{label_html}'
                f'<div class="equation-math">\\[\n{html.escape(tex)}\n\\]</div>'
                f'{chip_html}'
                f'</div>'
            )

        if kind == "footnote":
            fid = arg1.strip() or "fn"
            text = (arg2.strip() + " " + " ".join(ln.strip() for ln in inner_lines)).strip()
            plain_parts.append(text)
            return f'<div class="doc-footnote" id="{html.escape(fid)}">{inline.render(text)}</div>'

        if kind == "callout":
            variant = arg1 if arg1 in {"note", "insight", "invariant", "caution", "status"} else "note"
            title = arg2 or variant.capitalize()
            inner_html, _, inner_plain = render_markdown("\n".join(inner_lines), current_output, site)
            plain_parts.append(title + " " + inner_plain)
            return (
                f'<aside class="callout callout-{variant}">'
                f'<div class="callout-title">{html.escape(title)}</div>'
                f'<div class="callout-body">{inner_html}</div>'
                f'</aside>'
            )

        if kind == "pseudocode":
            title = (arg1 + (" " + arg2 if arg2 else "")).strip() or "Algorithm"
            code_lines = []
            for idx, ln in enumerate(inner_lines, 1):
                code_lines.append(
                    f'<div class="pseudo-line"><span class="pseudo-num">{idx}</span>'
                    f'<span class="pseudo-code">{html.escape(ln)}</span></div>'
                )
            return (
                f'<div class="pseudocode-block">'
                f'<div class="pseudocode-header">{html.escape(title)}</div>'
                f'<div class="pseudocode-body">{"".join(code_lines)}</div>'
                f'</div>'
            )

        if kind == "diagram":
            src = arg1.strip()
            caption = arg2.strip() or "\n".join(inner_lines).strip()
            asset_disk = ROOT / src
            if asset_disk.is_file() and src.lower().endswith((".svg", ".png", ".jpg", ".jpeg", ".webp")):
                img_rel = rel_url(current_output, src)
                body_html = f'<img class="diagram-img" src="{img_rel}" alt="{html.escape(caption)}" loading="lazy" />'
            else:
                body_html = (
                    f'<div class="media-placeholder">'
                    f'<div class="placeholder-tag">Planned Diagram</div>'
                    f'<div class="placeholder-title">{html.escape(caption or src)}</div>'
                    f'<div class="placeholder-sub">Asset pending · <code>{html.escape(src)}</code></div>'
                    f'</div>'
                )
            cap_html = f'<figcaption>{inline.render(caption)}</figcaption>' if caption else ""
            return f'<figure class="doc-figure diagram-figure">{body_html}{cap_html}</figure>'

        if kind == "video":
            src = arg1.strip()
            poster = ""
            label = ""
            fps_val = ""
            steps_val = ""
            cap_lines: list[str] = []
            if arg2.strip():
                cap_lines.append(arg2.strip())
            for ln in inner_lines:
                s = ln.strip()
                low = s.lower()
                if low.startswith("poster:"):
                    poster = s.split(":", 1)[1].strip()
                elif low.startswith("label:"):
                    label = s.split(":", 1)[1].strip()
                elif low.startswith("fps:"):
                    fps_val = s.split(":", 1)[1].strip()
                elif low.startswith("steps:"):
                    steps_val = s.split(":", 1)[1].strip()
                elif s:
                    cap_lines.append(s)
            caption = " ".join(cap_lines).strip()
            asset_disk = ROOT / src
            if asset_disk.is_file():
                vid_rel = rel_url(current_output, src)
                poster_attr = ""
                if poster and (ROOT / poster).is_file():
                    poster_attr = f' data-poster="{html.escape(rel_url(current_output, poster))}"'
                label_attr = f' data-label="{html.escape(label)}"' if label else ""
                fps_attr = f' data-fps="{html.escape(fps_val)}"' if fps_val else ""
                steps_attr = f' data-steps="{html.escape(steps_val)}"' if steps_val else ""
                body_html = (
                    f'<div class="interactive-media" data-widget="video-player" '
                    f'data-src="{html.escape(vid_rel)}"{poster_attr}{label_attr}{fps_attr}{steps_attr}>'
                    f'<div class="media-loading">Loading video player...</div>'
                    f'</div>'
                )
            else:
                body_html = (
                    f'<div class="media-placeholder media-placeholder-video">'
                    f'<div class="placeholder-tag">Video Example</div>'
                    f'<div class="placeholder-title">{html.escape(caption or src)}</div>'
                    f'<div class="placeholder-sub">Asset pending · <code>{html.escape(src)}</code></div>'
                    f'</div>'
                )
            cap_html = f'<figcaption>{inline.render(caption)}</figcaption>' if caption else ""
            return f'<figure class="doc-figure media-figure">{body_html}{cap_html}</figure>'

        if kind == "image-pair":
            left_src = arg1.strip()
            rest_parts = arg2.split(None, 1) if arg2 else []
            right_src = rest_parts[0].strip() if rest_parts else ""
            left_label = "Simulation"
            right_label = "Real World"
            cap_lines: list[str] = []
            if len(rest_parts) > 1 and rest_parts[1].strip():
                cap_lines.append(rest_parts[1].strip())
            for ln in inner_lines:
                s = ln.strip()
                low = s.lower()
                if low.startswith("left:"):
                    left_label = s.split(":", 1)[1].strip()
                elif low.startswith("right:"):
                    right_label = s.split(":", 1)[1].strip()
                elif s:
                    cap_lines.append(s)
            caption = " ".join(cap_lines).strip()
            if (ROOT / left_src).is_file() and (ROOT / right_src).is_file():
                left_rel = rel_url(current_output, left_src)
                right_rel = rel_url(current_output, right_src)
                widget = (
                    f'<div class="vs-pair-grid">'
                    f'<div class="vs-pair-col">'
                    f'<div class="vs-pair-hdr"><span class="vs-pair-tag">{html.escape(left_label)}</span></div>'
                    f'<img class="pair-img" src="{html.escape(left_rel)}" alt="{html.escape(left_label)}" loading="lazy" />'
                    f'</div>'
                    f'<div class="vs-pair-col vs-pair-kept">'
                    f'<div class="vs-pair-hdr"><span class="vs-pair-tag vs-pair-tag-kept">{html.escape(right_label)}</span></div>'
                    f'<img class="pair-img" src="{html.escape(right_rel)}" alt="{html.escape(right_label)}" loading="lazy" />'
                    f'</div>'
                    f'</div>'
                )
            else:
                widget = (
                    f'<div class="media-placeholder">'
                    f'<div class="placeholder-tag">Image Pair</div>'
                    f'<div class="placeholder-title">{html.escape(caption or left_src)}</div>'
                    f'</div>'
                )
            cap_html = f'<figcaption>{inline.render(caption)}</figcaption>' if caption else ""
            return f'<figure class="doc-figure diagram-figure">{widget}{cap_html}</figure>'

        if kind == "video-pair":
            left_spec = arg1.strip()
            rest_parts = arg2.split(None, 1) if arg2 else []
            right_spec = rest_parts[0].strip() if rest_parts else ""
            left_tag = "Full Rollout"
            left_sub = "Prefix · Perturbation · Recovery · Suffix"
            right_tag = "Included in Final Dataset"
            right_sub = "Recovery + Follow-up Tail Only"
            cap_lines: list[str] = []
            if len(rest_parts) > 1 and rest_parts[1].strip():
                cap_lines.append(rest_parts[1].strip())
            for ln in inner_lines:
                s = ln.strip()
                low = s.lower()
                if low.startswith("left:"):
                    left_tag = s.split(":", 1)[1].strip()
                elif low.startswith("left-sub:"):
                    left_sub = s.split(":", 1)[1].strip()
                elif low.startswith("right:"):
                    right_tag = s.split(":", 1)[1].strip()
                elif low.startswith("right-sub:"):
                    right_sub = s.split(":", 1)[1].strip()
                elif s:
                    cap_lines.append(s)
            caption = " ".join(cap_lines).strip()
            left_disk, right_disk = ROOT / left_spec, ROOT / right_spec
            if left_disk.is_file() and right_disk.is_file():
                left_rel = rel_url(current_output, left_spec)
                right_rel = rel_url(current_output, right_spec)
                root_rel = rel_url(current_output, ".")
                lsub_html = f'<span class="vs-pair-sub">{html.escape(left_sub)}</span>' if left_sub else ""
                rsub_html = f'<span class="vs-pair-sub">{html.escape(right_sub)}</span>' if right_sub else ""
                widget = (
                    f'<div class="vs-pair-grid">'
                    f'<div class="vs-pair-col vs-pair-full">'
                    f'<div class="vs-pair-hdr"><span class="vs-pair-tag">{html.escape(left_tag)}</span>{lsub_html}</div>'
                    f'<div class="interactive-media" data-widget="video-sync" data-spec="{html.escape(left_rel)}" data-root="{html.escape(root_rel)}">'
                    f'<div class="media-loading">Loading video...</div></div></div>'
                    f'<div class="vs-pair-col vs-pair-kept">'
                    f'<div class="vs-pair-hdr"><span class="vs-pair-tag vs-pair-tag-kept">{html.escape(right_tag)}</span>{rsub_html}</div>'
                    f'<div class="interactive-media" data-widget="video-sync" data-spec="{html.escape(right_rel)}" data-root="{html.escape(root_rel)}">'
                    f'<div class="media-loading">Loading video...</div></div></div>'
                    f'</div>'
                )
            else:
                widget = (
                    f'<div class="media-placeholder media-placeholder-video">'
                    f'<div class="placeholder-tag">Side-by-Side Video Pair</div>'
                    f'<div class="placeholder-title">{html.escape(caption or left_spec)}</div>'
                    f'</div>'
                )
            cap_html = f'<figcaption>{inline.render(caption)}</figcaption>' if caption else ""
            return f'<figure class="doc-figure media-figure">{widget}{cap_html}</figure>'

        if kind in {"video-sync", "video-triptych", "video-gallery"}:
            spec_path = arg1.strip()
            caption = arg2.strip() or "\n".join(inner_lines).strip()
            spec_disk = ROOT / spec_path
            spec_rel = rel_url(current_output, spec_path)
            if spec_disk.is_file():
                widget = (
                    f'<div class="interactive-media" data-widget="{kind}" data-spec="{html.escape(spec_rel)}" '
                    f'data-root="{html.escape(rel_url(current_output, "."))}">'
                    f'<div class="media-loading">Loading interactive visualization...</div>'
                    f'</div>'
                )
            else:
                labels = {
                    "video-sync": "Minimalist Video Strip + Slim Phase Bar",
                    "video-triptych": "3-View Video Strip (Clean · Disturbed · Trimmed)",
                    "video-gallery": "Annotated Video Comparison Gallery",
                }
                widget = (
                    f'<div class="media-placeholder media-placeholder-video">'
                    f'<div class="placeholder-tag">{labels[kind]}</div>'
                    f'<div class="placeholder-title">{html.escape(caption or spec_path)}</div>'
                    f'<div class="placeholder-sub">High-resolution MuJoCo clips will populate here after pipeline sync.</div>'
                    f'</div>'
                )
            cap_html = f'<figcaption>{inline.render(caption)}</figcaption>' if caption else ""
            return f'<figure class="doc-figure media-figure">{widget}{cap_html}</figure>'

        return ""

    while i < n:
        line = lines[i]
        stripped = line.strip()

        if not stripped:
            i += 1
            continue

        # HTML comments <!-- ... -->
        if stripped.startswith("<!--"):
            while i < n and "-->" not in lines[i]:
                i += 1
            i += 1
            continue

        # Self-closing single-line directives
        if stripped in {":::stage-cards", ":::task-cards"} or stripped.startswith((":::section-cards ", ":::section-cards-2 ")):
            out.append(render_directive(stripped[3:], []))
            i += 1
            continue

        # Block directives :::kind ... :::
        if stripped.startswith(":::"):
            header = stripped[3:].strip()
            inner: list[str] = []
            i += 1
            while i < n and lines[i].strip() != ":::":
                inner.append(lines[i])
                i += 1
            if i < n and lines[i].strip() == ":::":
                i += 1
            out.append(render_directive(header, inner))
            continue

        # Display math block $$ ... $$
        if stripped.startswith("$$"):
            if stripped.endswith("$$") and len(stripped) > 4:
                tex = stripped[2:-2].strip()
                i += 1
            else:
                math_lines = [stripped[2:]] if len(stripped) > 2 else []
                i += 1
                while i < n and not lines[i].strip().endswith("$$"):
                    math_lines.append(lines[i])
                    i += 1
                if i < n:
                    tail = lines[i].strip()[:-2]
                    if tail:
                        math_lines.append(tail)
                    i += 1
                tex = "\n".join(math_lines).strip()
            out.append(f'<div class="equation-block">\\[\n{html.escape(tex)}\n\\]</div>')
            continue

        # Fenced code block ```lang
        if stripped.startswith("```"):
            lang = stripped[3:].strip()
            code_lines: list[str] = []
            i += 1
            while i < n and not lines[i].strip().startswith("```"):
                code_lines.append(lines[i])
                i += 1
            if i < n:
                i += 1
            cls = f' class="language-{html.escape(lang)}"' if lang else ""
            out.append(f'<pre class="code-block"><code{cls}>{html.escape(chr(10).join(code_lines))}</code></pre>')
            continue

        # Headings # / ## / ### / ####
        m_head = re.match(r"^(#{1,4})\s+(.+)$", stripped)
        if m_head:
            level = len(m_head.group(1))
            raw_title = m_head.group(2).strip()
            hid = unique_id(raw_title)
            rendered = inline.render(raw_title)
            plain_parts.append(raw_title)
            if level in (2, 3):
                toc.append({"level": level, "id": hid, "title": re.sub(r"[`*$]", "", raw_title)})
            anchor = f'<a class="heading-anchor" href="#{hid}" aria-label="Link to section">#</a>' if level >= 2 else ""
            out.append(f'<h{level} id="{hid}">{rendered}{anchor}</h{level}>')
            i += 1
            continue

        # Horizontal rule
        if re.match(r"^---+$", stripped):
            out.append("<hr />")
            i += 1
            continue

        # Markdown table
        if "|" in line and i + 1 < n and re.match(r"^\s*\|?[\s:\-|]+\|[\s:\-|]*$", lines[i + 1]):
            table_lines = [line]
            i += 1
            while i < n and "|" in lines[i] and lines[i].strip():
                table_lines.append(lines[i])
                i += 1
            headers = [c.strip() for c in table_lines[0].strip().strip("|").split("|")]
            rows = []
            for row_ln in table_lines[2:]:
                cells = [c.strip() for c in row_ln.strip().strip("|").split("|")]
                rows.append(cells)
            thead = "<thead><tr>" + "".join(f"<th>{inline.render(h)}</th>" for h in headers) + "</tr></thead>"
            tbody = "<tbody>" + "".join(
                "<tr>" + "".join(f"<td>{inline.render(c)}</td>" for c in r) + "</tr>" for r in rows
            ) + "</tbody>"
            out.append(f'<div class="table-wrap"><table>{thead}{tbody}</table></div>')
            plain_parts.append(" ".join(headers + [c for r in rows for c in r]))
            continue

        # Unordered list
        if re.match(r"^[-*]\s+", stripped):
            items: list[str] = []
            while i < n and re.match(r"^[-*]\s+", lines[i].strip()):
                item_text = re.sub(r"^[-*]\s+", "", lines[i].strip())
                i += 1
                while i < n and lines[i].startswith("  ") and lines[i].strip() and not re.match(r"^[-*]\s+", lines[i].strip()):
                    item_text += " " + lines[i].strip()
                    i += 1
                items.append(f"<li>{inline.render(item_text)}</li>")
                plain_parts.append(item_text)
            out.append("<ul>" + "".join(items) + "</ul>")
            continue

        # Ordered list (preserve starting number when split across equation/diagram blocks)
        m_ol = re.match(r"^(\d+)\.\s+", stripped)
        if m_ol:
            start_num = int(m_ol.group(1))
            items = []
            while i < n and re.match(r"^\d+\.\s+", lines[i].strip()):
                item_text = re.sub(r"^\d+\.\s+", "", lines[i].strip())
                i += 1
                while i < n and lines[i].startswith("  ") and lines[i].strip() and not re.match(r"^\d+\.\s+", lines[i].strip()):
                    item_text += " " + lines[i].strip()
                    i += 1
                items.append(f"<li>{inline.render(item_text)}</li>")
                plain_parts.append(item_text)
            start_attr = f' start="{start_num}"' if start_num != 1 else ""
            out.append(f"<ol{start_attr}>" + "".join(items) + "</ol>")
            continue

        # Blockquote
        if stripped.startswith(">"):
            q_lines = []
            while i < n and lines[i].strip().startswith(">"):
                q_lines.append(lines[i].strip()[1:].strip())
                i += 1
            q_text = " ".join(q_lines)
            plain_parts.append(q_text)
            out.append(f"<blockquote><p>{inline.render(q_text)}</p></blockquote>")
            continue

        # Paragraph
        para_lines = [stripped]
        i += 1
        while (
            i < n
            and lines[i].strip()
            and not lines[i].strip().startswith(("#", "```", "$$", ":::", ">", "---", "<!--"))
            and not re.match(r"^([-*]|\d+\.)\s+", lines[i].strip())
        ):
            para_lines.append(lines[i].strip())
            i += 1
        para = " ".join(para_lines)
        plain_parts.append(para)
        out.append(f"<p>{inline.render(para)}</p>")

    plain_text = re.sub(r"\s+", " ", " ".join(plain_parts)).strip()
    return "\n".join(out), toc, plain_text


def render_page_html(
    site: dict[str, Any],
    item: dict[str, Any],
    meta: dict[str, str],
    body_html: str,
    toc: list[dict[str, Any]],
    prev_item: dict[str, Any] | None,
    next_item: dict[str, Any] | None,
) -> str:
    cur_out = item["output"]
    css_href = rel_url(cur_out, "static/css/style.css")
    js_href = rel_url(cur_out, "static/js/app.js")
    home_href = rel_url(cur_out, "index.html")
    search_href = rel_url(cur_out, "search-index.json")

    # Left sidebar nav
    nav_groups = []
    for section in site["sections"]:
        links = []
        for nav_item in section["items"]:
            if nav_item.get("coming_soon"):
                continue
            href = rel_url(cur_out, nav_item["output"])
            active = " active" if nav_item["slug"] == item["slug"] else ""
            links.append(f'<li><a class="nav-link{active}" href="{href}">{html.escape(nav_item["nav_title"])}</a></li>')
        nav_groups.append(
            f'<div class="nav-group">'
            f'<div class="nav-group-title">{html.escape(section["group"])}</div>'
            f'<ul>{"".join(links)}</ul>'
            f'</div>'
        )
    sidebar_html = "".join(nav_groups)

    # Right TOC
    toc_items = []
    for entry in toc:
        cls = "toc-link toc-sub" if entry["level"] == 3 else "toc-link"
        toc_items.append(f'<li><a class="{cls}" href="#{entry["id"]}">{html.escape(entry["title"])}</a></li>')
    toc_html = (
        '<div class="toc-title">On this page</div><ul class="toc-list">' + "".join(toc_items) + "</ul>"
        if toc_items
        else ""
    )

    # Prev / Next pagination
    pager_parts = []
    if prev_item:
        pager_parts.append(
            f'<a class="pager-link pager-prev" href="{rel_url(cur_out, prev_item["output"])}">'
            f'<span class="pager-dir">Previous</span>'
            f'<span class="pager-title">{html.escape(prev_item["nav_title"])}</span>'
            f'</a>'
        )
    else:
        pager_parts.append("<div></div>")
    if next_item:
        pager_parts.append(
            f'<a class="pager-link pager-next" href="{rel_url(cur_out, next_item["output"])}">'
            f'<span class="pager-dir">Next</span>'
            f'<span class="pager-title">{html.escape(next_item["nav_title"])}</span>'
            f'</a>'
        )
    pager_html = f'<nav class="pager" aria-label="Pagination">{"".join(pager_parts)}</nav>'

    page_title = meta.get("title") or item["nav_title"]
    subtitle = meta.get("subtitle", "")
    eyebrow = meta.get("eyebrow", "")
    full_title = f"{page_title} · {site['title']}" if item["slug"] != "index" else site["title"]

    eyebrow_html = f'<div class="page-eyebrow">{html.escape(eyebrow)}</div>' if eyebrow else ""
    subtitle_html = f'<p class="page-subtitle">{html.escape(subtitle)}</p>' if subtitle else ""

    return f"""<!DOCTYPE html>
<html lang="en" data-theme="light">
<head>
  <meta charset="utf-8" />
  <meta name="viewport" content="width=device-width, initial-scale=1" />
  <title>{html.escape(full_title)}</title>
  <meta name="description" content="{html.escape(subtitle or site['tagline'])}" />
  <link rel="preconnect" href="https://fonts.googleapis.com" />
  <link rel="preconnect" href="https://fonts.gstatic.com" crossorigin />
  <link href="https://fonts.googleapis.com/css2?family=Inter:wght@400;500;600;700&family=JetBrains+Mono:wght@400;500&display=swap" rel="stylesheet" />
  <link rel="stylesheet" href="https://cdn.jsdelivr.net/npm/katex@0.16.11/dist/katex.min.css" crossorigin="anonymous" />
  <link rel="stylesheet" href="{css_href}" />
  <script>
    (function() {{
      var saved = localStorage.getItem("rdp-theme");
      if (saved === "dark" || (!saved && window.matchMedia && window.matchMedia("(prefers-color-scheme: dark)").matches)) {{
        document.documentElement.setAttribute("data-theme", "dark");
      }}
    }})();
  </script>
</head>
<body data-search-index="{html.escape(search_href)}" data-page-output="{html.escape(cur_out)}">
  <header class="topbar">
    <div class="topbar-left">
      <button class="icon-btn mobile-menu-btn" id="mobileMenuBtn" aria-label="Toggle navigation">
        <svg width="20" height="20" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2"><line x1="3" y1="6" x2="21" y2="6"/><line x1="3" y1="12" x2="21" y2="12"/><line x1="3" y1="18" x2="21" y2="18"/></svg>
      </button>
      <a class="brand" href="{home_href}">
        <span class="brand-mark" aria-hidden="true"></span>
        <span class="brand-name">{html.escape(site['title'])}</span>
      </a>
    </div>
    <div class="topbar-right">
      <button class="search-trigger" id="searchTrigger" aria-label="Search documentation">
        <svg width="15" height="15" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2"><circle cx="11" cy="11" r="8"/><line x1="21" y1="21" x2="16.65" y2="16.65"/></svg>
        <span>Search</span>
        <kbd>⌘K</kbd>
      </button>
      <button class="icon-btn theme-toggle" id="themeToggle" aria-label="Toggle color theme">
        <svg class="icon-sun" width="18" height="18" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2"><circle cx="12" cy="12" r="5"/><line x1="12" y1="1" x2="12" y2="3"/><line x1="12" y1="21" x2="12" y2="23"/><line x1="4.22" y1="4.22" x2="5.64" y2="5.64"/><line x1="18.36" y1="18.36" x2="19.78" y2="19.78"/><line x1="1" y1="12" x2="3" y2="12"/><line x1="21" y1="12" x2="23" y2="12"/><line x1="4.22" y1="19.78" x2="5.64" y2="18.36"/><line x1="18.36" y1="5.64" x2="19.78" y2="4.22"/></svg>
        <svg class="icon-moon" width="18" height="18" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2"><path d="M21 12.79A9 9 0 1 1 11.21 3 7 7 0 0 0 21 12.79z"/></svg>
      </button>
    </div>
  </header>

  <div class="layout">
    <aside class="sidebar" id="sidebar" aria-label="Documentation navigation">
      <nav class="sidebar-nav">{sidebar_html}</nav>
    </aside>

    <main class="content-shell">
      <article class="doc-article">
        <header class="doc-header">
          {eyebrow_html}
          <h1>{html.escape(page_title)}</h1>
          {subtitle_html}
        </header>
        <div class="doc-body">
          {body_html}
        </div>
        {pager_html}
      </article>
    </main>

    <aside class="toc-sidebar" aria-label="Table of contents">
      <div class="toc-sticky">{toc_html}</div>
    </aside>
  </div>

  <div class="search-modal" id="searchModal" hidden>
    <div class="search-backdrop" id="searchBackdrop"></div>
    <div class="search-dialog" role="dialog" aria-modal="true" aria-label="Search documentation">
      <div class="search-input-wrap">
        <svg width="16" height="16" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2"><circle cx="11" cy="11" r="8"/><line x1="21" y1="21" x2="16.65" y2="16.65"/></svg>
        <input type="text" id="searchInput" placeholder="Search pages and methods..." autocomplete="off" />
        <button class="search-esc" id="searchClose">Esc</button>
      </div>
      <div class="search-results" id="searchResults"></div>
    </div>
  </div>

  <script defer src="https://cdn.jsdelivr.net/npm/katex@0.16.11/dist/katex.min.js" crossorigin="anonymous"></script>
  <script defer src="https://cdn.jsdelivr.net/npm/katex@0.16.11/dist/contrib/auto-render.min.js" crossorigin="anonymous"
    onload="renderMathInElement(document.body, {{delimiters:[{{left:'\\\\[',right:'\\\\]',display:true}},{{left:'\\\\(',right:'\\\\)',display:false}}],throwOnError:false}});"></script>
  <script defer src="{js_href}"></script>
</body>
</html>
"""


def build() -> None:
    site = json.loads(SITE_JSON.read_text(encoding="utf-8"))
    if DIST_DIR.exists():
        shutil.rmtree(DIST_DIR)
    DIST_DIR.mkdir(parents=True)

    # Copy static and assets
    if STATIC_DIR.exists():
        shutil.copytree(STATIC_DIR, DIST_DIR / "static")
    if ASSETS_DIR.exists():
        shutil.copytree(ASSETS_DIR, DIST_DIR / "assets")

    # Flatten ordered page list for prev/next pagination
    flat_items: list[dict[str, Any]] = [
        item for section in site["sections"] for item in section["items"] if not item.get("coming_soon")
    ]

    search_index: list[dict[str, str]] = []
    for idx, item in enumerate(flat_items):
        src_path = ROOT / item["source"]
        if not src_path.is_file():
            raise FileNotFoundError(f"Missing content source: {src_path}")
        raw = src_path.read_text(encoding="utf-8")
        meta, body = parse_frontmatter(raw)
        body_html, toc, plain_text = render_markdown(body, item["output"], site)
        prev_item = flat_items[idx - 1] if idx > 0 else None
        next_item = flat_items[idx + 1] if idx + 1 < len(flat_items) else None
        full_html = render_page_html(site, item, meta, body_html, toc, prev_item, next_item)

        out_path = DIST_DIR / item["output"]
        out_path.parent.mkdir(parents=True, exist_ok=True)
        out_path.write_text(full_html, encoding="utf-8")

        search_index.append(
            {
                "title": meta.get("title") or item["nav_title"],
                "eyebrow": meta.get("eyebrow", ""),
                "subtitle": meta.get("subtitle", ""),
                "output": item["output"],
                "text": plain_text[:2400],
            }
        )

    (DIST_DIR / "search-index.json").write_text(json.dumps(search_index, indent=2), encoding="utf-8")
    (DIST_DIR / ".nojekyll").write_text("", encoding="utf-8")
    print(f"Built {len(flat_items)} pages into {DIST_DIR}")


if __name__ == "__main__":
    build()
