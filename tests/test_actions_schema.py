import ast
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent


class CodebaseSyntaxTests(unittest.TestCase):
    def test_all_python_files_parse_cleanly(self):
        py_files = [
            p for p in ROOT.rglob("*.py")
            if ".git" not in p.parts and ".venv" not in p.parts and "venv" not in p.parts
        ]
        self.assertGreater(len(py_files), 0)
        for path in py_files:
            source = path.read_text(encoding="utf-8")
            ast.parse(source, filename=str(path))


if __name__ == "__main__":
    unittest.main()

