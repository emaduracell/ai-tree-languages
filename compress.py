import os
import zlib
import pandas as pd
import pykakasi
from unidecode import unidecode

N = 2000

texts = {}
for f in sorted(os.listdir("data/real")):
    texts[f[:-4]] = open("data/real/" + f, encoding="utf-8").read()
for source in ["en", "it"]:
    for f in sorted(os.listdir(f"data/conlang_{source}")):
        texts[source + "_" + f[-6:-4]] = open(f"data/conlang_{source}/{f}", encoding="utf-8").read()

kks = pykakasi.kakasi()
texts["Japanese"] = " ".join(item["hepburn"] for item in kks.convert(texts["Japanese"]))
texts = {name: unidecode(t) for name, t in texts.items()}

os.makedirs("compression/romanized", exist_ok=True)
for name, t in texts.items():
    open(f"compression/romanized/{name}.txt", "w").write(t)


def L(s):
    return len(zlib.compress(s.encode(), 9)) * 8


names = list(texts)
ref = {name: texts[name][:-N] for name in names}
probe = {name: texts[name][-N:] for name in names}
L_ref = {name: L(ref[name]) for name in names}

D = pd.DataFrame(0, index=names, columns=names)
for a in names:
    for b in names:
        D.loc[a, b] = L(ref[a] + probe[b]) - L_ref[a]

D.to_csv("compression/D.csv")
pd.Series({name: len(t) for name, t in texts.items()}, name="length").to_csv("compression/lengths.csv")
print(D.shape)
