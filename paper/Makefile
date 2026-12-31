STYLES = icml2027.sty icml2027.bst algorithm.sty algorithmic.sty fancyhdr.sty
BASE_FIGS = fig1_mathnet_dissociation.pdf fig2_calibration_and_gsmsym.pdf
FIGS = $(BASE_FIGS) fig3_adjudication.pdf
SOURCES = icml2027_body.tex icml2027_appendix.tex refs.bib refs_anon.bib

all: 00_main_icml2027.pdf 00_main_arxiv.pdf main.pdf

$(BASE_FIGS): make_icml2027_figures.py
	python3 make_icml2027_figures.py

fig3_adjudication.pdf: make_adjudication_figure.py $(wildcard ../experiments/14_*/bounds.json ../experiments/12_*/out/arm12c_summary.json)
	python3 make_adjudication_figure.py

00_main_icml2027.pdf: 00_main_icml2027.tex $(SOURCES) $(FIGS) $(STYLES)
	latexmk -pdf -interaction=nonstopmode -outdir=_build 00_main_icml2027.tex
	cp _build/00_main_icml2027.pdf 00_main_icml2027.pdf

00_main_arxiv.pdf: 00_main_arxiv.tex $(SOURCES) $(FIGS) $(STYLES)
	latexmk -pdf -interaction=nonstopmode -outdir=_build 00_main_arxiv.tex
	cp _build/00_main_arxiv.pdf 00_main_arxiv.pdf

main.pdf: 00_main_arxiv.pdf
	cp 00_main_arxiv.pdf main.pdf

verify: 00_main_icml2027.pdf 00_main_arxiv.pdf
	python3 verify_paper_numbers.py

clean:
	rm -rf _build

.PHONY: all verify clean
