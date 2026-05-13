import os
import sys
import webbrowser
import feedparser
from datetime import datetime
from pathlib import Path
from dotenv import load_dotenv
import google.generativeai as genai

load_dotenv(Path(__file__).parent.parent / "gemini-api" / ".env")
genai.configure(api_key=os.getenv("GEMINI_API_KEY"))
model = genai.GenerativeModel("gemini-2.0-flash")

RSS_FEEDS = [
    {"source": "Reuters",       "category": "경제", "url": "https://feeds.reuters.com/reuters/businessNews"},
    {"source": "Reuters",       "category": "기술", "url": "https://feeds.reuters.com/reuters/technologyNews"},
    {"source": "CNBC",          "category": "경제", "url": "https://www.cnbc.com/id/100003114/device/rss/rss.html"},
    {"source": "CNBC",          "category": "기술", "url": "https://www.cnbc.com/id/19854910/device/rss/rss.html"},
    {"source": "Yahoo Finance",  "category": "경제", "url": "https://finance.yahoo.com/news/rssindex"},
    {"source": "Bloomberg",     "category": "경제", "url": "https://feeds.bloomberg.com/markets/news.rss"},
    {"source": "FT",            "category": "경제", "url": "https://www.ft.com/rss/home/us"},
]

MAX_PER_FEED = 3

SOURCE_COLORS = {
    "Reuters":      "#ff8000",
    "CNBC":         "#0057a8",
    "Yahoo Finance": "#6001d2",
    "Bloomberg":    "#000000",
    "FT":           "#fff1e5",
}

SOURCE_TEXT_COLORS = {
    "FT": "#33302e",
}


def fetch_articles():
    articles = []
    for feed_info in RSS_FEEDS:
        try:
            feed = feedparser.parse(feed_info["url"])
            for entry in feed.entries[:MAX_PER_FEED]:
                raw = entry.get("summary", entry.get("description", ""))
                # strip HTML tags crudely
                import re
                clean = re.sub(r"<[^>]+>", " ", raw).strip()
                articles.append({
                    "source":    feed_info["source"],
                    "category":  feed_info["category"],
                    "title":     entry.get("title", "(제목 없음)"),
                    "body":      clean[:800],
                    "link":      entry.get("link", "#"),
                    "published": entry.get("published", ""),
                })
        except Exception as e:
            print(f"[SKIP] {feed_info['source']} ({feed_info['category']}): {e}")
    return articles


def summarize(article):
    prompt = (
        "다음 영어 뉴스 기사를 한국어로 3문장 이내로 핵심만 요약해.\n"
        f"제목: {article['title']}\n"
        f"내용: {article['body']}\n\n"
        "한국어 요약:"
    )
    try:
        return model.generate_content(prompt).text.strip()
    except Exception as e:
        return f"(요약 실패: {e})"


def badge(source):
    bg = SOURCE_COLORS.get(source, "#555")
    fg = SOURCE_TEXT_COLORS.get(source, "#ffffff")
    return f'<span class="badge" style="background:{bg};color:{fg}">{source}</span>'


def cat_badge(cat):
    color = "#e63946" if cat == "경제" else "#2a9d8f"
    return f'<span class="badge" style="background:{color}">{cat}</span>'


