#!/usr/bin/env python3
"""Extract text from the MaaS360 reference-guide PDF, one '=====PAGE n=====' marker per page.

Usage: extract_pdf.py <guide.pdf> <out.txt>      (requires: pip install pypdf)
"""
import sys

import pypdf

reader = pypdf.PdfReader(sys.argv[1])
with open(sys.argv[2], "w", encoding="utf-8") as out:
    for i, page in enumerate(reader.pages):
        out.write(f"\n=====PAGE {i + 1}=====\n" + (page.extract_text() or ""))
print(f"{len(reader.pages)} pages -> {sys.argv[2]}")
