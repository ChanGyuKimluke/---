# -*- coding: utf-8 -*-
"""사고처리 보고서 더미 → 실제 사고 데이터로 치환 (XML 직접 수정)"""
import sys
sys.stdout.reconfigure(encoding='utf-8')

import hwpx
from lxml import etree

SRC = r'C:\Temp\accident_template.hwpx'
DST = r'C:\Temp\accident_report_filled.hwpx'

# ── 치환 맵 ──────────────────────────────────────────────────────────
# (원본 텍스트, 새 텍스트)
TEXT_MAP = {
    # 사고 개요 테이블
    '2025년 4월 17일 14:35':
        '2025년 5월 8일 13:20',
    '경부고속도로 상행 수원IC 부근 (서울 기점 36.4km)':
        '영동고속도로 상행 45km 지점',
    '4중 추돌':
        '2중 추돌',
    '경상 2명 / 사망 0명':
        '없음',
    '승용차 3대, 소형화물 1대':
        '승용차 2대 경미',
    '강수량 4mm, 노면 미끄럼 가능성':
        '맑음, 노면 건조',

    # 시간대별 조치 테이블
    '14:35': '13:20',
    '14:36': '13:22',
    '14:39': '13:25',
    '14:42': '13:30',
    '14:48': '13:32',
    '14:55': '13:38',
    '15:30': '13:45',
    '16:10': '13:50',
    '119·112 동시 신고':
        '현장 상황 확인 (인명피해 없음 확인)',
    '사고 후방 200m 삼각대·점멸등 설치 완료':
        '사고 후방 삼각대·점멸등 설치 완료',
    '119 도착, 부상자 인근 병원 이송':
        '차량 갓길 이동 완료, 본선 통행 재개',
    '견인 차량 도착, 본선 1차로 통제 해제':
        '견인 차량 도착, 차량 2대 갓길 이동',
    '사고 잔해 정리 완료, 본선 정상 소통 회복':
        '사고 잔해 정리 완료, 정상 소통 회복 (사고 발생 30분 내)',

    # 원인 분석
    '② 사고 직전 5분간 강수량 4mm로 노면 미끄럼 가능성':
        '② 맑은 날씨에도 불구하고 차간거리 미확보로 연쇄 추돌 발생',

    # 후속 조치
    '② 노면 미끄럼 방지 도포 우선 점검 대상에 추가':
        '② 영동고속도로 45km 구간 정기 순찰 주기 단축 (1일 2회 → 3회)',

    # 작성자
    '부서: 안전관리실 / 작성자: 홍길동 / 작성일: 2025-04-17':
        '부서: 안전관리실 / 작성자: _____ / 작성일: 2025-05-08',
}

# ── XML 수정 ──────────────────────────────────────────────────────────
doc = hwpx.HwpxDocument.open(SRC)
pkg = doc.package
section_path = pkg.section_paths()[0]

xml_bytes = pkg.get_part(section_path)
root = etree.fromstring(xml_bytes)

replaced = 0
for elem in root.iter():
    tag = elem.tag.split('}')[-1] if '}' in elem.tag else elem.tag
    if tag == 't' and elem.text:
        new_text = TEXT_MAP.get(elem.text)
        if new_text:
            print(f"  치환: {repr(elem.text)} → {repr(new_text)}")
            elem.text = new_text
            replaced += 1

print(f"\n총 {replaced}건 치환 완료")

# ── 수정된 XML을 패키지에 반영 후 저장 ────────────────────────────────
updated_xml = etree.tostring(root, xml_declaration=True, encoding='utf-8')
pkg.set_part(section_path, updated_xml)
pkg.save(DST)
print(f"저장 완료: {DST}")
