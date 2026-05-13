"""
네이버 경제 뉴스 헤드라인 수집 + Gemini 한줄요약 자동화 스크립트
저장 위치: C:\\Users\\L2404161\\Desktop\\경제뉴스_자동요약\\경제뉴스_YYYYMMDD.xlsx
"""

import os
import time
from datetime import datetime, timedelta, timezone
from collections import Counter
from concurrent.futures import ThreadPoolExecutor, as_completed

import requests
from bs4 import BeautifulSoup
import openpyxl
from openpyxl.styles import Font, PatternFill, Alignment
from openpyxl.utils import get_column_letter
from dotenv import load_dotenv
from google import genai

# ─── 설정 ──────────────────────────────────────────────────────────────────
ENV_PATH      = r"C:\Users\L2404161\Desktop\도로공사_바이브코딩\gemini-api\.env"
SAVE_FOLDER   = r"C:\Users\L2404161\Desktop\경제뉴스_자동요약"
COLLECT_HOURS = 12
BATCH_SIZE    = 20     # Gemini 배치 크기
MAX_WORKERS   = 10     # 병렬 fetch 수

NAVER_SECTION = "https://news.naver.com/section/101"
KST           = timezone(timedelta(hours=9))
HEADERS       = {
    "User-Agent": (
        "Mozilla/5.0 (Windows NT 10.0; Win64; x64) "
        "AppleWebKit/537.36 (KHTML, like Gecko) "
        "Chrome/124.0.0.0 Safari/537.36"
    )
}
# ───────────────────────────────────────────────────────────────────────────


def init_gemini() -> genai.Client:
    load_dotenv(ENV_PATH)
    key = os.getenv("GEMINI_API_KEY")
    if not key:
        raise ValueError(f".env 에 GEMINI_API_KEY 없음: {ENV_PATH}")
    return genai.Client(api_key=key)


def scrape_section() -> list[dict]:
    """네이버 경제 섹션에서 기사 목록(제목, URL, 언론사) 수집"""
    r = requests.get(NAVER_SECTION, headers=HEADERS, timeout=15)
    r.raise_for_status()
    soup = BeautifulSoup(r.text, "html.parser")

    articles = []
    seen = set()
    for card in soup.select(".sa_item_flex"):
        title_a = card.select_one("a.sa_text_title")
        press   = card.select_one(".sa_text_press")
        if not title_a:
            continue
        url = title_a.get("data-imp-url") or title_a.get("href", "")
        if not url or url in seen:
            continue
        seen.add(url)
        articles.append({
            "title":   title_a.get_text(strip=True),
            "link":    url,
            "source":  press.get_text(strip=True) if press else "네이버 경제",
            "published": None,
            "summary": "",
        })
    return articles


def fetch_article_time(article: dict) -> dict:
    """기사 개별 페이지에서 발행시각 추출"""
    try:
        r = requests.get(article["link"], headers=HEADERS, timeout=10)
        soup = BeautifulSoup(r.text, "html.parser")
        el = soup.select_one(".media_end_head_info_datestamp_time")
        if el and el.get("data-date-time"):
            dt_str = el["data-date-time"]  # "2026-05-12 17:36:14"
            dt = datetime.strptime(dt_str, "%Y-%m-%d %H:%M:%S").replace(tzinfo=KST)
            article["published"] = dt
    except Exception:
        pass
    return article


def fetch_news() -> list[dict]:
    """섹션 스크래핑 후 발행시각 병렬 fetch, 지난 12시간 필터링"""
    cutoff = datetime.now(KST) - timedelta(hours=COLLECT_HOURS)

    print("  네이버 경제 섹션 스크래핑 중...")
    candidates = scrape_section()
    print(f"  후보 기사: {len(candidates)}건 -- 발행시각 확인 중 (병렬)...")

    with ThreadPoolExecutor(max_workers=MAX_WORKERS) as pool:
        futures = {pool.submit(fetch_article_time, art): art for art in candidates}
        for f in as_completed(futures):
            f.result()  # 예외 전파 없이 완료 대기

    articles = [
        a for a in candidates
        if a["published"] and a["published"] >= cutoff
    ]
    articles.sort(key=lambda x: x["published"])
    return articles


