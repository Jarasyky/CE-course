# CE course decks

Slides for my cvičení in *Člověk a energie* (ZČU FST), written in Quarto and built to the ZČU PowerPoint template.

## Layout

- `decks/<NN>/deck.qmd`: one deck per lesson, numbered 1–11 without the excursion to Doosan Škoda Power (week 5 of the schedule), so from `05` on the deck number is one less than the schedule week: cv5 R-C cyklus, cv6 jaderná elektrárna, cv7 bezpečnost JE, cv8 podniková energetika, cv9 vodní, cv10 slunce, cv11 vítr. Pictures in `decks/<NN>/img/`.
  - `08`: podniková energetika, ported from Richter's `ce_cv9_prezentace.pptx`.
  - `11`: větrné elektrárny, from Richter's extended podklady (`CE/12/`) and the college's old cv13 deck. `tools/plot_power_curve.py` draws its power curve.
  - `02`, `04`: ported from my hand-made decks to shape the template. The NAS still has the originals; `make publish` won't overwrite them without `FORCE=1`.
  - `01`, `03`, `05`, `06`, `07`: also ported from my hand-made decks on the NAS. In `01` the unit tables are real tables and the unit definitions are the 2019 ones.
  - `09`: vodní elektrárny, new; from the college's old cv12 deck and text (its numbering has water as cv12). The calculations are ours.
  - `10`: slunce, rebuilt from the published `11cviceni-CE-Sýkora-2026.pptx`.
- `templates/zcu-reference.pptx`: the pandoc reference-doc in the official FST style, in git. `make template` rebuilds it with `tools/make_reference.py` from pandoc's default file and the pictures in `templates/assets/`.
  - Design: *FST-vzor prezentace 16x9.pptx*, the faculty's template, on [fst.zcu.cz → Studenti](https://www.fst.zcu.cz/cs/Students/). Colours: the 2025 *Logomanuál ZČU* on [zcu.cz → Média](https://www.zcu.cz/cs/University/Media/).
  - Ours differs in smaller body text (20/18 pt), a higher content area, and the course name and slide number in the footer.
- `figures/`: scripts that draw the diagrams, one per lesson (`cv02.py`, …), all with the look in `figures/style.py`. They write vector SVGs into `decks/<NN>/img/`, which are in git, so building a deck doesn't need them. State points carry real values on the axes, computed in the script; water and steam come from the steam tables (`figures/steam.py`). Flow schemes are built from the symbols in `figures/scheme.py`. `figures/fetch.py` downloads the measured data for cv8–cv10 (the CSV files are committed). `figures/compare.py` puts old and new pictures side by side in one PDF.
- `tools/fix_pptx.py`: run by `make` after pandoc; gives numbered lists a hanging indent, pictures unique ids, and SVGs the PNG copy PowerPoint needs.
- `_output/`: build output (not in git).

Source materials (college decks, Richter's podklady) stay on the NAS in `~/nas/02_Projects/12_PhD/Teaching/CE/<week>/`, numbered by the schedule week (deck N ≥ 5 is week N + 1). The finished deck goes back there with `make publish`.

## Build

Needs `quarto` (pinned in `mise.toml`: `mise install`) and LibreOffice (`soffice`, for the PDF) and `rsvg-convert`.

    make N=8           # -> _output/decks/08/8cviceni-CE-Sýkora-2026.{pptx,pdf}
    make update       # once a year: new data for the figures and a link check; then go through YEARLY.md
    make figures N=2   # redraw deck 2's generated figures (needs uv)
    make publish N=8   # copy both to ~/nas/02_Projects/12_PhD/Teaching/CE/9/ (the NAS folders follow the schedule weeks)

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
