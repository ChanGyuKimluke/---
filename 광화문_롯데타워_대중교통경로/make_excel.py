import openpyxl
from openpyxl.styles import Font, PatternFill, Alignment, Border, Side
from openpyxl.utils import get_column_letter

routes = [
    {
        "순위": 1, "구분": "최적", "소요시간": "37분", "도착시각": "17:47", "요금": "1,750원",
        "교통수단": "지하철",
        "경로요약": "5호선 → 2호선 환승",
        "세부경로": "광화문역(5호선, 17:10 하남검단산행) → 종로3가역 환승 → 을지로4가역 환승(2호선) → 잠실역",
        "이동수단별시간": "5호선 3분 + 도보 3분 + 2호선 23분 + 도보 2분",
        "환승횟수": 1
    },
    {
        "순위": 2, "구분": "최소환승", "소요시간": "42분", "도착시각": "17:47", "요금": "1,650원",
        "교통수단": "지하철",
        "경로요약": "도보 → 2호선",
        "세부경로": "도보 이동 → 을지로입구역(2호선, 17:18 내선순환) → 잠실역",
        "이동수단별시간": "도보 13분 + 2호선 26분 + 도보 2분",
        "환승횟수": 0
    },
    {
        "순위": 3, "구분": "", "소요시간": "41분", "도착시각": "17:53", "요금": "1,750원",
        "교통수단": "버스+지하철",
        "경로요약": "지선버스 → 2호선",
        "세부경로": "광화문역6번출구(7019번) → 시청역 → 2호선 환승 → 잠실역",
        "이동수단별시간": "도보 1분 + 지선버스 3분 + 도보 5분 + 2호선 28분 + 도보 2분",
        "환승횟수": 1
    },
    {
        "순위": 4, "구분": "", "소요시간": "42분", "도착시각": "17:50", "요금": "1,750원",
        "교통수단": "버스+지하철",
        "경로요약": "간선버스 → 2호선",
        "세부경로": "광화문역6번출구(600, 602번) → 시청역 → 2호선 환승 → 잠실역",
        "이동수단별시간": "도보 1분 + 간선버스 2분 + 도보 5분 + 2호선 28분 + 도보 2분",
        "환승횟수": 1
    },
    {
        "순위": 5, "구분": "", "소요시간": "42분", "도착시각": "17:59", "요금": "1,750원",
        "교통수단": "버스+지하철",
        "경로요약": "간선버스 → 2호선",
        "세부경로": "광화문역6번출구.광화문빌딩(700번) → 시청역 → 2호선 환승 → 잠실역",
        "이동수단별시간": "도보 1분 + 간선버스 3분 + 도보 6분 + 2호선 27분 + 도보 2분",
        "환승횟수": 1
    },
    {
        "순위": 6, "구분": "", "소요시간": "51분", "도착시각": "18:01", "요금": "1,750원",
        "교통수단": "지하철+버스",
        "경로요약": "5호선 → 간선버스",
        "세부경로": "광화문역(5호선) → 어린이대공원후문.아차산역 중앙(320, 303번) → 잠실역.잠실대교남단",
        "이동수단별시간": "5호선 23분 + 도보 4분 + 간선버스 18분 + 도보 3분",
        "환승횟수": 1
    },
    {
        "순위": 7, "구분": "", "소요시간": "51분", "도착시각": "18:01", "요금": "3,200원",
        "교통수단": "지하철+버스",
        "경로요약": "5호선 → 직행좌석버스 2회",
        "세부경로": "광화문역(5호선) → 광진청소년센터(1113, 9304번) → 테크노마트앞.강변역(5600, 1650번) → 잠실역",
        "이동수단별시간": "5호선 25분 + 도보 6분 + 직행좌석 5분 + 도보 1분 + 직행좌석 8분 + 도보 3분",
        "환승횟수": 2
    },
    {
        "순위": 8, "구분": "", "소요시간": "52분", "도착시각": "18:02", "요금": "1,750원",
        "교통수단": "지하철+버스",
        "경로요약": "5호선 → 간선버스",
        "세부경로": "광화문역(5호선) → 군자역7번출구(422번) → 잠실역.잠실대교남단",
        "이동수단별시간": "5호선 20분 + 도보 4분 + 간선버스 22분 + 도보 3분",
        "환승횟수": 1
    },
    {
        "순위": 9, "구분": "", "소요시간": "53분", "도착시각": "17:59", "요금": "1,750원",
        "교통수단": "버스+지하철",
        "경로요약": "간선버스 → 2호선",
        "세부경로": "광화문역(중) 중앙(370번) → 충정로역 → 2호선 환승 → 잠실역",
        "이동수단별시간": "도보 1분 + 간선버스 13분 + 도보 4분 + 2호선 29분 + 도보 2분",
        "환승횟수": 1
    },
    {
        "순위": 10, "구분": "", "소요시간": "57분", "도착시각": "18:10", "요금": "1,750원",
        "교통수단": "지하철+버스",
        "경로요약": "5호선 → 9호선 → 지선버스",
        "세부경로": "광화문역(5호선) → 여의도역(9호선 급행) → 석촌호수.한솔병원 중앙(2311, 2412번) → 잠실역.롯데월드몰",
        "이동수단별시간": "5호선 12분 + 도보 1분 + 9호선 29분 + 도보 7분 + 지선버스 3분 + 도보 2분",
        "환승횟수": 2
    },
    {
        "순위": 11, "구분": "", "소요시간": "58분", "도착시각": "18:08", "요금": "1,750원",
        "교통수단": "지하철+버스",
        "경로요약": "5호선 → 지선버스",
        "세부경로": "광화문역(5호선) → 군자역7번출구(3216번) → 잠실역1번.11번출구",
        "이동수단별시간": "5호선 20분 + 도보 4분 + 지선버스 27분 + 도보 3분",
        "환승횟수": 1
    },
    {
        "순위": 12, "구분": "", "소요시간": "59분", "도착시각": "18:05", "요금": "1,750원",
        "교통수단": "지하철+버스",
        "경로요약": "5호선 → 9호선 → 간선버스",
        "세부경로": "광화문역(5호선) → 여의도역(9호선 급행) → 석촌호수.한솔병원 중앙(422, 320번) → 잠실역.롯데월드몰",
        "이동수단별시간": "5호선 12분 + 도보 1분 + 9호선 29분 + 도보 7분 + 간선버스 3분 + 도보 2분",
        "환승횟수": 2
    },
    {
        "순위": 13, "구분": "", "소요시간": "59분", "도착시각": "18:12", "요금": "1,750원",
        "교통수단": "지하철+버스",
        "경로요약": "5호선 → 9호선 → 마을버스",
        "세부경로": "광화문역(5호선) → 여의도역(9호선 급행) → 석촌역4번출구(송파01번) → 잠실역2번출구",
        "이동수단별시간": "5호선 12분 + 도보 1분 + 9호선 29분 + 도보 4분 + 마을버스 5분 + 도보 1분",
        "환승횟수": 2
    },
]

