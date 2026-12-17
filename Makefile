# Usage:
#   make N=8            render deck 8 to pptx + pdf in _output/decks/08/
#   make publish N=8    copy deck 8's pptx + pdf to the NAS folder of week 9
#                       (refuses to overwrite files already there; FORCE=1 to overwrite)
#   make figures N=2    redraw deck 2's generated figures (figures/cv02.py -> decks/02/img/*.svg)
#   make update         once a year: new data for the figures, suggestions for cv8, rebuild deck 9
#   make template       rebuild templates/zcu-reference.pptx (ZČU/FST style)

NAS      := $(HOME)/nas/02_Projects/12_PhD/Teaching/CE
TEMPLATE := templates/zcu-reference.pptx

N  ?=
NN := $(shell printf '%02d' $(N) 2>/dev/null)
# NAS folders follow the schedule weeks; week 5 is the excursion, so deck 5 goes to week 6
WEEK := $(shell [ -n "$(N)" ] && [ $(N) -ge 5 ] && echo $$(($(N) + 1)) || echo $(N))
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
	  t="$(NAS)/$(WEEK)/$$(basename "$$f")"; \
	  if [ -e "$$t" ] && [ "$(FORCE)" != 1 ]; then echo "exists: $$t (FORCE=1 to overwrite)"; exit 1; fi; \
	done
	cp $(OUT)/*.pptx $(OUT)/*.pdf $(NAS)/$(WEEK)/

$(TEMPLATE) template:
	python3 -I tools/make_reference.py $(TEMPLATE)

check-n:
	@test -n "$(N)" || { echo "set N, e.g. make N=8"; exit 1; }

clean:
	rm -rf _output .quarto
