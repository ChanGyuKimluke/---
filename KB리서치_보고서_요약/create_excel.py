import openpyxl
from openpyxl.styles import Font, PatternFill, Alignment, Border, Side, colors
from openpyxl.utils import get_column_letter

reports = [
    {
        "번호": 1,
        "제목": "2026 KB 부동산 보고서",
        "분류": "부동산",
        "작성자": "부동산연구팀",
        "발행일": "2026-05-05",
        "요약": (
            "2026년 주택시장 종합 분석 보고서. "
            "① 2025년 주택시장 점검 및 2026년 전망, 주택시장 7대 이슈 진단, "
            "② 2026년 주택 매매·전세시장 전망 설문조사 및 고자산가 투자 성향 분석, "
            "③ 수도권 주택시장 현장 점검, "
            "④ 상업용 부동산시장(오피스·리테일·물류 등) 진단과 2026년 전망 수록."
        ),
        "URL": "https://www.kbfg.com/kbresearch/brand/brandView.do?reportId=2000492",
    },
    {
        "번호": 2,
        "제목": "2025 한국 부자 보고서",
        "분류": "부자",
        "작성자": "황원경 | 김남경 | 김진성 | 강윤정",
        "발행일": "2025-12-14",
        "요약": (
            "창간 15주년 특집을 포함한 한국 부자 종합 보고서. "
            "① [특집] 지난 15년간 부의 관리 환경 변화·부자 수 및 자산 변화·부 축적 노하우 분석, "
            "② 2025년 한국 부자 현황(금융자산·부동산자산 규모), "
            "③ 부자의 자산 포트폴리오·투자 성향·성과·주식 투자 현황, "
            "④ 부자의 미래 투자 방향 및 계획 수록."
        ),
        "URL": "https://www.kbfg.com/kbresearch/brand/brandView.do?reportId=2000551",
    },
    {
        "번호": 3,
        "제목": "2025 KB골든라이프 보고서",
        "분류": "골든라이프",
        "작성자": "황원경 | 김남경 | 강윤정",
        "발행일": "2025-09-28",
        "요약": (
            "주제: 한국인의 노후준비와 집의 의미. "
            "① 노후생활 준비 현황·노후 이미지와 롤모델·노후생활 변화 방향, "
            "② 경제적 노후준비 시기·정도 및 연금 보유 현황, "
            "③ 한국 vs. 글로벌 노후 인식 비교(나이·은퇴·노후 인식), "
            "④ 주택연금·다운사이징 등 부동산의 노후자금 역할, "
            "⑤ 노후 거주지 및 시니어전용주택 선택 니즈, "
            "⑥ 에이징 인 플레이스(AIP) 경향 진단 및 주택 개조 분석."
        ),
        "URL": "https://www.kbfg.com/kbresearch/brand/brandView.do?reportId=2000544",
    },
    {
        "번호": 4,
        "제목": "2025 한국 반려동물 보고서",
        "분류": "반려동물",
        "작성자": "황원경 | 김남경 | 강윤정",
        "발행일": "2025-06-29",
        "요약": (
            "한국 반려동물 양육 현황 및 트렌드 종합 보고서. "
            "① 반려동물 양육 현황·선호 품종·펫티켓 성숙도, "
            "② 반려동물 웰니스(영양·운동·건강검진·여가활동), "
            "③ 양육 경험·만족도·지속 의향 분석, "
            "④ 입양·양육·치료·장례 등 생애 전 주기 지출 규모, "
            "⑤ 반려동물 보험 가입 실태, "
            "⑥ [이슈] 펫로스증후군 관리 및 반려동물 비만 관리 대응 방안."
        ),
        "URL": "https://www.kbfg.com/kbresearch/brand/brandView.do?reportId=2000531",
    },
    {
        "번호": 5,
        "제목": "2025 KB 부동산 보고서",
        "분류": "부동산",
        "작성자": "부동산연구팀",
        "발행일": "2025-03-16",
        "요약": (
            "2025년 주택시장 종합 분석 보고서. "
            "① 2024년 주택시장 점검 및 2025년 전망, 주택시장 7대 이슈 진단, "
            "② 2025년 주택 매매·전세시장 전망 설문조사 및 고자산가 투자 성향 분석, "
            "③ 수도권 주택시장 현장 점검, "
            "④ 상업용 부동산시장(오피스·리테일·물류 등) 2024년 진단과 2025년 전망 수록."
        ),
        "URL": "https://www.kbfg.com/kbresearch/brand/brandView.do?reportId=2000524",
    },
]

wb = openpyxl.Workbook()
ws = wb.active
ws.title = "KB 브랜드보고서 요약"

# 헤더 설정
headers = ["번호", "제목", "분류", "작성자", "발행일", "요약", "URL"]
header_fill = PatternFill(start_color="003087", end_color="003087", fill_type="solid")
header_font = Font(name="맑은 고딕", bold=True, color="FFFFFF", size=11)
thin = Side(border_style="thin", color="CCCCCC")
border = Border(left=thin, right=thin, top=thin, bottom=thin)

for col_idx, header in enumerate(headers, start=1):
    cell = ws.cell(row=1, column=col_idx, value=header)
    cell.font = header_font
    cell.fill = header_fill
    cell.alignment = Alignment(horizontal="center", vertical="center", wrap_text=True)
    cell.border = border

# 데이터 행 설정
row_fills = [
    PatternFill(start_color="EEF4FF", end_color="EEF4FF", fill_type="solid"),
    PatternFill(start_color="FFFFFF", end_color="FFFFFF", fill_type="solid"),
]
data_font = Font(name="맑은 고딕", size=10)

for row_idx, report in enumerate(reports, start=2):
    alt_fill = row_fills[(row_idx) % 2]
    row_data = [
        report["번호"],
        report["제목"],
        report["분류"],
        report["작성자"],
        report["발행일"],
        report["요약"],
        report["URL"],
    ]
    for col_idx, value in enumerate(row_data, start=1):
        cell = ws.cell(row=row_idx, column=col_idx, value=value)
        cell.font = data_font
        cell.fill = alt_fill
        cell.border = border
        cell.alignment = Alignment(
            horizontal="center" if col_idx in (1, 3, 5) else "left",
            vertical="center",
            wrap_text=True,
        )

# 열 너비 설정
col_widths = [6, 30, 12, 30, 14, 80, 60]
for col_idx, width in enumerate(col_widths, start=1):
    ws.column_dimensions[get_column_letter(col_idx)].width = width

# 행 높이 설정
ws.row_dimensions[1].height = 25
for row_idx in range(2, len(reports) + 2):
    ws.row_dimensions[row_idx].height = 90

# 틀 고정 (헤더 고정)
ws.freeze_panes = "A2"

output_path = r"C:\Users\L2404161\Desktop\도로공사_바이브코딩\KB리서치_보고서_요약\KB브랜드보고서_최근5개_요약.xlsx"
wb.save(output_path)
print(f"저장 완료: {output_path}")
