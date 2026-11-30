# Proposal

`whisper_proposal.tex`: Team GuardBand's proposal for the IEEE RadarConf'27 Radar Challenge, in the IEEE conference format of the RC27 proposal template v3 (A4, two columns, up to 4 pages plus references).

## Build

Overleaf: upload `whisper_proposal.tex` and the `figures/` folder, set the compiler to pdfLaTeX, compile.

Locally (TeX Live with IEEEtran, TikZ and pgfplots):

```bash
cd proposal
latexmk -pdf whisper_proposal.tex
```

The figures are TikZ/pgfplots sources in `figures/`; no image files are needed. `figures/render-figures.tex` renders them on their own pages (used for the PNGs in `docs/figures/`).

## Before submitting

1. Edit the two red items near the top of the file: `\RepoURL` and `\DeliveryLocation`.
2. Change `\draftmarkstrue` to `\draftmarksfalse`.
3. Compile and check it is still 4 pages.
4. Rename the PDF to `RC27_GuardBand_OpenTopic.pdf`.
