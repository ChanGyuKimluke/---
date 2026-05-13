# -*- coding: utf-8 -*-
import sys
sys.stdout.reconfigure(encoding='utf-8')

import hwpx
from hwpx.tools.text_extractor import TextExtractor

SRC = r'C:\Temp\accident_template.hwpx'
doc = hwpx.HwpxDocument.open(SRC)
te = TextExtractor(SRC)
for i, para in enumerate(te.iter_document_paragraphs()):
    t = para.text()
    if t.strip():
        print(f"[{i}] {repr(t)}")
