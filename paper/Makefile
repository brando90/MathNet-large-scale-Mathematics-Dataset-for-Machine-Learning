STYLES = icml2026.sty icml2026.bst algorithm.sty algorithmic.sty fancyhdr.sty
all: main.pdf main.txt
main.pdf: main.tex $(wildcard *.tex) tables_supp.tex refs.bib fig_models.pdf fig_contrast.pdf $(STYLES)
	latexmk -pdf -interaction=nonstopmode main.tex
main.txt: main.pdf
	pdftotext -layout main.pdf main.txt
tables.tex tables_llm.tex: make_tables.py $(wildcard ../experiments/*/numbers.json ../experiments/01_*/posthoc.json)
	python3 make_tables.py
tables_supp.tex: make_supp.py $(wildcard ../experiments/0[34]_*/runs/*/results.json)
	python3 make_supp.py
fig_models.pdf fig_contrast.pdf: make_figs.py $(wildcard ../experiments/0[34]_*/numbers.json)
	python3 make_figs.py
# Study 03 and 04 raw run results -> summary: pool both runs/ folders, aggregate, and check the result equals the committed numbers.json.
# (Study 01 summaries need the per-row graded files, which are not in the repository; see the artifact map in the appendix.)
build-summary:
	rm -rf _runs _summary && mkdir _runs
	cp -r ../experiments/03_*/runs/* ../experiments/04_*/runs/* _runs/
	python3 ../experiments/03_*/aggregate.py _runs _summary
	python3 -c "import json,glob; a=json.load(open('_summary/numbers.json')); b=json.load(open(glob.glob('../experiments/03_*/numbers.json')[0])); assert a==b, 'numbers.json differs'; print('numbers.json reproduced from raw runs')"
	rm -rf _runs _summary
clean:
	latexmk -C
.PHONY: all build-summary clean
