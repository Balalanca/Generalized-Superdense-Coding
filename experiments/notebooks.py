"""Execute each notebook in a new kernel using this interpreter."""

import argparse
import sys
from pathlib import Path

import nbformat
from nbclient import NotebookClient

root = Path(__file__).resolve().parents[1]
parser = argparse.ArgumentParser(description=__doc__)
parser.add_argument("--save", action="store_true", help="Replace archived outputs")
args = parser.parse_args()
for path in sorted((root / "notebooks").glob("*.ipynb")):
    print(path.name, flush=True)
    book = nbformat.read(path, 4)
    nbformat.validate(book)
    client = NotebookClient(
        book,
        timeout=600,
        kernel_name="python3",
        resources={"metadata": {"path": str(root)}},
    )
    client.create_kernel_manager()
    client.km.kernel_spec.argv[0] = sys.executable
    client.execute()
    if args.save:
        for c in book.cells:
            c.metadata.pop("execution", None)
        nbformat.write(book, path)
    print("OK", flush=True)
