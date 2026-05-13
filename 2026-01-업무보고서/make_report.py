from fpdf import FPDF
import os

OUTPUT_PATH = os.path.join(os.path.dirname(__file__), "2026년_1월_팀업무보고서.pdf")
FONT_PATH = "C:/Windows/Fonts/malgun.ttf"
FONT_BOLD_PATH = "C:/Windows/Fonts/malgunbd.ttf"

class ReportPDF(FPDF):
    def header(self):
        self.set_font("Korean", "B", 18)
        self.set_text_color(20, 60, 120)
        self.cell(0, 14, "2026년 1월 팀 업무 보고서", align="C", new_x="LMARGIN", new_y="NEXT")
        self.set_font("Korean", "", 10)
        self.set_text_color(120, 120, 120)
        self.cell(0, 7, "작성일: 2026-01-31  |  작성팀: 도로시설관리팀", align="C", new_x="LMARGIN", new_y="NEXT")
        self.set_draw_color(20, 60, 120)
        self.set_line_width(0.8)
        self.line(self.l_margin, self.get_y() + 2, self.w - self.r_margin, self.get_y() + 2)
        self.ln(8)

    def footer(self):
        self.set_y(-15)
        self.set_font("Korean", "", 9)
        self.set_text_color(160, 160, 160)
        self.cell(0, 10, f"- {self.page_no()} -", align="C")

    def section_title(self, title):
        self.set_fill_color(20, 60, 120)
        self.set_text_color(255, 255, 255)
        self.set_font("Korean", "B", 12)
        self.cell(0, 9, f"  {title}", fill=True, new_x="LMARGIN", new_y="NEXT")
        self.ln(3)

    def body_text(self, text, indent=6):
        self.set_text_color(40, 40, 40)
        self.set_font("Korean", "", 10.5)
        self.set_x(self.l_margin + indent)
        self.multi_cell(0, 7, text)
        self.ln(1)

    def bullet(self, text, indent=8):
        self.set_text_color(40, 40, 40)
        self.set_font("Korean", "", 10.5)
        x = self.l_margin + indent
        self.set_x(x)
        self.cell(5, 7, chr(149))
        self.multi_cell(0, 7, text)

    def sub_bullet(self, text, indent=16):
        self.set_text_color(80, 80, 80)
        self.set_font("Korean", "", 10)
        self.set_x(self.l_margin + indent)
        self.cell(5, 6, "-")
        self.multi_cell(0, 6, text)


pdf = ReportPDF()
pdf.add_font("Korean", "", FONT_PATH)
pdf.add_font("Korean", "B", FONT_BOLD_PATH)
pdf.add_page()
pdf.set_auto_page_break(auto=True, margin=18)

# ── 1. 이번 달 주요 업무 ──────────────────────────────
pdf.section_title("1. 이번 달 주요 업무 (3가지)")

pdf.set_font("Korean", "B", 10.5)
pdf.set_text_color(20, 60, 120)
pdf.set_x(pdf.l_margin + 6)
pdf.cell(0, 8, "① 국도 17호선 균열 구간 긴급 보수 완료", new_x="LMARGIN", new_y="NEXT")
pdf.sub_bullet("총 연장 2.3km 구간 아스팔트 재포장 및 노면 평탄화 작업 완료")
pdf.sub_bullet("시공 기간: 1월 6일 ~ 1월 17일 (야간 작업 병행)")
pdf.sub_bullet("품질검사 합격률 100% 확인, 준공 서류 제출 완료")
pdf.ln(2)

pdf.set_font("Korean", "B", 10.5)
pdf.set_text_color(20, 60, 120)
pdf.set_x(pdf.l_margin + 6)
pdf.cell(0, 8, "② 터널 조명 설비 교체 및 전기 안전점검", new_x="LMARGIN", new_y="NEXT")
pdf.sub_bullet("대상: 3개 터널(남산·청계·북한산) LED 조명 180개 교체")
pdf.sub_bullet("전기안전공사 합동 정기점검 실시, 지적사항 2건 즉시 조치")
pdf.sub_bullet("교체 후 에너지 소비량 전월 대비 22% 절감 효과 확인")
pdf.ln(2)

pdf.set_font("Korean", "B", 10.5)
pdf.set_text_color(20, 60, 120)
pdf.set_x(pdf.l_margin + 6)
pdf.cell(0, 8, "③ 동절기 제설 장비 운용 및 제설 작업 수행", new_x="LMARGIN", new_y="NEXT")
pdf.sub_bullet("제설차 12대, 살포기 8대 24시간 2교대 운용 체계 유지")
pdf.sub_bullet("폭설 3회(1/11·1/19·1/27) 대응 완료, 도로 통제 Zero 달성")
pdf.sub_bullet("제설제(염화칼슘) 사용량: 18.4톤, 예산 범위 내 집행")
pdf.ln(5)

# ── 2. 진행 중 이슈 ──────────────────────────────────
pdf.section_title("2. 진행 중 이슈")

pdf.bullet("교량 신축이음장치 노후화 (관리번호 BR-0042)")
pdf.sub_bullet("현황: 국도 23호선 O교량 신축이음 파손 확인, 임시 패칭 조치 완료")
pdf.sub_bullet("조치: 정밀안전진단 용역 발주 준비 중 (2월 초 착수 예정)")
pdf.sub_bullet("우선순위: 상 / 담당: 김민준 대리")
pdf.ln(2)

pdf.bullet("민원 다발 구간 소음 저감 대책 수립 필요")
pdf.sub_bullet("현황: 주거 인접 구간 3개소 소음 민원 누적 (월 평균 11건)")
pdf.sub_bullet("조치: 방음벽 설치 타당성 검토 용역 협의 중, 예산 반영 요청")
pdf.sub_bullet("예상 완료: 2분기 내 기본계획 수립 목표")
pdf.ln(5)

# ── 3. 다음 달 계획 ──────────────────────────────────
pdf.section_title("3. 다음 달 계획 (2월)")

pdf.bullet("BR-0042 교량 정밀안전진단 착수 및 중간보고 (2월 14일 예정)")
pdf.bullet("봄철 도로 파손 대비 선제적 균열 조사 실시 (전 담당 구간)")
pdf.bullet("소음 저감 타당성 검토 용역사 선정 및 착수회의")
pdf.bullet("상반기 도로 정기점검 계획 수립 및 국토부 보고")
pdf.bullet("팀원 교통안전 전문교육 이수 (2월 20일, 외부 기관 위탁)")
pdf.ln(6)

# ── 하단 서명란 ─────────────────────────────────────
pdf.set_draw_color(180, 180, 180)
pdf.set_line_width(0.3)
y = pdf.get_y()
col_w = (pdf.w - pdf.l_margin - pdf.r_margin) / 3
for i in range(3):
    x = pdf.l_margin + i * col_w
    pdf.rect(x, y, col_w, 20)
    pdf.set_font("Korean", "", 9)
    pdf.set_text_color(100, 100, 100)
    labels = ["작 성", "검 토", "승 인"]
    pdf.set_xy(x, y + 2)
    pdf.cell(col_w, 6, labels[i], align="C")

pdf.output(OUTPUT_PATH)
print(f"PDF 생성 완료: {OUTPUT_PATH}")