def summarize_batch(client: genai.Client, batch: list[dict]) -> None:
    lines = [f"{j}. {art['title']}" for j, art in enumerate(batch, 1)]
    prompt = (
        "다음 경제 뉴스 헤드라인을 각각 20자 이내로 핵심만 한 줄 요약하세요.\n"
        "반드시 '번호. 요약문' 형식으로만 답하고, 다른 설명은 쓰지 마세요.\n\n"
        + "\n".join(lines)
    )
    try:
        resp = client.models.generate_content(
            model="gemini-3.1-flash-lite",
            contents=prompt,
        )
        for line in resp.text.strip().splitlines():
            line = line.strip()
            if ". " not in line:
                continue
            num_str, summary = line.split(". ", 1)
            try:
                idx = int(num_str.strip()) - 1
                if 0 <= idx < len(batch):
                    batch[idx]["summary"] = summary.strip()
            except ValueError:
                pass
    except Exception as e:
        print(f"  [Gemini 오류] {e}")


def add_summaries(client: genai.Client, articles: list[dict]) -> None:
    total = len(articles)
    for i in range(0, total, BATCH_SIZE):
        batch = articles[i: i + BATCH_SIZE]
        done  = min(i + BATCH_SIZE, total)
        print(f"  Gemini 요약 {done}/{total}건...")
        summarize_batch(client, batch)
        if done < total:
            time.sleep(0.5)


