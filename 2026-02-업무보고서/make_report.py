from fpdf import FPDF
import os

OUTPUT_PATH = os.path.join(os.path.dirname(__file__), "2026년_2월_팀업무보고서.pdf")
FONT_PATH = "C:/Windows/Fonts/malgun.ttf"
FONT_BOLD_PATH = "C:/Windows/Fonts/malgunbd.ttf"

class ReportPDF(FPDF):
    def header(self):
        self.set_font("Korean", "B", 18)
        self.set_text_color(20, 60, 120)
        self.cell(0, 14, "2026년 2월 팀 업무 보고서", align="C", new_x="LMARGIN", new_y="NEXT")
        self.set_font("Korean", "", 10)
        self.set_text_color(120, 120, 120)
        self.cell(0, 7, "작성일: 2026-02-28  |  작성팀: 도로시설관리팀", align="C", new_x="LMARGIN", new_y="NEXT")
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
pdf.cell(0, 8, "① BR-0042 교량 정밀안전진단 착수 및 중간보고", new_x="LMARGIN", new_y="NEXT")
pdf.sub_bullet("국도 23호선 O교량 정밀안전진단 용역 착수 (2월 6일 착수회의)")
pdf.sub_bullet("현장 조사 1차 완료, 균열·부식·처짐 계측 데이터 수집")
pdf.sub_bullet("중간보고: 2월 14일, 주요 결함 4개소 확인 / 보수 방안 협의 중")
pdf.ln(2)

pdf.set_font("Korean", "B", 10.5)
pdf.set_text_color(20, 60, 120)
pdf.set_x(pdf.l_margin + 6)
pdf.cell(0, 8, "② 봄철 대비 도로 균열 선제 조사 실시", new_x="LMARGIN", new_y="NEXT")
pdf.sub_bullet("전 담당 구간(총 187km) 순회 점검 완료 (2월 10일 ~ 2월 21일)")
pdf.sub_bullet("균열 발생 구간 23개소 식별, 등급별 분류(A급 3, B급 11, C급 9)")
pdf.sub_bullet("A급 3개소 긴급 패칭 완료, B·C급 3월 정기 보수 일정 수립")
pdf.ln(2)

pdf.set_font("Korean", "B", 10.5)
pdf.set_text_color(20, 60, 120)
pdf.set_x(pdf.l_margin + 6)
pdf.cell(0, 8, "③ 팀원 교통안전 전문교육 이수", new_x="LMARGIN", new_y="NEXT")
pdf.sub_bullet("일시: 2026년 2월 20일 / 대상: 팀원 전원 9명")
pdf.sub_bullet("교육기관: 한국도로공사 안전교육원 (8시간 과정)")
pdf.sub_bullet("이수율 100% 달성, 수료증 취득 및 인사팀 제출 완료")
pdf.ln(5)

# ── 2. 진행 중 이슈 ──────────────────────────────────
pdf.section_title("2. 진행 중 이슈")

pdf.bullet("BR-0042 교량 보수 공법 선정 지연")
pdf.sub_bullet("현황: 정밀진단 결과 탄소섬유 보강 vs 강재 덧붙임 공법 의견 상충")
pdf.sub_bullet("조치: 외부 기술자문위원회 검토 요청 (3월 초 자문회의 예정)")
pdf.sub_bullet("우선순위: 상 / 담당: 이수현 과장")
pdf.ln(2)

pdf.bullet("소음 저감 용역 착수 지연 (예산 배정 지연)")
pdf.sub_bullet("현황: 2월 착수 목표였으나 예산 배정이 3월로 연기됨")
pdf.sub_bullet("조치: 재무팀 협의 완료, 3월 2주차 착수 확정 / 업체 선정 완료")
pdf.sub_bullet("예상 완료: 6월 말 기본계획 수립 목표 유지")
pdf.ln(5)

# ── 3. 다음 달 계획 ──────────────────────────────────
pdf.section_title("3. 다음 달 계획 (3월)")

pdf.bullet("BR-0042 교량 기술자문회의 개최 및 보수 공법 최종 확정")
pdf.bullet("B·C급 균열 구간 23개소 정기 보수 공사 착수 (3월 중순 예정)")
pdf.bullet("소음 저감 타당성 검토 용역 착수 및 현장 소음 측정 실시")
pdf.bullet("상반기 도로 정기점검 결과 국토교통부 보고 (3월 31일 마감)")
pdf.bullet("제설 장비 동절기 운용 종료 및 정기 정비·창고 입고")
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
