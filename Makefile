# Usage:
#   make N=9            render deck 9 to pptx + pdf in _output/decks/09/
#   make publish N=9    copy deck 9's pptx + pdf to the NAS lesson folder
#                       (refuses to overwrite files already there; FORCE=1 to overwrite)
#   make template       rebuild templates/zcu-reference.pptx from the NAS deck

NAS      := $(HOME)/nas/02_Projects/12_PhD/Teaching/CE
TEMPLATE_SRC := $(NAS)/8/8cviceni-CE-Sýkora-2026.pptx
TEMPLATE := templates/zcu-reference.pptx

N  ?=
NN := $(shell printf '%02d' $(N) 2>/dev/null)
OUT := _output/decks/$(NN)

.PHONY: deck publish template clean check-n

deck: check-n $(TEMPLATE)
	quarto render decks/$(NN)/deck.qmd --to pptx
	soffice --headless --convert-to pdf --outdir $(OUT) $(OUT)/*.pptx

publish: check-n
	@mountpoint -q $(HOME)/nas || { echo "NAS not mounted: run 'mount ~/nas'"; exit 1; }
	@for f in $(OUT)/*.pptx $(OUT)/*.pdf; do \
	  t="$(NAS)/$(N)/$$(basename "$$f")"; \
	  if [ -e "$$t" ] && [ "$(FORCE)" != 1 ]; then echo "exists: $$t (FORCE=1 to overwrite)"; exit 1; fi; \
	done
	cp $(OUT)/*.pptx $(OUT)/*.pdf $(NAS)/$(N)/

$(TEMPLATE):
	python3 -I tools/make_reference.py "$(TEMPLATE_SRC)" $@

template:
	python3 -I tools/make_reference.py "$(TEMPLATE_SRC)" $(TEMPLATE)

check-n:
	@test -n "$(N)" || { echo "set N, e.g. make N=9"; exit 1; }

clean:
	rm -rf _output .quarto
