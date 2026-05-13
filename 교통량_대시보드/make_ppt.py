import os, sys, csv
from collections import Counter, defaultdict
from pptx import Presentation
from pptx.util import Inches, Pt, Emu
from pptx.dml.color import RGBColor
from pptx.enum.text import PP_ALIGN
from pptx.util import Inches, Pt
import pptx.util as util

# ── 색상 팔레트 ──────────────────────────────────────────────
C_DARK_NAVY  = RGBColor(0x0D, 0x1B, 0x2A)   # 배경
C_NAVY       = RGBColor(0x1B, 0x36, 0x5D)   # 제목 배경
C_BLUE       = RGBColor(0x1A, 0x6B, 0xC4)   # 포인트
C_LIGHT_BLUE = RGBColor(0x5B, 0xAD, 0xE8)   # 서브 포인트
C_ORANGE     = RGBColor(0xF5, 0x7C, 0x1F)   # 강조
C_WHITE      = RGBColor(0xFF, 0xFF, 0xFF)
C_LIGHT_GRAY = RGBColor(0xF0, 0xF4, 0xF8)
C_MID_GRAY   = RGBColor(0xB0, 0xBE, 0xCC)
C_TEXT_DARK  = RGBColor(0x1A, 0x1A, 0x2E)
C_GREEN      = RGBColor(0x27, 0xAE, 0x60)
C_RED        = RGBColor(0xE7, 0x4C, 0x3C)
C_YELLOW     = RGBColor(0xF3, 0x9C, 0x12)

ROUTE_COLORS = {
    '경부고속도로': RGBColor(0x1A, 0x6B, 0xC4),
    '서해안고속도로': RGBColor(0xF5, 0x7C, 0x1F),
    '영동고속도로': RGBColor(0x27, 0xAE, 0x60),
    '남해고속도로': RGBColor(0x8E, 0x44, 0xAD),
    '중부고속도로': RGBColor(0xE7, 0x4C, 0x3C),
}
CAUSE_COLORS = {
    '공사':       RGBColor(0xF5, 0x7C, 0x1F),
    '교통량 증가': RGBColor(0x1A, 0x6B, 0xC4),
    '기상악화':   RGBColor(0x5B, 0xAD, 0xE8),
    '사고':       RGBColor(0xE7, 0x4C, 0x3C),
    '주말 정체':  RGBColor(0x8E, 0x44, 0xAD),
    '행사':       RGBColor(0x27, 0xAE, 0x60),
}

# ── 데이터 로드 ──────────────────────────────────────────────
rows = []
for entry in os.scandir('.'):
    if entry.name.endswith('.csv'):
        with open(entry.path, encoding='utf-8-sig') as f:
            for row in csv.DictReader(f):
                rows.append(row)

routes_count  = Counter(r['노선'] for r in rows)
causes_count  = Counter(r['원인'] for r in rows)
route_lengths = defaultdict(list)
route_durs    = defaultdict(list)
cause_durs    = defaultdict(list)
for r in rows:
    route_lengths[r['노선']].append(float(r['정체길이_km']))
    route_durs[r['노선']].append(int(r['지속시간_분']))
    cause_durs[r['원인']].append(int(r['지속시간_분']))

hour_counts = Counter(int(r['발생일시'].split(' ')[1].split(':')[0]) for r in rows)
seg_counts  = Counter((r['노선'], r['구간']) for r in rows)
top_segs    = seg_counts.most_common(5)

# ── 유틸 함수 ────────────────────────────────────────────────
def set_slide_bg(slide, color):
    fill = slide.background.fill
    fill.solid()
    fill.fore_color.rgb = color

def add_rect(slide, l, t, w, h, fill_color=None, line_color=None, line_width=Pt(0)):
    shape = slide.shapes.add_shape(1, Inches(l), Inches(t), Inches(w), Inches(h))
    shape.line.width = line_width
    if fill_color:
        shape.fill.solid()
        shape.fill.fore_color.rgb = fill_color
    else:
        shape.fill.background()
    if line_color:
        shape.line.color.rgb = line_color
        shape.line.width = line_width if line_width else Pt(1)
    else:
        shape.line.fill.background()
    return shape

def add_text(slide, text, l, t, w, h, font_size=14, bold=False, color=C_WHITE,
             align=PP_ALIGN.LEFT, v_anchor=None):
    txBox = slide.shapes.add_textbox(Inches(l), Inches(t), Inches(w), Inches(h))
    tf = txBox.text_frame
    tf.word_wrap = True
    if v_anchor:
        tf.vertical_anchor = v_anchor
    p = tf.paragraphs[0]
    p.alignment = align
    run = p.add_run()
    run.text = text
    run.font.size = Pt(font_size)
    run.font.bold = bold
    run.font.color.rgb = color
    run.font.name = '맑은 고딕'
    return txBox

