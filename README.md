# CE course decks

Slides for my cvičení in *Člověk a energie* (ZČU FST), written in Quarto and built to the ZČU PowerPoint template.

## Layout

- `decks/<NN>/deck.qmd`: one deck per lesson, numbered by the revised 2026/27 schedule (cv8 bezpečnost JE, cv9 podniková energetika, cv10 vodní, cv11 slunce, cv12 vítr).
- `templates/zcu-reference.pptx`: the pandoc reference-doc. It isn't in git. `make` builds it from the cv8 deck on the NAS, renaming its Czech layout names to the English ones pandoc looks for (`tools/make_reference.py`).
- `_output/`: build output (not in git).

Source materials (college decks, Richter's podklady) stay on the NAS in `~/nas/02_Projects/12_PhD/Teaching/CE/<n>/`. The finished deck goes back there with `make publish`.

## Build

Needs `quarto` and LibreOffice (`soffice`, for the PDF).

    make N=9           # -> _output/decks/09/9cviceni-CE-Sýkora-2026.{pptx,pdf}
    make publish N=9   # copy both to ~/nas/02_Projects/12_PhD/Teaching/CE/9/