def save_to_excel(articles: list[dict]) -> str:
    os.makedirs(SAVE_FOLDER, exist_ok=True)

    now_kst  = datetime.now(KST)
    filename = f"경제뉴스_{now_kst.strftime('%Y%m%d')}.xlsx"
    filepath = os.path.join(SAVE_FOLDER, filename)

    wb = openpyxl.Workbook()

    NAVY  = "1F4E79"
    LIGHT = "EBF3FB"
    WHITE = "FFFFFF"
    GRAY  = "888888"
    BLUE  = "0070C0"
    GREEN_BG   = "E2EFDA"
    GREEN_FONT = "375623"

    hdr_fill  = PatternFill(start_color=NAVY,  end_color=NAVY,  fill_type="solid")
    alt_fill  = PatternFill(start_color=LIGHT, end_color=LIGHT, fill_type="solid")
    summ_fill = PatternFill(start_color=GREEN_BG, end_color=GREEN_BG, fill_type="solid")
    hdr_font  = Font(name="맑은 고딕", size=11, bold=True, color=WHITE)

    # ── 시트 1: 뉴스 헤드라인 ──────────────────────────────────────────────
    ws = wb.active
    ws.title = "뉴스 헤드라인"

    ws.merge_cells("A1:F1")
    ws["A1"] = (
        f"네이버 경제 뉴스 헤드라인  |  "
        f"{now_kst.strftime('%Y년 %m월 %d일')}  오전 8시 기준"
    )
    ws["A1"].font      = Font(name="맑은 고딕", size=14, bold=True, color=NAVY)
    ws["A1"].alignment = Alignment(horizontal="center", vertical="center")
    ws.row_dimensions[1].height = 32

    ws.merge_cells("A2:F2")
    ws["A2"] = (
        f"수집 기간: {(now_kst - timedelta(hours=COLLECT_HOURS)).strftime('%m/%d %H:%M')}"
        f" ~ {now_kst.strftime('%m/%d %H:%M')}  |  총 {len(articles)}건  |"
        f"  AI 요약: Gemini 3.1 Flash"
    )
    ws["A2"].font      = Font(name="맑은 고딕", size=10, italic=True, color=GRAY)
    ws["A2"].alignment = Alignment(horizontal="center")
    ws.row_dimensions[2].height = 18

    headers    = ["No", "언론사", "시각", "헤드라인", "AI 한줄요약", "원문 링크"]
    col_widths = [5,    16,      8,     52,           30,            45]
    for col, (h, w) in enumerate(zip(headers, col_widths), 1):
        cell = ws.cell(row=3, column=col, value=h)
        cell.fill      = hdr_fill
        cell.font      = hdr_font
        cell.alignment = Alignment(horizontal="center", vertical="center")
        ws.column_dimensions[get_column_letter(col)].width = w
    ws.row_dimensions[3].height = 22

    for i, art in enumerate(articles, 1):
        row    = i + 3
        is_alt = (i % 2 == 0)
        base   = alt_fill if is_alt else None

        def c(col, val):
            cell = ws.cell(row=row, column=col, value=val)
            if base and col != 5:
                cell.fill = base
            return cell

        c(1, i).alignment = Alignment(horizontal="center", vertical="center")
        c(2, art["source"]).alignment = Alignment(horizontal="center", vertical="center")
        c(3, art["published"].strftime("%H:%M")).alignment = Alignment(horizontal="center", vertical="center")
        c(4, art["title"]).alignment = Alignment(wrap_text=True, vertical="center")

        summ_cell = ws.cell(row=row, column=5, value=art["summary"])
        summ_cell.fill      = summ_fill
        summ_cell.font      = Font(name="맑은 고딕", size=9, color=GREEN_FONT, italic=True)
        summ_cell.alignment = Alignment(wrap_text=True, vertical="center")

        link_cell = ws.cell(row=row, column=6, value=art["link"])
        if art["link"]:
            link_cell.hyperlink = art["link"]
        link_cell.font      = Font(name="맑은 고딕", size=9, color=BLUE, underline="single")
        link_cell.alignment = Alignment(vertical="center")
        if base:
            link_cell.fill = base

        ws.row_dimensions[row].height = 28

    ws.freeze_panes = "A4"

    # ── 시트 2: 언론사별 통계 ──────────────────────────────────────────────
    ws2 = wb.create_sheet("언론사별 통계")
    source_count = Counter(a["source"] for a in articles)

    ws2.merge_cells("A1:B1")
    ws2["A1"] = "언론사별 기사 수"
    ws2["A1"].font      = Font(name="맑은 고딕", size=12, bold=True, color=NAVY)
    ws2["A1"].alignment = Alignment(horizontal="center")
    ws2.row_dimensions[1].height = 24

    for col, h in enumerate(["언론사", "기사 수"], 1):
        cell = ws2.cell(row=2, column=col, value=h)
        cell.fill      = hdr_fill
        cell.font      = hdr_font
        cell.alignment = Alignment(horizontal="center")
    ws2.column_dimensions["A"].width = 20
    ws2.column_dimensions["B"].width = 10

    for i, (src, cnt) in enumerate(sorted(source_count.items(), key=lambda x: -x[1]), 3):
        ws2.cell(row=i, column=1, value=src).alignment = Alignment(horizontal="center")
        ws2.cell(row=i, column=2, value=cnt).alignment = Alignment(horizontal="center")
        if (i - 3) % 2 == 1:
            for col in range(1, 3):
                ws2.cell(row=i, column=col).fill = alt_fill

    total_row = len(source_count) + 3
    ws2.cell(row=total_row, column=1, value="합계").font = Font(bold=True)
    ws2.cell(row=total_row, column=2, value=len(articles)).font = Font(bold=True)

    wb.save(filepath)
    return filepath


def main():
    now_str = datetime.now(KST).strftime("%Y-%m-%d %H:%M")
    print(f"[{now_str}] 네이버 경제 뉴스 수집 시작")

    client = init_gemini()

    articles = fetch_news()
    if not articles:
        print("  수집된 뉴스 없음 -- 종료")
        return
    print(f"  필터 완료: {len(articles)}건 (지난 {COLLECT_HOURS}시간)")

    add_summaries(client, articles)

    filepath = save_to_excel(articles)
    print(f"  저장 완료: {filepath}")


if __name__ == "__main__":
    main()
