# PRD — 한국도로공사 교통량 모니터링 대시보드

| 항목 | 내용 |
|------|------|
| 버전 | v1.0 |
| 작성일 | 2026-05-11 |
| 참조 | BRD v1.0 |
| 구현 파일 | `교통량_대시보드.html` (단일 파일, 421줄) |
| 상태 | Draft |

---

## 1. 제품 개요

Chart.js 기반 단일 HTML 파일 대시보드. 서버 불필요, 브라우저에서 직접 오픈.  
외부 의존: `chart.js@4.4.0`, `chartjs-plugin-datalabels@2.2.0` (CDN).

---

## 2. 파일 구조

```
교통량_대시보드.html
├── <head>
│   ├── Chart.js CDN (line 7–8)
│   └── <style> CSS 전체 (line 9–90)
├── <body>
│   ├── <header> 로고 + 타이틀 + 날짜 배지 + 현재시각 (line 93–105)
│   ├── .filter-panel 필터 패널 (line 107–143)
│   ├── .kpi-row KPI 카드 4개 (line 145–150)
│   ├── .charts-top 차트 상단 2개 (line 152–167)
│   ├── .charts-mid 차트 중단 2개 (line 169–184)
│   └── .bottom-grid 테이블 + 경보 (line 186–207)
└── <script>
    ├── RAW_DATA 배열 (line 208) ← 매우 긴 한 줄, 전체 원시 데이터
    ├── 상수 정의 (line 209–214)
    ├── 유틸·필터 함수 (line 215–225)
    ├── KPI / 차트 / 테이블 / 경보 빌드 함수 (line 226–409)
    ├── render() 통합 렌더 함수 (line 385–409)
    ├── resetFilters() (line 410–416)
    └── updateClock() (line 417)
```

---

## 3. 데이터 구조

### 3.1 RAW_DATA 레코드 스키마

```js
{
  "노선":    string,   // "경부고속도로" | "영동고속도로" | "서해안고속도로" | "남해고속도로" | "중부고속도로"
  "요일":    string,   // "월" | "화" | "수" | "목" | "금" | "토" | "일"
  "시간대":  string,   // "00시" ~ "23시"  ← getHourInt()로 parseInt 파싱
  "총교통량": number,  // 해당 시간대 통과 차량 수 (대)
  "평균속도": number,  // km/h
  // 차종별 필드는 buildType()에서 집계 (필드명은 RAW_DATA 내부 확인 필요)
}
```

### 3.2 상수

```js
HOUR_LABELS  // ["00시", "01시", ..., "23시"]  (line 209)
ROUTE_COLORS // { 노선명: 색상코드 }  (line 210)
DAY_ORDER    // ["월","화","수","목","금","토","일"]  (line 211)
```

---

## 4. 필터 로직

### 4.1 상태 (DOM에서 직접 읽음)

| 상태 | 읽는 방법 |
|------|-----------|
| 선택된 노선 | `#routeChips .chip.active` 의 `data-val` |
| 시작 시간 | `#hourFrom` select value (0~23 정수) |
| 종료 시간 | `#hourTo` select value (0~23 정수) |
| 선택된 요일 | `#dayChips .chip.active` 의 `data-val` |

### 4.2 `filtered()` 함수 (line 216)

```
RAW_DATA를 순회하며 아래 조건이 모두 true인 레코드만 반환:
  1. 노선 = "ALL"  OR  r["노선"] === 선택된노선
  2. getHourInt(r["시간대"]) >= hourFrom  AND  <= hourTo
  3. 요일 = "ALL"  OR  r["요일"] === 선택된요일
```

### 4.3 `filteredByType()` 함수 (line 222)

노선 필터만 적용 (시간대·요일 필터 제외) → 차종 도넛 차트 전용.

---

## 5. 기능 요구사항

### 5.1 KPI 카드 (`updateKPI`, line 226)

| 카드 | ID | 계산식 |
|------|----|--------|
| 총 교통량 | `#kpiTotal` | `sum(data["총교통량"])` |
| 평균 속도 | `#kpiSpeed` | `avg(data["평균속도"]).toFixed(1)` + " km/h" |
| 정체 구간 | `#kpiCongestion` | `data.filter(r => r["평균속도"] < 60).length` |
| 급증 경보 | `#kpiAlert` | `data.filter(r => r["총교통량"] >= avgByHour[r["시간대"]] * 1.5).length` |

`avgByHour`: 시간대별 교통량 평균 맵. filtered() 데이터 기준으로 계산.

---

### 5.2 시간대별 교통량 차트 (`buildHourly`, line 241)

- 타입: Chart.js 콤보 (bar + line)
- Canvas: `#hourlyChart`
- X축: `HOUR_LABELS` (00시~23시)
- 막대(좌 Y축): 시간대별 `총교통량` 평균
- 꺾은선(우 Y축): 시간대별 `평균속도` 평균
- 입력: `filtered()` 결과

---

### 5.3 차종별 도넛 차트 (`buildType`, line 289)