def draw_bar_chart(slide, data_items, x, y, chart_w, chart_h,
                   bar_color_map=None, default_color=C_BLUE,
                   label_color=C_WHITE, value_color=C_WHITE,
                   show_pct=False, total=None):
    """Horizontal bar chart"""
    max_val = max(v for _, v in data_items)
    n = len(data_items)
    row_h = chart_h / n
    bar_area_w = chart_w * 0.62
    label_w = chart_w * 0.30
    padding = row_h * 0.15

    for i, (label, val) in enumerate(data_items):
        bar_y = y + i * row_h + padding
        bar_h = row_h - padding * 2
        bar_len = bar_area_w * (val / max_val) if max_val > 0 else 0
        color = (bar_color_map.get(label, default_color)
                 if bar_color_map else default_color)

        # bar background track
        add_rect(slide, x + label_w, bar_y, bar_area_w, bar_h,
                 fill_color=RGBColor(0x2A, 0x3F, 0x5A))

        # bar fill
        if bar_len > 0.01:
            add_rect(slide, x + label_w, bar_y, bar_len, bar_h, fill_color=color)

        # label
        add_text(slide, label,
                 x, bar_y, label_w - 0.05, bar_h,
                 font_size=9.5, color=label_color, align=PP_ALIGN.RIGHT)

        # value
        val_text = f"{val}건 ({val/total*100:.0f}%)" if (show_pct and total) else str(val)
        add_text(slide, val_text,
                 x + label_w + bar_len + 0.05, bar_y, 1.2, bar_h,
                 font_size=9.5, bold=True, color=value_color)

def draw_vertical_bar(slide, data_items, x, y, chart_w, chart_h,
                       bar_color_map=None, default_color=C_BLUE,
                       label_color=C_WHITE, value_color=C_WHITE):
    """Vertical bar chart"""
    max_val = max(v for _, v in data_items)
    n = len(data_items)
    col_w = chart_w / n
    bar_area_h = chart_h * 0.75
    label_h = chart_h * 0.15
    val_h = chart_h * 0.10
    padding = col_w * 0.15

    for i, (label, val) in enumerate(data_items):
        bar_x = x + i * col_w + padding
        bar_w = col_w - padding * 2
        bar_len = bar_area_h * (val / max_val) if max_val > 0 else 0
        color = (bar_color_map.get(label, default_color)
                 if bar_color_map else default_color)

        # track
        add_rect(slide, bar_x, y, bar_w, bar_area_h,
                 fill_color=RGBColor(0x2A, 0x3F, 0x5A))
        # fill (bottom-aligned)
        if bar_len > 0.01:
            add_rect(slide, bar_x, y + bar_area_h - bar_len, bar_w, bar_len,
                     fill_color=color)

        # value on top
        add_text(slide, str(val),
                 bar_x, y + bar_area_h - bar_len - 0.22, bar_w, 0.22,
                 font_size=8.5, bold=True, color=value_color,
                 align=PP_ALIGN.CENTER)

        # label below
        add_text(slide, label,
                 bar_x - 0.1, y + bar_area_h + 0.03, bar_w + 0.2, label_h,
                 font_size=7.5, color=label_color, align=PP_ALIGN.CENTER)

def slide_header(slide, title, subtitle=None):
    """Common dark header band"""
    add_rect(slide, 0, 0, 10, 0.95, fill_color=C_NAVY)
    add_rect(slide, 0, 0.95, 10, 0.04, fill_color=C_ORANGE)
    add_text(slide, title, 0.35, 0.10, 8, 0.65,
             font_size=18, bold=True, color=C_WHITE)
    if subtitle:
        add_text(slide, subtitle, 0.35, 0.68, 9, 0.30,
                 font_size=9, color=C_MID_GRAY)

def kpi_card(slide, label, value, unit, l, t, w=1.85, h=1.0,
             accent_color=C_BLUE):
    add_rect(slide, l, t, w, h, fill_color=RGBColor(0x16, 0x2A, 0x4A))
    add_rect(slide, l, t, 0.07, h, fill_color=accent_color)
    add_text(slide, label, l + 0.15, t + 0.05, w - 0.2, 0.30,
             font_size=9, color=C_MID_GRAY)
    add_text(slide, value, l + 0.15, t + 0.28, w - 0.2, 0.45,
             font_size=22, bold=True, color=C_WHITE)
    add_text(slide, unit, l + 0.15, t + 0.68, w - 0.2, 0.25,
             font_size=8, color=C_LIGHT_BLUE)

# ── Presentation 생성 ────────────────────────────────────────
prs = Presentation()
prs.slide_width  = Inches(10)
prs.slide_height = Inches(7.5)
blank_layout = prs.slide_layouts[6]   # completely blank

# ────────────────────────────────────────────────────────────
# SLIDE 1 ─ 표지
# ────────────────────────────────────────────────────────────
slide = prs.slides.add_slide(blank_layout)
set_slide_bg(slide, C_DARK_NAVY)

# 상단 장식 바
add_rect(slide, 0, 0, 10, 0.12, fill_color=C_ORANGE)

# 중앙 제목 배경 패널
add_rect(slide, 0, 1.6, 10, 3.2, fill_color=C_NAVY)
add_rect(slide, 0, 4.8, 10, 0.06, fill_color=C_ORANGE)

# 제목
add_text(slide, '노선별 정체구간 분석 보고서',
         0.5, 1.95, 9, 1.1, font_size=34, bold=True, color=C_WHITE,
         align=PP_ALIGN.CENTER)
add_text(slide, 'Highway Congestion Segment Analysis Report',
         0.5, 3.0, 9, 0.5, font_size=14, color=C_LIGHT_BLUE,
         align=PP_ALIGN.CENTER)

# 구분선
add_rect(slide, 3.5, 3.55, 3, 0.04, fill_color=C_ORANGE)

