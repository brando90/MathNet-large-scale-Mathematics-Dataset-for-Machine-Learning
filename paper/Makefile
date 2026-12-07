main.pdf: main.tex $(wildcard *.tex) refs.bib fig_models.pdf fig_contrast.pdf
	latexmk -pdf -interaction=nonstopmode main.tex
tables.tex tables_llm.tex: make_tables.py $(wildcard ../experiments/*/numbers.json ../experiments/01_*/posthoc.json)
	python3 make_tables.py
fig_models.pdf fig_contrast.pdf: make_figs.py $(wildcard ../experiments/0[34]_*/numbers.json)
	python3 make_figs.py
clean:
	latexmk -C
