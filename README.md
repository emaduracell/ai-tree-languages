# Language trees and AI-invented languages

This project replicates Benedetto, Caglioti & Loreto, "Language Trees and Zipping" (Phys. Rev. Lett. 88, 048702, 2002) on the Universal Declaration of Human Rights in 34 languages, and adds languages invented by Claude Sonnet 5.5. The model is asked 10 times to invent a new language and translate the English UDHR into it, and 10 more times starting from the Italian UDHR. Distances between texts come from zlib compression, and trees are built with average-linkage clustering. The "average AI language" is placed among the real languages by averaging the distances of the 10 invented languages.

## Layout

- `fetch_data.py` downloads the UDHR texts and generates the invented languages
- `compress.py` romanizes all texts and computes the compression matrix
- `analysis.ipynb` computes distances, trees and figures
- `data/real/`, `data/conlang_en/`, `data/conlang_it/` hold the raw texts
- `compression/` holds the romanized texts, `D.csv` and `lengths.csv`
- `findings/` holds the figures and the distance matrix `S.csv`

## Run

```
pip install anthropic datasets unidecode pykakasi numpy pandas scipy matplotlib jupyter
export ANTHROPIC_API_KEY=...
python fetch_data.py
python compress.py
jupyter nbconvert --to notebook --execute --inplace analysis.ipynb
```

The repository already contains the generated texts and results. `fetch_data.py` skips conlang files that already exist, so to redo everything from scratch, delete the outputs first:

```
rm -rf data compression findings
```

To keep the real texts and only regenerate the conlangs, delete `data/conlang_en` and `data/conlang_it` instead. Each full run makes 20 new API calls, and the conlangs will differ from the ones here.

Warning: the distance to the AI languages partly tracks how hard each real language is to compress, not how similar it is. Regressing distance on each language's self term (bits per character) gives R2 = 0.31 and a negative slope (`findings/fig6_distance_vs_entropy.png`, `findings/ols_entropy.csv`). The generated conlangs also use only about 130 distinct words each, against about 600 for the real languages.

All texts are romanized to ASCII before compression (Japanese with pykakasi, then unidecode for everything). The UDHR source is the "UDHR in Unicode" corpus, loaded from Hugging Face (`community-datasets/udhr`).
