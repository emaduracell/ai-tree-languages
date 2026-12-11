import os
import unicodedata
import anthropic
import datasets

LANGS = {
    "English": ("eng", "Preamble"),
    "German": ("deu_1996", "Präambel"),
    "Dutch": ("nld", "Preambule"),
    "Swedish": ("swe", "INLEDNING"),
    "Icelandic": ("isl", "Inngangsorð"),
    "French": ("fra", "Préambule"),
    "Italian": ("ita", "Preambolo"),
    "Spanish": ("spa", "Preámbulo"),
    "Portuguese": ("por_PT", "Preâmbulo"),
    "Romanian": ("ron_2006", "Preambul"),
    "Russian": ("rus", "ПРЕАМБУЛА"),
    "Polish": ("pol", "Preambuła"),
    "Czech": ("ces", "Úvod"),
    "Croatian": ("hrv", "UVOD"),
    "Lithuanian": ("lit", "PREAMBULĖ"),
    "Latvian": ("lav", "PREAMBULA"),
    "Greek": ("ell_monotonic", "ΠΡΟΟΙΜΙΟ"),
    "Irish": ("gle", "Brollach"),
    "Welsh": ("cym", "Rhagair"),
    "Finnish": ("fin", "JOHDANTO"),
    "Estonian": ("est", "Preambula"),
    "Hungarian": ("hun", "Bevezető"),
    "Turkish": ("tur", "Önsöz"),
    "Basque": ("eus", "HITZAURREA"),
    "Arabic": ("arb", "الديباجة"),
    "Hebrew": ("heb", "הכרזה לכל באי עולם בדבר זכויות האדם"),
    "Hindi": ("hin", "प्रस्तावना"),
    "Swahili": ("swh", "UTANGULIZI"),
    "Indonesian": ("ind", "Mukadimah"),
    "Tagalog": ("tgl", "PANIMULA"),
    "Chinese": ("cmn_hans", "序言"),
    "Japanese": ("jpn", "〈前文〉"),
    "Korean": ("kor", "전 문"),
    "Vietnamese": ("vie", "Lời nói đầu"),
}

PROMPT = "Invent a completely new language. It must not be based on or derived from any existing language. Translate the following text into your invented language, keeping the full text and its structure. Output only the translation, with no title, notes, glossary or explanation.\n\n"

ds = datasets.load_dataset("community-datasets/udhr", split="train", revision="refs/convert/parquet")
texts = {row["lang_key"]: unicodedata.normalize("NFC", row["text"]) for row in ds}

os.makedirs("data/real", exist_ok=True)
for name, (key, heading) in LANGS.items():
    if key not in texts:
        print("missing", name)
        continue
    lines = [l.strip() for l in texts[key].strip().split("\n")]
    lines = [l for l in lines[lines.index(heading) + 1:] if l]
    open(f"data/real/{name}.txt", "w", encoding="utf-8").write("\n".join(lines) + "\n")
    print(name, key, len("\n".join(lines)))

client = anthropic.Anthropic()
for source in ["en", "it"]:
    src = open("data/real/" + ("English" if source == "en" else "Italian") + ".txt", encoding="utf-8").read()
    os.makedirs(f"data/conlang_{source}", exist_ok=True)
    for i in range(1, 11):
        path = f"data/conlang_{source}/conlang_{i:02d}.txt"
        if os.path.exists(path):
            continue
        msg = client.messages.create(
            model="claude-sonnet-5-5",
            max_tokens=16000,
            thinking={"type": "between_tools"},
            messages=[{"role": "user", "content": PROMPT + src}],
        )
        text = "".join(b.text for b in msg.content if b.type == "text").strip()
        print(path, msg.stop_reason, len(src), len(text))
        if msg.stop_reason != "end_turn":
            continue
        open(path, "w", encoding="utf-8").write(text + "\n")