# 메타
add_text(slide, '분석 기간 : 2026년 4월 1일 ~ 5월 1일',
         0.5, 3.75, 9, 0.35, font_size=11, color=C_MID_GRAY,
         align=PP_ALIGN.CENTER)
add_text(slide, '대상 노선 : 경부 · 서해안 · 영동 · 남해 · 중부 고속도로',
         0.5, 4.10, 9, 0.35, font_size=11, color=C_MID_GRAY,
         align=PP_ALIGN.CENTER)

# 하단 로고/날짜
add_rect(slide, 0, 6.9, 10, 0.60, fill_color=RGBColor(0x05, 0x0E, 0x1A))
add_text(slide, '한국도로공사  |  교통정보센터  |  2026. 05',
         0.3, 6.95, 9.4, 0.45, font_size=10, color=C_MID_GRAY,
         align=PP_ALIGN.CENTER)

# ────────────────────────────────────────────────────────────
# SLIDE 2 ─ 목차
# ────────────────────────────────────────────────────────────
slide = prs.slides.add_slide(blank_layout)
set_slide_bg(slide, C_DARK_NAVY)
slide_header(slide, '목  차', 'Table of Contents')

toc_items = [
    ('01', '데이터 개요', '분석 대상 기간 · 노선 · 데이터 구조'),
    ('02', '노선별 정체 발생 현황', '노선별 발생 건수 및 평균 정체 길이'),
    ('03', '정체 원인 분석', '6대 원인별 발생 빈도 및 지속시간'),
    ('04', '시간대별 정체 패턴', '24시간대 발생 분포'),
    ('05', '핵심 혼잡 구간 TOP 5', '정체 집중 구간 순위'),
    ('06', '노선별 심각도 매트릭스', '정체 길이 × 지속시간 종합 분석'),
    ('07', '종합 분석 및 시사점', '주요 발견사항 및 개선 방향'),
    ('08', '결론 및 제언', '핵심 요약 및 권고사항'),
]

row_h = 0.62
start_y = 1.15
for i, (num, title, desc) in enumerate(toc_items):
    y = start_y + i * row_h
    bg = RGBColor(0x16, 0x2A, 0x4A) if i % 2 == 0 else RGBColor(0x12, 0x22, 0x3A)
    add_rect(slide, 0.3, y, 9.4, row_h - 0.05, fill_color=bg)
    # number badge
    add_rect(slide, 0.3, y, 0.55, row_h - 0.05, fill_color=C_BLUE)
    add_text(slide, num, 0.30, y + 0.08, 0.55, row_h - 0.25,
             font_size=13, bold=True, color=C_WHITE, align=PP_ALIGN.CENTER)
    add_text(slide, title, 1.00, y + 0.04, 3.5, 0.35,
             font_size=12, bold=True, color=C_WHITE)
    add_text(slide, desc, 1.00, y + 0.34, 8, 0.22,
             font_size=8.5, color=C_MID_GRAY)

# ────────────────────────────────────────────────────────────
# SLIDE 3 ─ 데이터 개요
# ────────────────────────────────────────────────────────────
slide = prs.slides.add_slide(blank_layout)
set_slide_bg(slide, C_DARK_NAVY)
slide_header(slide, '01  데이터 개요', '분석 대상 기간 · 노선 · 데이터 구조')

# KPI 카드 4개
kpi_data = [
    ('총 정체 발생 건수', '120', '건', C_BLUE),
    ('분석 기간', '31', '일 (2026.04)', C_ORANGE),
    ('대상 노선', '5', '개 고속도로', C_GREEN),
    ('정체 원인 분류', '6', '개 유형', RGBColor(0x8E, 0x44, 0xAD)),
]
kx = [0.30, 2.55, 4.80, 7.05]
for i, (label, val, unit, color) in enumerate(kpi_data):
    kpi_card(slide, label, val, unit, kx[i], 1.15, w=1.95, h=1.15,
             accent_color=color)

# 컬럼 설명 테이블
add_text(slide, '데이터 컬럼 구조', 0.30, 2.55, 4, 0.35,
         font_size=12, bold=True, color=C_LIGHT_BLUE)

cols = [
    ('발생일시', '정체 시작 시각 (YYYY-MM-DD HH:MM)'),
    ('노선', '고속도로 명칭'),
    ('구간', '정체 발생 IC/JC 구간'),
    ('구간길이_km', '해당 구간의 전체 길이'),
    ('정체길이_km', '실제 정체가 발생한 길이'),
    ('지속시간_분', '정체 지속 시간 (분)'),
    ('원인', '정체 발생 원인 코드'),
    ('해소시각', '정체 해소 시각'),
]
col_y = 2.95
for j, (col, desc) in enumerate(cols):
    row_y = col_y + j * 0.44
    bg = RGBColor(0x16, 0x2A, 0x4A) if j % 2 == 0 else RGBColor(0x12, 0x22, 0x3A)
    add_rect(slide, 0.30, row_y, 4.55, 0.40, fill_color=bg)
    add_rect(slide, 0.30, row_y, 1.50, 0.40, fill_color=RGBColor(0x1A, 0x36, 0x5D))
    add_text(slide, col, 0.35, row_y + 0.06, 1.45, 0.30,
             font_size=9, bold=True, color=C_LIGHT_BLUE)
    add_text(slide, desc, 1.85, row_y + 0.06, 2.9, 0.30,
             font_size=8.5, color=C_WHITE)

