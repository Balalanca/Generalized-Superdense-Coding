import hashlib
import re
import zipfile
from pathlib import Path

import nbformat

root = Path(__file__).resolve().parents[1]


def test_original():
    source = root / "thesis" / "original.zip"
    assert (
        hashlib.sha256(source.read_bytes()).hexdigest()
        == "acf87a8b109c8887b1038ca2858ce33683407aa7ea90dc87b73fc425408f9833"
    )
    with zipfile.ZipFile(source) as archive:
        assert len(archive.namelist()) == 17
        for path in archive.namelist():
            assert archive.read(path) == (source.parent / path).read_bytes()


def test_documents():
    for path in [root / "README.md", *root.glob("docs/*.md")]:
        for url in re.findall(r"\]\(([^)]+)\)", path.read_text(encoding="utf8")):
            if not url.startswith(("https://", "#")):
                assert (path.parent / url.split("#")[0]).exists(), url
    books = sorted(root.glob("notebooks/*.ipynb"))
    assert len(books) == 8
    for book in books:
        nb = nbformat.read(book, 4)
        nbformat.validate(nb)
        for cell in nb.cells:
            if cell.cell_type == "code":
                assert cell.execution_count is not None
                assert not any(o.output_type == "error" for o in cell.outputs)
