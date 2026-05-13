---
name: 주간교통량보고서
description: >
  한국도로공사 교통량 Excel 데이터를 분석해 5페이지 A4 PDF 보고서를 만드는 스킬.
  사용자가 "주간 보고서 만들어줘", "교통량 보고서", "교통량 PDF", "xlsx 분석해서 보고서", 
  "주간 교통량", "노선별 분석 보고서" 등을 언급하면 반드시 이 스킬을 사용한다.
  분석 → HTML 생성 → 브라우저 인쇄(PDF) 흐름 전체를 커버한다.
---

# 주간 교통량 보고서 생성 스킬

Excel 교통량 데이터를 분석하고 5페이지 HTML 보고서를 생성한다.
브라우저에서 Ctrl+P → PDF로 저장하는 방식으로 최종 PDF를 만든다.

## 스킬 파일 위치

이 스킬의 리소스는 아래 경로에 있다:
- 분석 스크립트: `scripts/analyze_traffic.py`
- HTML 템플릿: `assets/report_template.html`

## 사전 확인 사항

작업 시작 전 사용자에게 확인한다:
1. **xlsx 파일 위치** — 현재 작업 폴더 또는 지정 경로
2. **주차 표기** — 예: "2026년 4월 1주차"
3. **작성 부서명** — 예: "교통관제센터"
4. **시각화 수준** — 차트+표 혼합(기본) / 텍스트 위주 / 차트 위주

이미 대화에서 답변된 항목은 다시 묻지 않는다.

---

## STEP 1 — Excel 파일 복사 (한글 경로 우회)

Windows에서 한글 경로를 Python subprocess가 올바르게 처리하지 못하는 버그가 있다.
반드시 PowerShell로 파일 객체를 통해 ASCII 경로로 복사한 뒤 분석한다.

```powershell
# xlsx 파일을 찾아 C:\Temp\traffic.xlsx로 복사
$file = (Get-ChildItem "{{xlsx_파일_경로}}" -Filter "*.xlsx")[0]
if (-not (Test-Path "C:\Temp")) { New-Item -ItemType Directory "C:\Temp" }
$file.CopyTo("C:\Temp\traffic.xlsx", $true)
```

파일이 루트 작업 폴더에 없는 경우 `Get-ChildItem "상위폴더" | Where-Object {$_.Name -like "*.xlsx"}` 로 탐색한다.

---

## STEP 2 — 데이터 분석

스킬 폴더의 `scripts/analyze_traffic.py`를 실행한다.
스크립트는 JSON 형태로 분석 결과를 출력한다.

```powershell
python "{{스킬경로}}\scripts\analyze_traffic.py"
```

### 출력 JSON 구조

```json
{
  "period": { "start": "YYYY-MM-DD", "end": "YYYY-MM-DD", "days": 7 },
  "kpi": {
    "total_vol": 2233885,
    "avg_speed": 86.0,
    "congestion_count": 348,
    "surge_count": 630,
    "avg_vol_per_record": 531.9
  },
  "routes": [{"name": "노선명", "vol": 449373, "pct": 20.1, "avg_speed": 80.2, "color": "#10b981"}],
  "vehicles": [{"name": "승용차", "vol": 1383712, "pct": 61.9}],
  "hours": [{"hour": "17시", "avg_vol": 1045, "avg_speed": 74.8}],
  "days": [{"day": "월", "vol": 320677, "pct": 14.4}],
  "congestion_top5": [{"노선": "경부고속도로", "시간대": "19시", "교통량": 3266, "속도": 35}],
  "surge_top5": [{"노선": "중부고속도로", "시간대": "17시", "차종": "승용차", "교통량": 3666}]
}
```

---

## STEP 3 — HTML 보고서 생성

### 출력 폴더 생성

CLAUDE.md 규칙에 따라 새 폴더를 먼저 만든다:

```powershell
New-Item -ItemType Directory -Force -Path "{{작업폴더}}\주간교통량보고서_PDF"
```

### 템플릿 채우기

`assets/report_template.html`을 읽어 `{{플레이스홀더}}`를 분석 결과로 교체한다.

#### 핵심 플레이스홀더 치환표

| 플레이스홀더 | 값 출처 | 형식 예시 |
|---|---|---|
| `{{주차표기}}` | 사용자 입력 | "2026년 4월 1주차" |
| `{{시작일}}` / `{{종료일}}` | period.start/end | "2026.04.01" |
| `{{분석일수}}` | period.days | "7" |
| `{{총교통량_만}}` | kpi.total_vol | "223.4만" (÷10000, 소수점1자리) |
| `{{총교통량_천단위}}` | kpi.total_vol | "2,233,885" (천단위 콤마) |
| `{{평균속도}}` | kpi.avg_speed | "86.0" |
| `{{정체건수}}` | kpi.congestion_count | "348" |
| `{{급증건수}}` | kpi.surge_count | "630" |
| `{{작성부서}}` | 사용자 입력 | "교통관제센터" |
| `{{작성일}}` | 오늘 날짜 | "2026.05.13" |
| `{{노선목록}}` | routes[].name | "경부·영동·서해안·남해·중부 고속도로 (5개 노선)" |
| `{{혼잡노선목록}}` | routes where avg_speed < 82 | "경부(79.9), 영동(80.2)" |

#### 노선별 행 생성 (`{{노선별_행}}`)

최대 교통량 노선을 기준(100%)으로 상대 bar width를 계산한다.

```html
<tr>
  <td><strong>{{노선명}}</strong></td>
  <td>
    <div class="bar-wrap">
      <div class="bar-track">
        <div class="bar-fill" style="width:{{상대비율}}%;background:{{color}}"></div>
      </div>
    </div>
  </td>
  <td class="num">{{vol:,}}</td>
  <td class="center">{{pct}}%</td>
  <td class="center">{{avg_speed}} km/h</td>
</tr>
```