# 노선 목록 오른쪽
add_text(slide, '대상 노선 현황', 5.30, 2.55, 4, 0.35,
         font_size=12, bold=True, color=C_LIGHT_BLUE)

route_info = [
    ('경부고속도로', '서울 ↔ 부산  /  총 구간 3개'),
    ('서해안고속도로', '서울 ↔ 목포  /  총 구간 2개'),
    ('영동고속도로', '인천 ↔ 강릉  /  총 구간 3개'),
    ('남해고속도로', '순천 ↔ 부산  /  총 구간 1개'),
    ('중부고속도로', '하남 ↔ 청주  /  총 구간 1개'),
]
for j, (rname, rdesc) in enumerate(route_info):
    ry = 2.95 + j * 0.72
    add_rect(slide, 5.30, ry, 4.35, 0.65, fill_color=RGBColor(0x16, 0x2A, 0x4A))
    add_rect(slide, 5.30, ry, 0.07, 0.65, fill_color=ROUTE_COLORS[rname])
    add_text(slide, rname, 5.45, ry + 0.05, 3.9, 0.30,
             font_size=10, bold=True, color=C_WHITE)
    add_text(slide, rdesc, 5.45, ry + 0.33, 3.9, 0.25,
             font_size=8.5, color=C_MID_GRAY)

# ────────────────────────────────────────────────────────────
# SLIDE 4 ─ 노선별 정체 발생 현황
# ────────────────────────────────────────────────────────────
slide = prs.slides.add_slide(blank_layout)
set_slide_bg(slide, C_DARK_NAVY)
slide_header(slide, '02  노선별 정체 발생 현황', '노선별 발생 건수 및 평균 정체 길이 비교')

route_order = sorted(routes_count.keys(), key=lambda x: -routes_count[x])

# 왼쪽 – 발생건수 가로 막대
add_text(slide, '▌ 노선별 발생 건수', 0.30, 1.10, 4.5, 0.35,
         font_size=11, bold=True, color=C_LIGHT_BLUE)
draw_bar_chart(slide,
               [(r, routes_count[r]) for r in route_order],
               x=0.25, y=1.50, chart_w=4.70, chart_h=3.0,
               bar_color_map=ROUTE_COLORS, label_color=C_WHITE,
               show_pct=True, total=len(rows))

# 오른쪽 – 평균 정체 길이 가로 막대
add_text(slide, '▌ 노선별 평균 정체 길이 (km)', 5.10, 1.10, 4.5, 0.35,
         font_size=11, bold=True, color=C_LIGHT_BLUE)
avg_lengths = [(r, round(sum(route_lengths[r])/len(route_lengths[r]), 2))
               for r in route_order]
draw_bar_chart(slide,
               avg_lengths,
               x=5.05, y=1.50, chart_w=4.70, chart_h=3.0,
               bar_color_map=ROUTE_COLORS, label_color=C_WHITE)

# 구분선
add_rect(slide, 4.95, 1.10, 0.04, 5.8, fill_color=RGBColor(0x2A, 0x3F, 0x5A))

# 하단 인사이트 박스
add_rect(slide, 0.30, 4.70, 9.40, 0.80, fill_color=RGBColor(0x0A, 0x2A, 0x4A))
add_rect(slide, 0.30, 4.70, 0.06, 0.80, fill_color=C_ORANGE)
add_text(slide,
         '인사이트  경부고속도로는 전체 정체의 40%를 차지하는 최다 발생 노선이며, '
         '서해안고속도로는 발생 건수 대비 평균 정체 길이(4.22km)가 가장 길어 체감 혼잡도가 높습니다.',
         0.45, 4.77, 9.15, 0.65, font_size=9.5, color=C_WHITE)

# 요약 KPI 하단
total_all = len(rows)
for i, r in enumerate(route_order):
    cnt = routes_count[r]
    kx2 = 0.28 + i * 1.90
    add_rect(slide, kx2, 5.65, 1.82, 0.75, fill_color=RGBColor(0x16, 0x2A, 0x4A))
    add_rect(slide, kx2, 5.65, 0.06, 0.75, fill_color=ROUTE_COLORS[r])
    add_text(slide, r, kx2 + 0.12, 5.68, 1.6, 0.28,
             font_size=8, color=C_MID_GRAY)
    add_text(slide, f'{cnt}건', kx2 + 0.12, 5.92, 1.6, 0.35,
             font_size=13, bold=True, color=C_WHITE)

# ────────────────────────────────────────────────────────────
# SLIDE 5 ─ 정체 원인 분석
# ────────────────────────────────────────────────────────────
slide = prs.slides.add_slide(blank_layout)
set_slide_bg(slide, C_DARK_NAVY)
slide_header(slide, '03  정체 원인 분석', '6대 원인별 발생 빈도 및 평균 지속시간 비교')

cause_order = sorted(causes_count.keys(), key=lambda x: -causes_count[x])

# 왼쪽 발생 건수
add_text(slide, '▌ 원인별 발생 건수', 0.30, 1.10, 4.5, 0.35,
         font_size=11, bold=True, color=C_LIGHT_BLUE)
draw_bar_chart(slide,
               [(c, causes_count[c]) for c in cause_order],
               x=0.25, y=1.50, chart_w=4.70, chart_h=3.10,
               bar_color_map=CAUSE_COLORS, label_color=C_WHITE,
               show_pct=True, total=len(rows))

