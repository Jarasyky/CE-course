# Usage:
#   make N=9            render deck 9 to pptx + pdf in _output/decks/09/
#   make publish N=9    copy deck 9's pptx + pdf to the NAS lesson folder
#                       (refuses to overwrite files already there; FORCE=1 to overwrite)
#   make figures N=2    redraw deck 2's generated figures (figures/cv02.py -> decks/02/img/*.svg)
#   make update         once a year: new data for the figures, suggestions for cv9, rebuild deck 10
#   make template       rebuild templates/zcu-reference.pptx (ZČU/FST style)

NAS      := $(HOME)/nas/02_Projects/12_PhD/Teaching/CE
TEMPLATE := templates/zcu-reference.pptx

N  ?=
NN := $(shell printf '%02d' $(N) 2>/dev/null)
OUT := _output/decks/$(NN)

.PHONY: deck figures update publish template clean check-n

deck: check-n $(TEMPLATE)
	quarto render decks/$(NN)/deck.qmd --to pptx
	for f in $(OUT)/*.pptx; do python3 -I tools/fix_pptx.py "$$f"; done
	soffice --headless --convert-to pdf --outdir $(OUT) $(OUT)/*.pptx

figures: check-n
	uv run figures/cv$(NN).py

update:
	python3 figures/update.py

publish: check-n
	@mountpoint -q $(HOME)/nas || { echo "NAS not mounted: run 'mount ~/nas'"; exit 1; }
	@for f in $(OUT)/*.pptx $(OUT)/*.pdf; do \
	  t="$(NAS)/$(N)/$$(basename "$$f")"; \
	  if [ -e "$$t" ] && [ "$(FORCE)" != 1 ]; then echo "exists: $$t (FORCE=1 to overwrite)"; exit 1; fi; \
	done
	cp $(OUT)/*.pptx $(OUT)/*.pdf $(NAS)/$(N)/

$(TEMPLATE) template:
	python3 -I tools/make_reference.py $(TEMPLATE)

check-n:
	@test -n "$(N)" || { echo "set N, e.g. make N=9"; exit 1; }

clean:
	rm -rf _output .quarto