wb = openpyxl.Workbook()
ws = wb.active
ws.title = "광화문→롯데월드타워 경로"

# 색상 정의
header_fill = PatternFill(start_color="1F3864", end_color="1F3864", fill_type="solid")
best_fill = PatternFill(start_color="E2EFDA", end_color="E2EFDA", fill_type="solid")
transfer_fill = PatternFill(start_color="DEEAF1", end_color="DEEAF1", fill_type="solid")
alt_fill = PatternFill(start_color="F2F2F2", end_color="F2F2F2", fill_type="solid")

header_font = Font(name="맑은 고딕", bold=True, color="FFFFFF", size=11)
title_font = Font(name="맑은 고딕", bold=True, size=14)
bold_font = Font(name="맑은 고딕", bold=True, size=10)
normal_font = Font(name="맑은 고딕", size=10)

thin = Side(style='thin', color="BFBFBF")
border = Border(left=thin, right=thin, top=thin, bottom=thin)
center = Alignment(horizontal="center", vertical="center", wrap_text=True)
left_align = Alignment(horizontal="left", vertical="center", wrap_text=True)

# 제목행
ws.merge_cells("A1:J1")
ws["A1"] = "광화문역(5호선) → 롯데월드타워  대중교통 경로 검색 결과"
ws["A1"].font = title_font
ws["A1"].alignment = Alignment(horizontal="center", vertical="center")
ws["A1"].fill = PatternFill(start_color="1F3864", end_color="1F3864", fill_type="solid")
ws["A1"].font = Font(name="맑은 고딕", bold=True, size=14, color="FFFFFF")
ws.row_dimensions[1].height = 35

