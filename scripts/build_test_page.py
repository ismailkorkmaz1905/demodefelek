"""Build the isolated GitHub Pages rehearsal page, including the two original sound effects."""
from pathlib import Path

DOCS = Path(__file__).resolve().parents[1] / "docs"


def build():
    html = (DOCS / "index.html").read_text(encoding="utf-8")
    css = (DOCS / "styles.css").read_text(encoding="utf-8")
    replacements = {
        '<link rel="stylesheet" href="./styles.css?v=20261228">': '<style>\n' + css + '    </style>',
        '<title>Demodefelek</title>': '<title>Demodefelek · Test</title>\n    <meta name="robots" content="noindex" />',
        'data-view="game">Demodefelek</a>': 'data-view="game">Demodefelek · Test</a>',
        "'carkifelek-contestant-names-v2'": "'demodefelek.test.contestantNames.v2'",
        **{f"'demodefelek.{key}.v1'": f"'demodefelek.test.{key}.v1'"
           for key in ("customPuzzles", "customPuzzleSettings", "puzzleList", "sound", "round")},
    }
    for source, replacement in replacements.items():
        if html.count(source) != 1:
            raise ValueError(f"Unexpected source template for {source}")
        html = html.replace(source, replacement)
    return html.rstrip() + "\n"


if __name__ == "__main__":
    target = DOCS / "test" / "index.html"
    output = build()
    recordings = {name: (DOCS / name).read_bytes() for name in ("iflas-1.mp3","pas_vUpGBiB.mp3")}
    target.parent.mkdir(exist_ok=True)
    for name, content in recordings.items():
        (target.parent / name).write_bytes(content)
    target.write_bytes(output.encode("utf-8"))
