from fpdf import FPDF
import os

OUTPUT_PATH = os.path.join(os.path.dirname(__file__), "2026년_3월_팀업무보고서.pdf")
FONT_PATH = "C:/Windows/Fonts/malgun.ttf"
FONT_BOLD_PATH = "C:/Windows/Fonts/malgunbd.ttf"

class ReportPDF(FPDF):
    def header(self):
        self.set_font("Korean", "B", 18)
        self.set_text_color(20, 60, 120)
        self.cell(0, 14, "2026년 3월 팀 업무 보고서", align="C", new_x="LMARGIN", new_y="NEXT")
        self.set_font("Korean", "", 10)
        self.set_text_color(120, 120, 120)
        self.cell(0, 7, "작성일: 2026-03-31  |  작성팀: 도로시설관리팀", align="C", new_x="LMARGIN", new_y="NEXT")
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

    def sub_bullet(self, text, indent=16):
        self.set_text_color(80, 80, 80)
        self.set_font("Korean", "", 10)
        self.set_x(self.l_margin + indent)
        self.cell(5, 6, "-")
        self.multi_cell(0, 6, text)

    def bullet(self, text, indent=8):
        self.set_text_color(40, 40, 40)
        self.set_font("Korean", "", 10.5)
        self.set_x(self.l_margin + indent)
        self.cell(5, 7, "o")
        self.multi_cell(0, 7, text)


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
pdf.cell(0, 8, "① B·C급 균열 구간 정기 보수 공사 완료", new_x="LMARGIN", new_y="NEXT")
pdf.sub_bullet("대상: 2월 조사에서 식별된 B급 11개소, C급 9개소 전체 보수")
pdf.sub_bullet("공사 기간: 3월 11일 ~ 3월 25일 / 야간·주간 병행 시공")
pdf.sub_bullet("전 구간 품질검사 합격, 보수 후 노면 평탄성 지수(IRI) 기준 충족")
pdf.ln(2)

pdf.set_font("Korean", "B", 10.5)
pdf.set_text_color(20, 60, 120)
pdf.set_x(pdf.l_margin + 6)
pdf.cell(0, 8, "② BR-0042 교량 기술자문회의 및 보수 공법 확정", new_x="LMARGIN", new_y="NEXT")
pdf.sub_bullet("3월 5일 외부 기술자문위원 3인 참여 자문회의 개최")
pdf.sub_bullet("최종 공법: 탄소섬유 보강(CFRP) 공법 채택 (내구성·비용 우수)")
pdf.sub_bullet("설계 용역 발주 완료, 4월 착공 목표 일정 확정")
pdf.ln(2)

pdf.set_font("Korean", "B", 10.5)
pdf.set_text_color(20, 60, 120)
pdf.set_x(pdf.l_margin + 6)
pdf.cell(0, 8, "③ 상반기 도로 정기점검 결과 국토교통부 보고", new_x="LMARGIN", new_y="NEXT")
pdf.sub_bullet("3월 31일 마감, 담당 구간 187km 점검 결과 보고서 제출 완료")
pdf.sub_bullet("전체 시설물 양호 비율 91.4%, 전년 대비 3.2%p 개선")
pdf.sub_bullet("국토부 피드백: 교량 점검 항목 보완 요청 수령, 4월 내 재보고 예정")
pdf.ln(5)

# ── 2. 진행 중 이슈 ──────────────────────────────────
pdf.section_title("2. 진행 중 이슈")

pdf.bullet("BR-0042 교량 CFRP 보수 설계 중 문화재 인접 구간 시공 제약 확인")
pdf.sub_bullet("현황: 교량 남측 50m 이내 문화재 보호구역 해당, 공법 일부 수정 필요")
pdf.sub_bullet("조치: 문화재청 협의 공문 발송 완료 (3월 28일), 회신 대기 중")
pdf.sub_bullet("우선순위: 상 / 담당: 이수현 과장 / 착공 일정 최대 2주 지연 가능")
pdf.ln(2)

pdf.bullet("소음 저감 용역 현장 측정 결과 민원 구간 추가 발견")
pdf.sub_bullet("현황: 기존 3개소 외 신규 2개소 소음 기준 초과 확인 (Leq 68dB 이상)")
pdf.sub_bullet("조치: 용역 범위 확대 검토 중, 추가 예산 약 1,200만원 필요 예상")
pdf.sub_bullet("예상 완료: 용역 범위 확정 후 6월 말 기본계획 수립 목표 유지")
pdf.ln(5)

# ── 3. 다음 달 계획 ──────────────────────────────────
pdf.section_title("3. 다음 달 계획 (4월)")

pdf.bullet("BR-0042 교량 문화재청 협의 결과 수령 및 설계 변경 반영 후 착공")
pdf.bullet("국토부 교량 점검 항목 보완 보고서 재제출 (4월 15일 마감)")
pdf.bullet("소음 저감 용역 범위 확대 관련 추가 예산 확보 및 과업지시서 변경")
pdf.bullet("봄철 배수로 준설 및 낙석 방지망 정기 점검 실시 (전 구간)")
pdf.bullet("2분기 시설물 안전점검 계획 수립 및 팀 내 역할 분장")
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
