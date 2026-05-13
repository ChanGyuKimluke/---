# -*- coding: utf-8 -*-
"""HWPX XML 섹션 구조 직접 확인"""
import sys
sys.stdout.reconfigure(encoding='utf-8')

import hwpx
from lxml import etree

SRC = r'C:\Temp\accident_template.hwpx'
doc = hwpx.HwpxDocument.open(SRC)

pkg = doc.package
sections = pkg.section_paths()
print("Section paths:", sections)

# 첫 번째 섹션 XML 덤프 (앞부분만)
xml_bytes = pkg.get_part(sections[0])
root = etree.fromstring(xml_bytes)

# hp:t 요소 전체 출력
ns = {'hp': 'urn:schemas-microsoft-com:office:hwpml:2012:hwp'}
# namespace 자동 검색
all_ns = {k: v for k, v in root.nsmap.items() if v}
print("Namespaces:", all_ns)

# t 태그 찾기 (어떤 ns든)
for elem in root.iter():
    tag = elem.tag.split('}')[-1] if '}' in elem.tag else elem.tag
    if tag == 't' and elem.text and elem.text.strip():
        parent_tags = [e.tag.split('}')[-1] for e in elem.iterancestors()][:4]
        print(f"  <t> text={repr(elem.text[:60])}  parents={parent_tags}")
