# Instagram carousel — product intro

A 9-slide Persian carousel introducing the report bot to **coaches and business
owners** (the people who run the assessment and have to deliver a report to each
respondent). Arc: hook → the problem → its hidden cost → the fix → how it works →
what's in the report → the 4-week program → the numbers → call to action.

| | |
|---|---|
| Slides | `slides/slide-01.png` … `slides/slide-09.png`, upload in that order |
| Size | 1080×1350 (4:5), shot at 2× and resampled down for crisper type |
| Caption | `caption.md` — caption, alternative hooks, hashtags, posting notes |
| Source | `build_slides.py` (content + layout), `slide-NN.html` (generated) |

## Rebuilding

```bash
pip install pillow          # the only extra dep
python3 marketing/instagram/build_slides.py
```

Copy and layout both live in `build_slides.py`: the `SLIDES` list holds one entry
per slide — accent colour, footer line, body HTML — and `CSS` holds the shared
layout. Editing a slide there and re-running rewrites both the HTML and the PNG.
To tweak a single slide by hand, edit its `slide-NN.html` and re-shoot just that
one — but the next full build overwrites it, so port real changes back into
`build_slides.py`.

Rendering uses the Chromium that Playwright already installed for the report
renderer (`CHROME=` overrides the path). Headless Chromium screenshots the whole
window, whose viewport is shorter than the window by a build-dependent strip, so
the script probes that strip, shoots taller, and crops back to an exact 1080×1350.

## Design

Deliberately the same visual language as the PDF the bot produces — dark
editorial purple, Vazirmatn loaded from the repo's own `fonts_b64.json`, the
chakra palette from `nazarban_service.py`. The accent colour walks the spine
root → crown across slides 2–7, so the carousel is ordered the way the report's
own 4-week program is ordered, and the footer bar shows where you are on it.

Numbers on slide 8 come from the measured capacity in the root `README.md`
(30 respondents per file, ~2 s to render plus ~2 s to send each PDF ≈ two minutes
end to end). If `CHAKRA_MAX_BATCH` or the pacing changes, that slide changes too.