- 타입: Chart.js doughnut
- Canvas: `#typeChart`
- 집계: 차종별 필드를 키로 묶어 합산
- 툴팁: `"차종명: N대 (X.X%)"`
- 입력: `filteredByType()` 결과 (시간대·요일 필터 미적용)

---

### 5.4 요일별 교통량 바 차트 (`buildDaily`, line 306)

- 타입: Chart.js bar
- Canvas: `#dailyChart`
- X축: `DAY_ORDER` (월~일)
- Y축: 요일별 `총교통량` 합계
- 색상: 토 = `rgba(139,92,246,.7)`, 일 = `rgba(239,68,68,.7)`, 평일 = `rgba(59,130,246,.6)`
- 입력: `filtered()` 결과

---

### 5.5 노선별 가로 바 차트 (`buildRoute`, line 323)

- 타입: Chart.js bar (indexAxis: 'y')
- Canvas: `#routeChart`
- Y축: 5개 노선명 축약 (고속도로 제거)
- X축: 노선별 `총교통량` 합계
- 색상: `ROUTE_COLORS` 매핑
- 입력: `filtered()` 결과

---

### 5.6 정체 Top5 테이블 (`buildTable`, line 342)

- 대상: `filtered()` 결과를 `평균속도` 오름차순 정렬 후 상위 5건
- tbody ID: `#congestionTable`
- 컬럼: 순위 뱃지 / 노선 / 시간대 / 요일 / 교통량(대) / 평균속도
- 순위 뱃지: 1위 `.rank-1`(빨강), 2위 `.rank-2`(주황), 3위 `.rank-3`(노랑), 4~5위 `.rank-4~5`(회색)
- 속도 색상 클래스: `speed-low`(< 40), `speed-mid`(40~60), `speed-ok`(≥ 60)

---

### 5.7 급증 경보 알림 (`buildAlerts`, line 358)

```
avgVol = avg(filtered()["총교통량"])
경보 대상: r["총교통량"] >= avgVol * 1.5
  - r["총교통량"] >= avgVol * 2.0  → .alert-item.danger  (뱃지: DANGER)
  - r["총교통량"] >= avgVol * 1.5  → .alert-item.warn    (뱃지: WARNING)
경보 없으면 .no-alert 메시지 표시
```

---

### 5.8 `render()` 통합 렌더 (line 385)

필터 변경 시 호출 순서:
1. `filtered()` → `data`
2. `filteredByType()` → `typeData`
3. `updateKPI(data)`
4. `buildHourly(data)`
5. `buildType(typeData)`
6. `buildDaily(data)`
7. `buildRoute(data)`
8. `buildTable(data)`
9. `buildAlerts(data)`

Chart.js 인스턴스는 재빌드 전 `.destroy()` 호출 필요 (기존 캔버스 재사용 시).

---

### 5.9 필터 이벤트 바인딩

```
#routeChips  버튼 click  → 칩 active 토글 → render()
#dayChips    버튼 click  → 칩 active 토글 → render()
#hourFrom    change      → render()
#hourTo      change      → render()
resetFilters()           → 칩 초기화 + select 초기화 → render()
```

---

## 6. 비기능 요구사항

| ID | 분류 | 기준 |
|----|------|------|
| NFR-01 | 성능 | 필터 변경 후 전체 재렌더 ≤ 300ms |
| NFR-02 | 브라우저 | Chrome·Edge 최신 버전 |
| NFR-03 | 반응형 | 1100px 이하: 1열, 640px 이하: 모바일 |
| NFR-04 | 독립성 | 서버 없이 파일 직접 오픈 가능 |

---

## 7. CSS 설계

### 7.1 CSS 변수 (`:root`, line 11–15)

```css
--bg        배경 색
--surface   카드 배경
--border    테두리
--accent    주요 색 (파랑 #2563eb)
--accent2   보조 색 (초록 #059669)
--warn      경고 (주황 #d97706)
--danger    위험 (빨강 #dc2626)
--text      기본 텍스트
--muted     보조 텍스트
```

### 7.2 주요 레이아웃 클래스

| 클래스 | 역할 |
|--------|------|
| `.kpi-row` | 4열 그리드 KPI 카드 컨테이너 |
| `.charts-top` | 2fr + 1fr 2열 그리드 |
| `.charts-mid` | 1fr + 1fr 2열 그리드 |
| `.bottom-grid` | 1fr + 1fr 2열 그리드 |
| `.chart-canvas-wrap` | `height: 260px` 고정 캔버스 래퍼 |

---

## 8. 향후 개선 사항

| 우선순위 | 항목 | 현재 한계 |
|---------|------|-----------|
| High | 실시간 API 연동 | RAW_DATA 하드코딩으로 실 데이터 반영 불가 |
| High | 다중 노선 선택 | 현재 단일 선택만 지원 |
| Mid | 기간 선택 확장 | 날짜 범위 선택 UI 없음 |
| Mid | 데이터 내보내기 | CSV/Excel 다운로드 미구현 |
| Low | 다크 모드 | CSS 변수 구조는 준비됨, 토글 UI 없음 |
| Low | GIS 지도 시각화 | 노선 위치 정보 없음 |