def build_html(articles):
    today = datetime.now().strftime("%Y년 %m월 %d일 %A")
    now   = datetime.now().strftime("%H:%M")

    cards = ""
    for a in articles:
        cards += f"""
        <div class="card">
          <div class="card-meta">
            {badge(a['source'])} {cat_badge(a['category'])}
            <span class="pub-time">{a['published'][:22] if a['published'] else ''}</span>
          </div>
          <a class="card-title" href="{a['link']}" target="_blank">{a['title']}</a>
          <p class="card-summary">{a['summary']}</p>
        </div>"""

    econ_cards = "".join(
        f"""
        <div class="card">
          <div class="card-meta">
            {badge(a['source'])} {cat_badge(a['category'])}
            <span class="pub-time">{a['published'][:22] if a['published'] else ''}</span>
          </div>
          <a class="card-title" href="{a['link']}" target="_blank">{a['title']}</a>
          <p class="card-summary">{a['summary']}</p>
        </div>"""
        for a in articles if a["category"] == "경제"
    )

    tech_cards = "".join(
        f"""
        <div class="card">
          <div class="card-meta">
            {badge(a['source'])} {cat_badge(a['category'])}
            <span class="pub-time">{a['published'][:22] if a['published'] else ''}</span>
          </div>
          <a class="card-title" href="{a['link']}" target="_blank">{a['title']}</a>
          <p class="card-summary">{a['summary']}</p>
        </div>"""
        for a in articles if a["category"] == "기술"
    )

    return f"""<!DOCTYPE html>
<html lang="ko">
<head>
<meta charset="UTF-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<title>뉴스 브리핑 {datetime.now().strftime('%Y-%m-%d')}</title>
<style>
  * {{ box-sizing: border-box; margin: 0; padding: 0; }}
  body {{ font-family: 'Pretendard', 'Apple SD Gothic Neo', sans-serif;
          background: #0f1117; color: #e8eaf0; min-height: 100vh; }}
  header {{ background: linear-gradient(135deg, #1a1d2e 0%, #12151f 100%);
            border-bottom: 1px solid #2a2d3e; padding: 28px 40px; }}
  header h1 {{ font-size: 1.5rem; font-weight: 700; color: #fff;
               letter-spacing: -0.3px; }}
  header h1 span {{ color: #4f8ef7; }}
  header .sub {{ color: #8b8fa8; font-size: 0.82rem; margin-top: 4px; }}
  .tabs {{ display: flex; gap: 0; padding: 0 40px;
           background: #13161f; border-bottom: 1px solid #1f2235; }}
  .tab {{ padding: 14px 28px; cursor: pointer; font-size: 0.88rem;
           color: #6b6f85; border-bottom: 2px solid transparent;
           transition: all .2s; user-select: none; }}
  .tab.active {{ color: #4f8ef7; border-bottom-color: #4f8ef7; font-weight: 600; }}
  .tab:hover:not(.active) {{ color: #a0a4bb; }}
  .section {{ display: none; padding: 32px 40px; }}
  .section.active {{ display: block; }}
  .grid {{ display: grid; grid-template-columns: repeat(auto-fill, minmax(340px, 1fr));
           gap: 20px; }}
  .card {{ background: #1a1d2e; border: 1px solid #2a2d3e; border-radius: 12px;
           padding: 20px; transition: transform .15s, border-color .15s; }}
  .card:hover {{ transform: translateY(-2px); border-color: #3a3d55; }}
  .card-meta {{ display: flex; align-items: center; gap: 8px; margin-bottom: 12px;
                flex-wrap: wrap; }}
  .badge {{ font-size: 0.72rem; font-weight: 700; padding: 3px 8px;
             border-radius: 4px; letter-spacing: 0.3px; white-space: nowrap; }}
  .pub-time {{ font-size: 0.72rem; color: #5a5e72; margin-left: auto; }}
  .card-title {{ display: block; font-size: 0.95rem; font-weight: 600;
                  color: #c8cadc; text-decoration: none; line-height: 1.45;
                  margin-bottom: 12px; }}
  .card-title:hover {{ color: #4f8ef7; }}
  .card-summary {{ font-size: 0.84rem; color: #8b8fa8; line-height: 1.65; }}
  .stats {{ display: flex; gap: 16px; padding: 16px 40px;
             background: #13161f; border-bottom: 1px solid #1f2235; }}
  .stat {{ font-size: 0.8rem; color: #5a5e72; }}
  .stat strong {{ color: #c8cadc; }}
</style>
</head>
<body>
<header>
  <h1>Daily News Briefing &nbsp;<span>·</span>&nbsp; {today}</h1>
  <div class="sub">생성 시각 {now} &nbsp;·&nbsp; FT · Yahoo Finance · Reuters · CNBC · Bloomberg</div>
</header>
<div class="stats">
  <div class="stat">전체 기사 <strong>{len(articles)}건</strong></div>
  <div class="stat">경제 <strong>{sum(1 for a in articles if a['category']=='경제')}건</strong></div>
  <div class="stat">기술 <strong>{sum(1 for a in articles if a['category']=='기술')}건</strong></div>
</div>
<div class="tabs">
  <div class="tab active" onclick="switchTab('all',this)">전체</div>
  <div class="tab" onclick="switchTab('econ',this)">경제</div>
  <div class="tab" onclick="switchTab('tech',this)">기술</div>
</div>
<div id="all" class="section active"><div class="grid">{cards}</div></div>
<div id="econ" class="section"><div class="grid">{econ_cards}</div></div>
<div id="tech" class="section"><div class="grid">{tech_cards}</div></div>
<script>
function switchTab(id, el) {{
  document.querySelectorAll('.section').forEach(s => s.classList.remove('active'));
  document.querySelectorAll('.tab').forEach(t => t.classList.remove('active'));
  document.getElementById(id).classList.add('active');
  el.classList.add('active');
}}
</script>
</body>
</html>"""


def main():
    print("뉴스 수집 중...")
    articles = fetch_articles()
    print(f"총 {len(articles)}개 기사 수집. 요약 중...")

    for i, a in enumerate(articles):
        print(f"  [{i+1}/{len(articles)}] {a['source']} - {a['title'][:50]}...")
        a["summary"] = summarize(a)

    html = build_html(articles)

    out_dir = Path(__file__).parent / "reports"
    out_dir.mkdir(exist_ok=True)
    out_path = out_dir / f"briefing_{datetime.now().strftime('%Y%m%d')}.html"
    out_path.write_text(html, encoding="utf-8")

    print(f"완료: {out_path}")
    webbrowser.open(out_path.as_uri())


if __name__ == "__main__":
    main()