#### 시간대별 행 생성 (`{{시간대별_행}}`) — 상위 7개 시간대

최대 교통량 시간대를 기준(100%)으로 bar width 계산. 판정 기준:
- 1위: `badge-danger` "최대 피크", bar 색 `#dc2626`
- 2~3위: `badge-danger` "피크", bar 색 `#dc2626`
- 4~5위(출근): `badge-warn` "주의", bar 색 `#d97706`
- 나머지: `badge-info` "보통", bar 색 `#3b82f6`

```html
<tr>
  <td class="center"><strong>{{hour}}</strong></td>
  <td><div class="bar-wrap"><div class="bar-track"><div class="bar-fill" style="width:{{pct}}%;background:{{color}}"></div></div></div></td>
  <td class="num">{{avg_vol:,.0f}}대</td>
  <td class="center">{{avg_speed}} km/h</td>
  <td class="center"><span class="badge {{badge_class}}">{{판정}}</span></td>
</tr>
```

#### 요일별 행 생성 (`{{요일별_행}}`)

최대 요일 교통량을 기준(100%)으로 bar width 계산.
토요일: bar 색 `#8b5cf6`, 일요일: `#ef4444`, 평일: `#3b82f6`.
최대 요일에 `badge-info` "최대", 최소 요일에 별도 뱃지 표시.

#### 차종별 행 생성 (`{{차종별_행}}`)

승용차를 기준(100%)으로 상대 bar width 계산.
차종별 색상: 승용차 `#2563eb`, 소형화물 `#10b981`, 중형화물 `#f59e0b`, 대형화물 `#8b5cf6`, 버스 `#ef4444`.

#### 정체 Top5 행 생성 (`{{정체top5_행}}`)

```html
<tr>
  <td class="center"><span class="badge {{badge}}">{{순위}}위</span></td>
  <td><strong>{{노선}}</strong></td>
  <td class="center">{{시간대}}</td>
  <td class="num">{{교통량:,}}</td>
  <td class="center" style="color:var(--red);font-weight:700;">{{속도}} km/h</td>
  <td class="center"><span class="badge badge-danger">극심정체</span></td>
</tr>
```
뱃지: 1위 `badge-danger`, 2~3위 `badge-warn`, 4~5위 `badge-gray`.

#### 급증 Top5 행 생성 (`{{급증top5_행}}`)

`기준 대비` 컬럼: `기준({{avg_vol_per_record:.0f}}) × {{배율:.1f}}배` 형식.
배율 = 해당 교통량 / avg_vol_per_record.

---

## STEP 4 — AI 인사이트 자동 도출 (`{{인사이트_아이템들}}`)

분석 결과에서 아래 기준으로 인사이트 5건을 생성한다.

| 유형 | 도출 조건 | 아이콘 색 | 기호 |
|---|---|---|---|
| 긴급 정체 | 정체 Top1 노선·시간대·교통량·속도 | red | ! |
| 퇴근 급증 | Top3 급증 시간대가 동일 → 집중도 분석 | red | ! |
| 상시 혼잡 노선 | avg_speed < 82 km/h 노선 | orange | ▲ |
| 요일 패턴 | 최대-최소 편차 및 주말 효과 유무 | blue | i |
| 양호 노선 피크 | avg_speed ≥ 88인 노선도 피크 급증 발생 | green | ✓ |

```html
<div class="insight-item">
  <div class="insight-icon {{color}}">{{기호}}</div>
  <div>
    <div class="insight-title">[{{유형}}] {{제목}}</div>
    <div class="insight-desc">{{구체적 수치를 포함한 설명 2~3문장}}</div>
  </div>
</div>
```

---

## STEP 5 — 개선 제언 생성 (`{{액션아이템들}}`)

인사이트에서 도출된 우선순위별 액션 아이템 4~5건:

- **HIGH**: 정체 심각 노선 집중 모니터링, 급증 경보 임계값 재설정
- **MID**: 상시 혼잡 원인 분석, 화물 야간 분산 인센티브
- **LOW**: 주말 패턴 정밀 조사

```html
<div class="action-item {{high|mid|low}}">
  <span class="action-priority">{{HIGH|MID|LOW}}</span>
  <div class="action-text"><strong>{{제목}}</strong> — {{설명}}</div>
</div>
```

---

## STEP 6 — 완료 및 안내

```powershell
# 브라우저로 열기
Start-Process "{{작업폴더}}\주간교통량보고서_PDF\주간_교통량_보고서.html"

# 임시 파일 정리
Remove-Item "C:\Temp\traffic.xlsx" -Force -ErrorAction SilentlyContinue
```

사용자에게 안내:
> 보고서가 브라우저에서 열렸습니다.  
> **Ctrl+P → 대상: PDF로 저장 → 여백: 없음** 으로 저장하시면 됩니다.

---

## 주의사항

- **한글 경로 복사 필수**: PowerShell에서 `[System.IO.File]::Copy()` 또는 문자열 경로 직접 전달은 인코딩 오류 발생. 반드시 `$file.CopyTo()` 방식 사용.
- **CLAUDE.md 규칙**: 출력 파일은 반드시 새 폴더(`주간교통량보고서_PDF`) 안에만 생성.
- **템플릿 경로**: `assets/report_template.html`은 스킬 폴더 기준 상대 경로. 절대 경로로 변환 후 읽기.
- **인사이트는 수치 기반**: 모호한 표현 금지. "경부고속도로 19시 35km/h·3,266대"처럼 구체적 수치 포함.
