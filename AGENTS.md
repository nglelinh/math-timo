# AGENTS.md

## Project

Jekyll 4.3 bilingual (Vietnamese/English) course site built from `course-self-learning-template`.
Textbook-style layout ported from the Discrete Mathematics course: chapter/lesson headers, automatic section
numbering, definition/theorem/lemma/proof blocks, collapsible chapter menu ordered by `order`, "Minh hoạ"
interactives in iframes, vertical Manim reels. Deployed to GitHub Pages by GitHub Actions.

The course plan, if any, is in `PLAN.md`. Read it before writing lessons.

## Commands

```bash
bundle install
bundle exec jekyll build -d /tmp/<repo>-site     # build check
bundle exec jekyll serve --port 4002             # preview; never use ports 4000/4001
```

After changing `_config.yml`, restart Jekyll.

## Layout

```
_config.yml                    title, baseurl, repository, UI strings t.vi / t.en
_data/course_parts.yml         optional: group chapters into parts in the sidebar
_includes/head.html            CSS, MathJax (config in public/js/mathjax-config.js)
_includes/sidebar.html         chapter menu; sidebar-chapter.html renders one chapter + its lessons
_includes/reel.html            {% include reel.html src="x.mp4" caption="..." %}
_includes/interactive-frame.html  {% include interactive-frame.html path="interactives/chapterCC/x.html" title="..." %}
_layouts/page.html             chapter landing page: header, summary, body, generated lesson list
_layouts/post.html             lesson: "Chương N" header, N.L title, section numbering, prev/next, back link
contents/{vi,en}/chapterCC/    index.html + _posts/YYYY-MM-DD-CC_LL_Name.md
interactives/chapterCC/        self-contained HTML interactives (Minh hoạ)
public/videos/reels/           compressed reel mp4 files (committed)
manim/reels/                   reel sources, common.py, fx_glow.py, vo/ voice-over pipeline (excluded from the site)
```

## Lessons

Front matter:

```yaml
---
layout: post
title: "Tên bài"
chapter: 'CC'          # two digits
order: LL              # order inside the chapter: menu, chapter TOC, prev/next
lang: vi               # or en
categories:
- chapterCC
lesson_type: required  # or optional
excerpt: "One sentence for the chapter TOC."
---
```

- The vi and en versions of a lesson share `chapter` and `order`; the language switch matches on them.
- Chapter pages: `contents/{lang}/chapterCC/index.html` with `layout: page`, `lang`, `title`, `chapter: "CC"`, optional `summary`.
- Structure of a lesson: objectives, short motivation, key ideas, definitions/theorems/proofs, worked examples with
  checked numbers, Minh hoạ, short video (if any), exercises with answers in `<details>`, summary.
- See `contents/vi/chapter00/_posts/` for a lesson that uses every block.

## Conventions

- **Language**: natural, direct Vietnamese with correct mathematical terms. No flowery or promotional wording.
- **Math**: `$...$` inline, `$$...$$` display (MathJax 3, `processEscapes`, write `\$` for a dollar sign).
  In markdown tables avoid a bare `|`; use `\lvert`, `\rvert`, `\mid`.
- **Blocks**: `<div class="textbook-definition|textbook-theorem|textbook-lemma|textbook-proof" markdown="1">`,
  first line a bold label (`**Định nghĩa 2 (Tên).**`). Corollary/proposition use `textbook-theorem`.
  Proofs end with ∎ automatically; add `textbook-proof-marked` if the text already has one.
  Unproved statements (conjecture, open problem, e.g. `**Giả thuyết Riemann.**`, `**Bài toán mở.**`) use
  `textbook-statement` (same frame, purple). No bold label → auto label "Phát biểu"/"Statement";
  or set one with `data-title="Giả thuyết"`. Also use it for principles, rules and key takeaways
  (`**Nguyên lý ...**`, `**Quy tắc ...**`, `**Ghi nhớ:**`). Proved results go in `textbook-theorem`.
  Box every statement a student should remember or cite; keep narrative as prose around the box.
  Also: `textbook-objectives`, `textbook-example`, `textbook-equation` (+ `<span class="textbook-equation-number">`),
  `content-box insight-box|warning-box|summary-box|note-box textbook-block`.
- **Numbering**: `##` → 1., `###` → 1.1, `####` → 1.1.1, without the lesson prefix. Do not type numbers in headings.
- **Interactives** are called "Minh hoạ" (not "Explainer"). Self-contained HTML under `interactives/chapterCC/`;
  no `polyfill.io` or other unneeded third-party loaders.
- **Reels** (`manim/reels/README.md`): about 3 minutes, simulation/animation first, formulas only briefly at the end;
  glow-pen style from `fx_glow.py`; `Text` only (no MathTex: the render Mac has no LaTeX/dvisvgm);
  ship silent first, narration in `vo_scripts_<name>.py` (6–10 segments with timestamps);
  render only on the course author's Mac; the bloom filter must start with `format=gbrp,`.
- **Voice-over**: ElevenLabs while credits last, then Gemini TTS. The Gemini key lives in
  `~/.config/gemini/tts.env` on the render machine: never print it, never commit it.

## Safety

- Never commit student data (grades, attendance, student codes, class lists). Keep it in `2026/`-style year
  folders or `private/` (gitignored, excluded from Jekyll).
- Never commit `media/` or `manim/**/media/` (raw recordings and render output).
- Commit only the files of the change you made. `git pull --rebase --autostash` before push. Never force-push.
- Student project repos are read-only (pull only).

## Plugins

| Plugin | Purpose |
|---|---|
| `multilang.rb` | `{% t key %}` UI string for the page language; `{% language_switch %}`; `{% lang en %}` |
| `multilang_post_url.rb` | `{% multilang_post_url contents/chapterXX/post-name %}` |
| `redirect_generator.rb` | redirects legacy `/contents/chapterXX/...` URLs to `/contents/en/...` |

Custom plugins need the Actions-based deploy (`.github/workflows/jekyll.yml`), not the built-in Pages build.
