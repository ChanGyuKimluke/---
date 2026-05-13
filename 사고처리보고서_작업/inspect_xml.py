# -*- coding: utf-8 -*-
"""XML 내부 구조 확인 - 어떤 run에 텍스트가 들어있는지 확인"""
import sys
sys.stdout.reconfigure(encoding='utf-8')

import hwpx
from lxml import etree

SRC = r'C:\Temp\accident_template.hwpx'
doc = hwpx.HwpxDocument.open(SRC)

# iter_runs로 각 run의 텍스트 확인
targets = [
    '2025년', '경부고속도로', '4중', '경상', '승용차', '14:35', '14:36',
]

for run in doc.iter_runs():
    t = ''.join(n.text or '' for n in run.element.iter() if n.text)
    for kw in targets:
        if kw in t:
            print(f"RUN text={repr(t)}")
            break
