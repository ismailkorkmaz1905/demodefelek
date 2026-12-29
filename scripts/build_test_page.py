"""Build the isolated GitHub Pages rehearsal page, including the game sound assets."""
from pathlib import Path

DOCS = Path(__file__).resolve().parents[1] / "docs"


def build(*, promote=False):
    """Return the page as text. Promotion reads the reviewed test build and never writes live files."""
    source_dir = DOCS / "test" if promote else DOCS
    html = (source_dir / "index.html").read_text(encoding="utf-8")
    # While Pages serves the preceding release, do not rebuild over the reviewed fixes.
    for marker in (
        "navigator.locks.request(",
        "sessionStorage.setItem(failedBaseKey,",
        "querySelector('.spin-overlay[open]')?.close()",
        "if (controllerBlocked || completedSpinId !== activeSpinId || !pendingSpinResult ||",
        "showHint(${activePlayer}, ${roundNumber}, event)",
        "if (expireIfDue(inputEvent)) return",
    ):
        if marker not in html:
            raise ValueError(f"Stale game template in {source_dir}: missing {marker}")
    css = (DOCS / "styles.css").read_text(encoding="utf-8")
    replacements = {
        '<link rel="stylesheet" href="./styles.css?v=d0488e5">': '<style>\n' + css + '    </style>',
        '<title>Demodefelek</title>': '<title>Demodefelek · Test</title>\n    <meta name="robots" content="noindex" />',
        "const buildLabel = 'Canlı ·": "const buildLabel = 'Test ·",
        "'carkifelek-contestant-names-v2'": "'demodefelek.test.contestantNames.v2'",
        **{f"'demodefelek.{key}.v1'": f"'demodefelek.test.{key}.v1'"
           for key in ("customPuzzles", "customPuzzleSettings", "puzzleList", "sound", "round")},
    }
    for source, replacement in replacements.items():
        if promote:
            source, replacement = replacement, source
        if html.count(source) != 1:
            raise ValueError(f"Unexpected source template for {source[:60]}")
        html = html.replace(source, replacement)
    return html.rstrip() + "\n"


if __name__ == "__main__":
    target = DOCS / "test" / "index.html"
    output = build()
    assets = ("iflas-1.mp3", "pas_vUpGBiB.mp3", "sesler/can.wav", "sesler/uyari.wav", "sesler/kaynaklar.json")
    recordings = {name: (DOCS / name).read_bytes() for name in assets}
    (target.parent / 'sesler').mkdir(parents=True, exist_ok=True)
    for name, content in recordings.items():
        (target.parent / name).write_bytes(content)
    target.write_bytes(output.encode("utf-8"))
