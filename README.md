# CE course decks

Slides for my cvičení in *Člověk a energie* (ZČU FST), written in Quarto and built to the ZČU PowerPoint template.

## Layout

- `decks/<NN>/deck.qmd`: one deck per lesson, numbered by the revised 2026/27 schedule (cv8 bezpečnost JE, cv9 podniková energetika, cv10 vodní, cv11 slunce, cv12 vítr). Pictures in `decks/<NN>/img/`.
  - `09`: podniková energetika, ported from Richter's `ce_cv9_prezentace.pptx`.
  - `02`, `04`: ported from my hand-made decks to shape the template. The NAS still has the originals; `make publish` won't overwrite them without `FORCE=1`.
- `templates/zcu-reference.pptx`: the pandoc reference-doc, in git. `make template` rebuilds it from the cv8 deck on the NAS with `tools/make_reference.py`, which renames the Czech layouts to the English names pandoc looks for, strips the slides, puts the logo, banner and title photo (`templates/assets/`) into the layouts, widens the content area, puts captions above their picture/table, and sets the accent colour to ZČU blue.
- `_output/`: build output (not in git).

Source materials (college decks, Richter's podklady) stay on the NAS in `~/nas/02_Projects/12_PhD/Teaching/CE/<n>/`. The finished deck goes back there with `make publish`.

## Build

Needs `quarto` (pinned in `mise.toml`: `mise install`) and LibreOffice (`soffice`, for the PDF).

    make N=9           # -> _output/decks/09/9cviceni-CE-Sýkora-2026.{pptx,pdf}
    make publish N=9   # copy both to ~/nas/02_Projects/12_PhD/Teaching/CE/9/

## Writing slides: what pandoc can lay out

Pandoc picks the layout from what a slide contains, and gets some combinations wrong silently. What works:

- **Text only** (bullets, `**bold heading**\` + line, paragraphs).
- **Text, then one table or picture**: the text goes above it ("Content with Caption"). Keep that text to about 3 lines.
- **Two columns** (`:::: {.columns}`), each holding text only or one picture/table only: picture | text, table | text.
- **Two columns that are both text + picture/table** (comparison). The text above each is a short heading.

What breaks:

- Anything **after** a table or picture: on a slide it starts a new untitled slide; inside a column it is **dropped**.
- Columns plus anything outside them: split onto two slides.
- A column with text + picture next to a column with text only: the text lands in the small heading box.
- LaTeX math (`$...$`): LibreOffice doesn't draw it in the PDF. Write formulas as text (Q̇ = ṁ · c · Δt, `H~2~O`, `10^5^`).
- Several pictures on one slide: combine them into one image first (`magick ... +append`).
- Text doesn't shrink to fit; check the PDF for overflow.
- A line starting with `10.` or `- 1.` is a numbered list; write `10\.`.
