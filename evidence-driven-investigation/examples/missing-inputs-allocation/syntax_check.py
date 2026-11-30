"""Compile each given Python file without running it; print one line per file."""

import py_compile
import sys

for path in sys.argv[1:]:
    py_compile.compile(path, doraise=True)
    print(f"compiled {path}")