# 부제목
ws.merge_cells("A2:J2")
ws["A2"] = "출발: 광화문역 5호선  /  도착: 롯데월드타워 (서울 송파구 올림픽로 300)  /  검색일시: 2026-05-12 오후 5시 기준"
ws["A2"].font = Font(name="맑은 고딕", size=10, italic=True, color="595959")
ws["A2"].alignment = Alignment(horizontal="center", vertical="center")
ws.row_dimensions[2].height = 20

# 헤더행
headers = ["순위", "구분", "소요시간", "도착시각", "요금", "주요교통수단", "경로요약", "세부경로", "이동수단별 소요시간", "환승횟수"]
col_widths = [6, 8, 10, 10, 10, 12, 20, 55, 40, 10]

for col_idx, (header, width) in enumerate(zip(headers, col_widths), start=1):
    cell = ws.cell(row=3, column=col_idx, value=header)
    cell.font = header_font
    cell.fill = PatternFill(start_color="2E75B6", end_color="2E75B6", fill_type="solid")
    cell.alignment = center
    cell.border = border
    ws.column_dimensions[get_column_letter(col_idx)].width = width

ws.row_dimensions[3].height = 22

# 데이터 행
for row_idx, r in enumerate(routes, start=4):
    values = [
        r["순위"],
        r["구분"],
        r["소요시간"],
        r["도착시각"],
        r["요금"],
        r["교통수단"],
        r["경로요약"],
        r["세부경로"],
        r["이동수단별시간"],
        r["환승횟수"],
    ]

    if r["구분"] == "최적":
        fill = best_fill
    elif r["구분"] == "최소환승":
        fill = transfer_fill
    elif row_idx % 2 == 0:
        fill = alt_fill
    else:
        fill = PatternFill(fill_type=None)

    for col_idx, val in enumerate(values, start=1):
        cell = ws.cell(row=row_idx, column=col_idx, value=val)
        cell.font = bold_font if r["구분"] in ("최적", "최소환승") else normal_font
        cell.fill = fill
        cell.border = border
        cell.alignment = center if col_idx in (1, 2, 3, 4, 5, 6, 10) else left_align

    ws.row_dimensions[row_idx].height = 40

# 범례
ws.merge_cells(f"A{len(routes)+5}:J{len(routes)+5}")
ws[f"A{len(routes)+5}"] = "※ 범례:  초록 배경 = 최적 경로  /  파란 배경 = 최소환승 경로  /  요금은 기후동행카드 미적용 기준 (T-money 현금 기준)"
ws[f"A{len(routes)+5}"].font = Font(name="맑은 고딕", size=9, italic=True, color="595959")
ws[f"A{len(routes)+5}"].alignment = Alignment(horizontal="left", vertical="center")

# 열 고정
ws.freeze_panes = "A4"

output_path = r"C:\Users\L2404161\Desktop\도로공사_바이브코딩\광화문_롯데타워_대중교통경로\광화문_롯데월드타워_대중교통경로.xlsx"
wb.save(output_path)
print(f"저장 완료: {output_path}")
