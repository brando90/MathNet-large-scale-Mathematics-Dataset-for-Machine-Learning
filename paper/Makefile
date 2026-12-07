main.pdf: main.tex body.tex refs.bib $(wildcard *.tex)
	latexmk -pdf -interaction=nonstopmode main.tex
clean:
	latexmk -C