# 오른쪽 평균 지속시간
add_text(slide, '▌ 원인별 평균 지속시간 (분)', 5.10, 1.10, 4.5, 0.35,
         font_size=11, bold=True, color=C_LIGHT_BLUE)
avg_durs = [(c, round(sum(cause_durs[c])/len(cause_durs[c]))) for c in cause_order]
draw_bar_chart(slide,
               avg_durs,
               x=5.05, y=1.50, chart_w=4.70, chart_h=3.10,
               bar_color_map=CAUSE_COLORS, label_color=C_WHITE)

add_rect(slide, 4.95, 1.10, 0.04, 5.8, fill_color=RGBColor(0x2A, 0x3F, 0x5A))

# 원인 뱃지
badge_info = [
    ('공사',      '25건', '55분', C_ORANGE),
    ('교통량 증가', '23건', '49분', C_BLUE),
    ('행사',      '23건', '67분', C_GREEN),
    ('기상악화',   '20건', '64분', C_LIGHT_BLUE),
    ('사고',      '18건', '60분', C_RED),
    ('주말 정체',  '11건', '73분', RGBColor(0x8E, 0x44, 0xAD)),
]
for i, (cause, cnt, dur, color) in enumerate(badge_info):
    bx = 0.28 + (i % 3) * 3.18
    by = 4.75 + (i // 3) * 0.82
    add_rect(slide, bx, by, 3.0, 0.72, fill_color=RGBColor(0x16, 0x2A, 0x4A))
    add_rect(slide, bx, by, 0.07, 0.72, fill_color=color)
    add_text(slide, cause, bx + 0.17, by + 0.05, 1.6, 0.28,
             font_size=9.5, bold=True, color=C_WHITE)
    add_text(slide, f'발생 {cnt}  |  평균 {dur}',
             bx + 0.17, by + 0.35, 2.6, 0.28,
             font_size=8.5, color=C_MID_GRAY)

# ────────────────────────────────────────────────────────────
# SLIDE 6 ─ 시간대별 정체 패턴
# ────────────────────────────────────────────────────────────
slide = prs.slides.add_slide(blank_layout)
set_slide_bg(slide, C_DARK_NAVY)
slide_header(slide, '04  시간대별 정체 패턴', '24시간 발생 분포 및 주요 혼잡 시간대')

add_text(slide, '▌ 시간대별 정체 발생 건수 (0시 ~ 23시)',
         0.30, 1.10, 9, 0.35, font_size=11, bold=True, color=C_LIGHT_BLUE)

# 24시간 세로 막대
hours_sorted = [(str(h) + '시', hour_counts.get(h, 0)) for h in range(24)]

chart_x, chart_y = 0.20, 1.55
chart_w, chart_h = 9.60, 3.40
max_hval = max(v for _, v in hours_sorted)
col_w = chart_w / 24
bar_area_h = chart_h * 0.80
label_h = chart_h * 0.12
padding = col_w * 0.08

PEAK_HOURS = {2, 4, 10, 11, 12, 13, 17, 22}
for i, (label, val) in enumerate(hours_sorted):
    bar_x = chart_x + i * col_w + padding
    bar_w = col_w - padding * 2
    bar_len = bar_area_h * (val / max_hval) if max_hval > 0 else 0
    h_num = i
    color = C_ORANGE if h_num in PEAK_HOURS else C_BLUE

    # track
    add_rect(slide, bar_x, chart_y, bar_w, bar_area_h,
             fill_color=RGBColor(0x1E, 0x32, 0x50))
    if bar_len > 0.01:
        add_rect(slide, bar_x, chart_y + bar_area_h - bar_len,
                 bar_w, bar_len, fill_color=color)

    # value
    if val > 0:
        add_text(slide, str(val),
                 bar_x - 0.05, chart_y + bar_area_h - bar_len - 0.22,
                 bar_w + 0.10, 0.22,
                 font_size=6.5, bold=True, color=C_WHITE, align=PP_ALIGN.CENTER)

    # x-axis label
    h_label = str(h_num) if h_num % 2 == 0 else ''
    if h_label:
        add_text(slide, h_label,
                 bar_x - 0.05, chart_y + bar_area_h + 0.04,
                 bar_w + 0.10, 0.28,
                 font_size=7, color=C_MID_GRAY, align=PP_ALIGN.CENTER)

# 범례
add_rect(slide, 0.30, 5.08, 0.25, 0.18, fill_color=C_ORANGE)
add_text(slide, '혼잡 집중 시간대', 0.60, 5.03, 2, 0.28,
         font_size=8.5, color=C_MID_GRAY)
add_rect(slide, 2.60, 5.08, 0.25, 0.18, fill_color=C_BLUE)
add_text(slide, '일반 시간대', 2.90, 5.03, 2, 0.28,
         font_size=8.5, color=C_MID_GRAY)

# 시간대 분석 인사이트
insight_rows = [
    ('심야·새벽 (02~04시)', '22건', '공사 집중 시간대, 전체 18.3%'),
    ('오전 (10~13시)', '34건', '교통량 증가 · 행사 영향, 전체 28.3%'),
    ('귀가 (17~18시)', '14건', '퇴근 혼잡, 지속시간 평균 72분'),
    ('심야 (22시)', ' 8건', '공사·기상 복합 원인'),
]
for i, (time_label, cnt, desc) in enumerate(insight_rows):
    ix = 0.28 + i * 2.38
    add_rect(slide, ix, 5.45, 2.28, 1.00, fill_color=RGBColor(0x16, 0x2A, 0x4A))
    add_rect(slide, ix, 5.45, 0.07, 1.00, fill_color=C_ORANGE)
    add_text(slide, time_label, ix + 0.15, 5.50, 2.05, 0.30,
             font_size=8.5, bold=True, color=C_WHITE)
    add_text(slide, cnt, ix + 0.15, 5.78, 2.05, 0.30,
             font_size=16, bold=True, color=C_ORANGE)
    add_text(slide, desc, ix + 0.15, 6.08, 2.05, 0.30,
             font_size=7.5, color=C_MID_GRAY)

# ────────────────────────────────────────────────────────────
# SLIDE 7 ─ 핵심 혼잡 구간 TOP 5
# ────────────────────────────────────────────────────────────
slide = prs.slides.add_slide(blank_layout)
set_slide_bg(slide, C_DARK_NAVY)
slide_header(slide, '05  핵심 혼잡 구간 TOP 5', '정체 집중 구간 순위 및 특성 분석')

rank_info = []
for i, ((rname, seg), cnt) in enumerate(top_segs):
    seg_rows = [r for r in rows if r['노선'] == rname and r['구간'] == seg]
    avg_len  = sum(float(r['정체길이_km']) for r in seg_rows) / len(seg_rows)
    avg_dur  = sum(int(r['지속시간_분']) for r in seg_rows) / len(seg_rows)
    causes_c = Counter(r['원인'] for r in seg_rows)
    top_cause = causes_c.most_common(1)[0][0]
    rank_info.append((i+1, rname, seg, cnt, round(avg_len,1), round(avg_dur), top_cause))

card_h = 1.02
for rank, rname, seg, cnt, avg_len, avg_dur, top_c in rank_info:
    cy = 1.10 + (rank-1) * (card_h + 0.06)
    add_rect(slide, 0.28, cy, 9.44, card_h, fill_color=RGBColor(0x16, 0x2A, 0x4A))
    # rank badge
    add_rect(slide, 0.28, cy, 0.70, card_h, fill_color=ROUTE_COLORS.get(rname, C_BLUE))
    add_text(slide, f'#{rank}', 0.28, cy + 0.25, 0.70, 0.55,
             font_size=18, bold=True, color=C_WHITE, align=PP_ALIGN.CENTER)

    # route / segment
    add_text(slide, rname, 1.08, cy + 0.05, 2.8, 0.32,
             font_size=9, color=C_MID_GRAY)
    add_text(slide, seg, 1.08, cy + 0.35, 3.2, 0.50,
             font_size=13, bold=True, color=C_WHITE)

    # 지표
    metrics = [
        ('발생 건수', f'{cnt}건'),
        ('평균 정체 길이', f'{avg_len}km'),
        ('평균 지속시간', f'{avg_dur}분'),
        ('주요 원인', top_c),
    ]
    for j, (mlabel, mval) in enumerate(metrics):
        mx = 4.60 + j * 1.27
        add_rect(slide, mx, cy + 0.10, 1.18, 0.80, fill_color=RGBColor(0x0D, 0x1B, 0x2E))
        add_text(slide, mlabel, mx + 0.05, cy + 0.12, 1.08, 0.28,
                 font_size=7.5, color=C_MID_GRAY, align=PP_ALIGN.CENTER)
        add_text(slide, mval, mx + 0.05, cy + 0.40, 1.08, 0.38,
                 font_size=11, bold=True, color=C_ORANGE, align=PP_ALIGN.CENTER)

# 하단 인사이트
add_rect(slide, 0.28, 6.38, 9.44, 0.72, fill_color=RGBColor(0x0A, 0x2A, 0x4A))
add_rect(slide, 0.28, 6.38, 0.07, 0.72, fill_color=C_ORANGE)
add_text(slide,
         '인사이트  경부고속도로 수원IC-안성IC(15건) 및 천안IC-대전IC(14건)가 TOP 2를 차지하며, '
         'TOP 5 구간이 전체 정체의 54.2%를 점유합니다. 해당 구간 집중 관리가 필요합니다.',
         0.43, 6.44, 9.15, 0.62, font_size=9, color=C_WHITE)

# ────────────────────────────────────────────────────────────
# SLIDE 8 ─ 노선별 심각도 매트릭스
# ────────────────────────────────────────────────────────────
slide = prs.slides.add_slide(blank_layout)
set_slide_bg(slide, C_DARK_NAVY)
slide_header(slide, '06  노선별 심각도 매트릭스', '평균 정체 길이 × 평균 지속시간 종합 분석')

add_text(slide, '▌ 노선별 주요 지표 비교',
         0.30, 1.10, 9, 0.35, font_size=11, bold=True, color=C_LIGHT_BLUE)

# 테이블 헤더
headers = ['노선', '발생 건수', '평균 정체\n길이(km)', '최대 정체\n길이(km)',
           '평균 지속\n시간(분)', '심각도 등급']
col_widths = [2.20, 1.30, 1.40, 1.40, 1.40, 1.50]
col_x = [0.28]
for w in col_widths[:-1]:
    col_x.append(col_x[-1] + w)

th = 0.45
ty = 1.55
for j, (hdr, cw, cx) in enumerate(zip(headers, col_widths, col_x)):
    add_rect(slide, cx, ty, cw - 0.03, th, fill_color=C_NAVY)
    add_text(slide, hdr, cx + 0.05, ty + 0.02, cw - 0.12, th - 0.04,
             font_size=9, bold=True, color=C_WHITE, align=PP_ALIGN.CENTER)

# 심각도 계산
def severity(avg_l, avg_d):
    score = avg_l * 0.6 + avg_d / 60 * 0.4
    if score >= 4.5: return '매우 높음', C_RED
    if score >= 3.5: return '높음', C_ORANGE
    if score >= 2.5: return '보통', C_YELLOW
    return '낮음', C_GREEN

route_table = sorted(routes_count.keys(), key=lambda x: -routes_count[x])
for i, r in enumerate(route_table):
    ry = ty + th + i * (th + 0.03)
    bg = RGBColor(0x16, 0x2A, 0x4A) if i % 2 == 0 else RGBColor(0x12, 0x22, 0x3A)
    avg_l = sum(route_lengths[r])/len(route_lengths[r])
    max_l = max(route_lengths[r])
    avg_d = sum(route_durs[r])/len(route_durs[r])
    sev_label, sev_color = severity(avg_l, avg_d)

    row_data = [r, f'{routes_count[r]}건',
                f'{avg_l:.2f}', f'{max_l:.1f}', f'{avg_d:.0f}분', sev_label]
    for j, (val, cw, cx) in enumerate(zip(row_data, col_widths, col_x)):
        add_rect(slide, cx, ry, cw - 0.03, th, fill_color=bg)
        if j == 0:
            add_rect(slide, cx, ry, 0.07, th, fill_color=ROUTE_COLORS[r])
        fc = sev_color if j == 5 else C_WHITE
        fw = 12 if j == 5 else 10
        add_text(slide, val, cx + (0.10 if j == 0 else 0.05), ry + 0.07,
                 cw - 0.15, th - 0.12,
                 font_size=fw, bold=(j in (0, 5)), color=fc,
                 align=PP_ALIGN.CENTER if j != 0 else PP_ALIGN.LEFT)

# 심각도 범례
legend_y = ty + th + len(route_table) * (th + 0.03) + 0.15
add_text(slide, '심각도 등급 기준', 0.28, legend_y, 3, 0.30,
         font_size=9.5, bold=True, color=C_LIGHT_BLUE)
for k, (lbl, lcolor) in enumerate([('매우 높음', C_RED), ('높음', C_ORANGE),
                                     ('보통', C_YELLOW), ('낮음', C_GREEN)]):
    lx = 0.28 + k * 2.38
    add_rect(slide, lx, legend_y + 0.35, 0.22, 0.22, fill_color=lcolor)
    add_text(slide, lbl, lx + 0.28, legend_y + 0.33, 1.8, 0.26,
             font_size=8.5, color=C_WHITE)

# 인사이트
add_rect(slide, 0.28, 6.42, 9.44, 0.72, fill_color=RGBColor(0x0A, 0x2A, 0x4A))
add_rect(slide, 0.28, 6.42, 0.07, 0.72, fill_color=C_ORANGE)
add_text(slide,
         '인사이트  서해안고속도로는 발생 건수 3위임에도 평균 정체 길이(4.22km)와 지속시간(70분)이 높아 '
         '심각도 "높음" 수준입니다. 남해고속도로는 건수 최소이나 평균 지속시간(74분)이 가장 길어 주목이 필요합니다.',
         0.43, 6.48, 9.15, 0.62, font_size=9, color=C_WHITE)

# ────────────────────────────────────────────────────────────
# SLIDE 9 ─ 종합 분석 및 시사점
# ────────────────────────────────────────────────────────────
slide = prs.slides.add_slide(blank_layout)
set_slide_bg(slide, C_DARK_NAVY)
slide_header(slide, '07  종합 분석 및 시사점', '주요 발견사항 및 개선 방향')

findings = [
    (C_BLUE,   '집중도',
     '경부고속도로 단일 노선 40% 집중',
     '경부고속도로 수원IC-천안 구간에 스마트 교통관리 시스템(STMS)\n집중 투자 및 단계적 확대 필요'),
    (C_ORANGE, '원인 다양성',
     '공사·교통량·행사 3개 원인이 전체 59%',
     '사전 공사 일정 분산, 대형 행사 우회 경로 사전 안내 강화\n및 교통량 예측 기반 가변 차로제 도입'),
    (C_GREEN,  '시간대 편중',
     '02~04시 심야·오전 10~13시 최다 발생',
     '심야 공사는 평일 분산 시행, 오전 혼잡은 실시간 전광판\n경보 및 우회도로 유도 시스템 강화'),
    (C_YELLOW, '구간 집중',
     'TOP 5 구간이 전체 정체의 54% 점유',
     '5개 핵심 구간 상시 모니터링 체계 구축, 병목 구간\n확장(차선 추가) 또는 IC 재설계 중·장기 검토'),
    (C_RED,    '지속시간',
     '주말 정체 평균 73분으로 최장 지속',
     '주말 나들이 수요 예보 서비스 강화, 고속도로 예약\n진입제(시범) 도입 검토'),
    (RGBColor(0x8E,0x44,0xAD), '기상 리스크',
     '기상악화 20건, 평균 64분 지속',
     '기상 연계 실시간 속도 제한 자동화, 강우·안개 시\n우선 순찰 및 제설 대응 체계 표준화'),
]

for i, (color, tag, finding, action) in enumerate(findings):
    row = i // 2
    col = i % 2
    cx = 0.28 + col * 4.82
    cy = 1.15 + row * 1.72

    add_rect(slide, cx, cy, 4.62, 1.58, fill_color=RGBColor(0x16, 0x2A, 0x4A))
    add_rect(slide, cx, cy, 0.07, 1.58, fill_color=color)

    # 태그
    add_rect(slide, cx + 0.17, cy + 0.08, 0.70, 0.26, fill_color=color)
    add_text(slide, tag, cx + 0.17, cy + 0.08, 0.70, 0.26,
             font_size=7.5, bold=True, color=C_WHITE, align=PP_ALIGN.CENTER)

    add_text(slide, '▶ ' + finding,
             cx + 0.17, cy + 0.40, 4.25, 0.32,
             font_size=9.5, bold=True, color=C_WHITE)
    add_text(slide, '개선방향  ' + action,
             cx + 0.17, cy + 0.73, 4.30, 0.75,
             font_size=8.5, color=C_MID_GRAY)

# ────────────────────────────────────────────────────────────
# SLIDE 10 ─ 결론 및 제언
# ────────────────────────────────────────────────────────────
slide = prs.slides.add_slide(blank_layout)
set_slide_bg(slide, C_DARK_NAVY)
slide_header(slide, '08  결론 및 제언', '핵심 요약 및 단·중기 권고사항')

# 왼쪽 – 결론 요약
add_text(slide, '■  핵심 결론', 0.28, 1.10, 4.5, 0.35,
         font_size=12, bold=True, color=C_LIGHT_BLUE)

conclusions = [
    '경부고속도로 수원IC-안성IC 구간이 15건으로 가장 빈번한 정체 구간',
    '공사(25건)가 단일 원인 1위이나, 주말 정체(73분)가 최장 지속',
    '오전 10~13시 및 심야 02~04시 집중 — 시간대별 맞춤 대응 필요',
    'TOP 5 구간 집중 관리만으로도 정체 사례의 절반 이상 저감 가능',
    '서해안·남해 노선은 건수 대비 심각도가 높아 우선 개선 대상',
]
for i, txt in enumerate(conclusions):
    cy = 1.55 + i * 0.72
    add_rect(slide, 0.28, cy, 4.60, 0.62, fill_color=RGBColor(0x16, 0x2A, 0x4A))
    add_rect(slide, 0.28, cy, 0.07, 0.62, fill_color=C_BLUE)
    add_text(slide, f'{i+1}', 0.42, cy + 0.10, 0.30, 0.40,
             font_size=12, bold=True, color=C_BLUE, align=PP_ALIGN.CENTER)
    add_text(slide, txt, 0.80, cy + 0.08, 3.98, 0.48,
             font_size=8.5, color=C_WHITE)

# 오른쪽 – 제언
add_text(slide, '■  단·중기 제언', 5.22, 1.10, 4.5, 0.35,
         font_size=12, bold=True, color=C_LIGHT_BLUE)

recs = [
    ('단기', C_GREEN, [
        '심야 공사 일정 분산 시행 (즉시)',
        '대형 행사 전 우회 경로 사전 홍보',
        '수원IC-안성IC 구간 실시간 CCTV 증설',
    ]),
    ('중기', C_ORANGE, [
        '경부 천안-대전 구간 차로 확장 검토',
        '기상 연계 자동 속도 제한 시스템 구축',
        '주말 수요 예측 기반 가변 차로제 도입',
    ]),
    ('장기', C_RED, [
        '스마트 하이웨이(자율주행 특화) 구간 지정',
        '고속도로 예약 진입제 시범 운영',
        '서해안 목감IC-당진IC 병목 IC 재설계',
    ]),
]
for i, (phase, color, items) in enumerate(recs):
    ry = 1.55 + i * 1.70
    add_rect(slide, 5.22, ry, 4.50, 1.60, fill_color=RGBColor(0x16, 0x2A, 0x4A))
    add_rect(slide, 5.22, ry, 0.07, 1.60, fill_color=color)
    add_rect(slide, 5.32, ry + 0.08, 0.65, 0.30, fill_color=color)
    add_text(slide, phase, 5.32, ry + 0.08, 0.65, 0.30,
             font_size=9, bold=True, color=C_WHITE, align=PP_ALIGN.CENTER)
    for j, item in enumerate(items):
        add_text(slide, '• ' + item, 5.42, ry + 0.44 + j * 0.36,
                 4.20, 0.34, font_size=8.5, color=C_WHITE)

# 하단 마무리 바
add_rect(slide, 0, 6.85, 10, 0.65, fill_color=C_NAVY)
add_rect(slide, 0, 6.85, 10, 0.04, fill_color=C_ORANGE)
add_text(slide,
         '본 분석은 더미 데이터 기반으로 작성되었습니다.  |  한국도로공사 교통정보센터  |  2026. 05',
         0.3, 6.92, 9.4, 0.45,
         font_size=9, color=C_MID_GRAY, align=PP_ALIGN.CENTER)

# ── 저장 ────────────────────────────────────────────────────
out_path = os.path.join(os.getcwd(), '노선별_정체구간_분석보고서.pptx')
prs.save(out_path)
print('saved:', out_path)
