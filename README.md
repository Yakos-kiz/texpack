# texpack
[![DOI](https://zenodo.org/badge/DOI/10.5281/zenodo.25140377.svg)](https://doi.org/10.5281/zenodo.25140377)


A zero-dependency Python CLI for researchers and scientists to clean messy LaTeX build artifacts and flatten multi-file LaTeX manuscripts (`\\input` / `\\include`) into a single submission-ready `.tex` file.



## Installation



Install directly from GitHub:



```bash

pip install git+https://github.com/Yakos-kiz/texpack.git

```



## Usage



### 1. Flatten a Multi-File Paper for arXiv / Journal Submission

Recursively resolves all `\\input{...}` and `\\include{...}` directives into a single standalone file:



```bash

texpack flatten main.tex -o submission.tex

```



### 2. Clean Temporary Build Artifacts

Removes `.aux`, `.log`, `.out`, `.bbl`, `.synctex.gz`, and other compiler clutter:



```bash

texpack clean

```



Preview what would be deleted first with `--dry-run`:



```bash

texpack clean --dry-run

```
---
*Developed by [Yakos-kiz](https://github.com/Yakos-kiz).*
