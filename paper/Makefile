main.pdf: main.tex body.tex refs.bib $(wildcard tables.tex numbers.tex)
	latexmk -pdf -interaction=nonstopmode main.tex
clean:
	latexmk -C
