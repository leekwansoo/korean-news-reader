"""
Korean RSS News Reader
======================
경제 | 기술 | 역사/문화 카테고리별 한국 뉴스 RSS 수집기

Requirements:
    pip install feedparser requests rich

Usage:
    python korean_rss_reader.py
    python korean_rss_reader.py --save          # Save to markdown
    python korean_rss_reader.py --category tech # Filter by category
    python korean_rss_reader.py --limit 5       # Items per feed
"""

import feedparser
import argparse
import time
import os
import json
from datetime import datetime
from pathlib import Path

# ─── RSS Feed 설정 ────────────────────────────────────────────────────────────

with open("rss_feed.json", "r", encoding="utf-8") as f:
    RSS_FEEDS = json.load(f)
                  

# ─── 뉴스 수집 함수 ───────────────────────────────────────────────────────────

def fetch_feed(feed_info: dict, limit: int = 5) -> list[dict]:
    """RSS 피드를 가져와 파싱합니다."""
    results = []
    try:
        # feedparser는 자동으로 인코딩 처리
        parsed = feedparser.parse(feed_info["url"])

        if parsed.bozo and not parsed.entries:
            return [{"error": f"피드 파싱 실패: {feed_info['name']}"}]

        for entry in parsed.entries[:limit]:
            # 날짜 파싱
            pub_date = "날짜 없음"
            if hasattr(entry, "published_parsed") and entry.published_parsed:
                pub_date = datetime(*entry.published_parsed[:6]).strftime("%Y-%m-%d %H:%M")
            elif hasattr(entry, "updated_parsed") and entry.updated_parsed:
                pub_date = datetime(*entry.updated_parsed[:6]).strftime("%Y-%m-%d %H:%M")

            # 요약 추출
            summary = ""
            if hasattr(entry, "summary"):
                # HTML 태그 간단 제거
                import re
                summary = re.sub(r"<[^>]+>", "", entry.summary)
                summary = summary.strip()[:150] + "..." if len(summary) > 150 else summary

            results.append({
                "title": getattr(entry, "title", "제목 없음"),
                "link": getattr(entry, "link", "#"),
                "date": pub_date,
                "summary": summary,
                "source": feed_info["name"],
                "lang": feed_info["lang"],
            })

    except Exception as e:
        results.append({"error": f"{feed_info['name']}: {str(e)}"})

    return results


def fetch_category(category_key: str, limit: int = 5) -> dict:
    """카테고리 전체 피드를 수집합니다."""
    category = RSS_FEEDS[category_key]
    all_articles = []

    for feed_info in category["feeds"]:
        articles = fetch_feed(feed_info, limit)
        all_articles.extend(articles)
        time.sleep(0.3)  # 서버 부담 줄이기

    return {
        "label": category["label"],
        "articles": all_articles,
    }


# ─── 출력 함수 ────────────────────────────────────────────────────────────────

def print_results(results: dict, use_rich: bool = True):
    """결과를 터미널에 출력합니다."""

    if use_rich:
        try:
            from rich.console import Console
            from rich.panel import Panel
            from rich.table import Table
            from rich import box

            console = Console()

            for cat_key, data in results.items():
                console.print()
                console.rule(f"[bold]{data['label']}[/bold]")

                for article in data["articles"]:
                    if "error" in article:
                        console.print(f"  [red]⚠ {article['error']}[/red]")
                        continue

                    lang_badge = "[blue][EN][/blue]" if article["lang"] == "en" else "[green][KO][/green]"
                    console.print(f"\n  {lang_badge} [bold]{article['title']}[/bold]")
                    console.print(f"     📰 {article['source']}  |  🕐 {article['date']}")
                    if article["summary"]:
                        console.print(f"     {article['summary']}", style="dim")
                    console.print(f"     🔗 [link={article['link']}]{article['link']}[/link]")

            return
        except ImportError:
            pass

    # rich 없을 때 기본 출력
    for cat_key, data in results.items():
        print(f"\n{'=' * 60}")
        print(f"  {data['label']}")
        print('=' * 60)

        for article in data["articles"]:
            if "error" in article:
                print(f"  ⚠ {article['error']}")
                continue
            lang = "[EN]" if article["lang"] == "en" else "[KO]"
            print(f"\n  {lang} {article['title']}")
            print(f"     출처: {article['source']} | 날짜: {article['date']}")
            if article["summary"]:
                print(f"     {article['summary']}")
            print(f"     링크: {article['link']}")


def save_to_markdown(results: dict, output_dir: str = "."):
    """옵시디언 호환 마크다운 파일로 저장합니다."""
    today = datetime.now().strftime("%Y-%m-%d")
    output_path = Path(output_dir) / f"뉴스-{today}.md"

    lines = [
        f"# 📰 한국 뉴스 요약 — {today}\n",
        f"생성일시: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}\n",
        "---\n",
    ]

    for cat_key, data in results.items():
        lines.append(f"\n## {data['label']}\n")

        for article in data["articles"]:
            if "error" in article:
                lines.append(f"> ⚠️ 오류: {article['error']}\n")
                continue

            lang = "🇺🇸" if article["lang"] == "en" else "🇰🇷"
            lines.append(f"### {lang} {article['title']}\n")
            lines.append(f"- **출처**: {article['source']}")
            lines.append(f"- **날짜**: {article['date']}")
            lines.append(f"- **링크**: [{article['link']}]({article['link']})")
            if article["summary"]:
                lines.append(f"- **요약**: {article['summary']}")
            lines.append("")

    output_path.write_text("\n".join(lines), encoding="utf-8")
    print(f"\n✅ 마크다운 저장 완료: {output_path.resolve()}")
    return str(output_path.resolve())


# ─── LangChain 툴 예시 ───────────────────────────────────────────────────────

def get_langchain_tool_example():
    """LangChain 에이전트 툴로 사용하는 예시 코드를 반환합니다."""
    return '''
# ── LangChain 에이전트 통합 예시 ────────────────────────────────────────────

from langchain.tools import tool
from korean_rss_reader import fetch_category, RSS_FEEDS

@tool
def get_korean_economics_news(limit: int = 5) -> str:
    """
    한국 경제 뉴스를 RSS로 가져옵니다.
    매일경제, 한국경제, 연합뉴스 경제 섹션을 포함합니다.
    """
    data = fetch_category("economics", limit=limit)
    output = []
    for article in data["articles"]:
        if "error" not in article:
            output.append(f"[{article['source']}] {article['title']} ({article['date']})")
            output.append(f"  링크: {article['link']}")
    return "\\n".join(output)


@tool
def get_korean_tech_news(limit: int = 5) -> str:
    """
    한국 IT/기술 뉴스를 RSS로 가져옵니다.
    전자신문, 연합뉴스 IT, 긱뉴스를 포함합니다.
    """
    data = fetch_category("tech", limit=limit)
    output = []
    for article in data["articles"]:
        if "error" not in article:
            output.append(f"[{article['source']}] {article['title']} ({article['date']})")
    return "\\n".join(output)


@tool
def get_korean_culture_news(limit: int = 5) -> str:
    """
    한국 역사/문화 뉴스를 RSS로 가져옵니다.
    연합뉴스 문화, 동아닷컴 문화를 포함합니다.
    """
    data = fetch_category("history", limit=limit)
    output = []
    for article in data["articles"]:
        if "error" not in article:
            output.append(f"[{article['source']}] {article['title']}")
    return "\\n".join(output)


# 에이전트 설정 예시
from langchain_anthropic import ChatAnthropic
from langchain.agents import create_tool_calling_agent, AgentExecutor
from langchain_core.prompts import ChatPromptTemplate

llm = ChatAnthropic(model="claude-sonnet-4-20250514")
tools = [get_korean_economics_news, get_korean_tech_news, get_korean_culture_news]

prompt = ChatPromptTemplate.from_messages([
    ("system", "당신은 한국 뉴스를 분석하는 AI 어시스턴트입니다. RSS 툴을 사용해 최신 뉴스를 가져와 분석해주세요."),
    ("human", "{input}"),
    ("placeholder", "{agent_scratchpad}"),
])

agent = create_tool_calling_agent(llm, tools, prompt)
executor = AgentExecutor(agent=agent, tools=tools, verbose=True)

# 실행
# result = executor.invoke({"input": "오늘 한국 경제와 IT 뉴스 중 중요한 것 3개씩 요약해줘"})
# print(result["output"])
'''


# ─── 메인 실행 ───────────────────────────────────────────────────────────────

def main():
    parser = argparse.ArgumentParser(
        description="🇰🇷 한국 RSS 뉴스 리더 — 경제·기술·역사 카테고리"
    )
    parser.add_argument(
        "--category",
        choices=["economics", "tech", "history", "all"],
        default="all",
        help="수집할 카테고리 (기본값: all)",
    )
    parser.add_argument(
        "--limit",
        type=int,
        default=3,
        help="피드당 기사 수 (기본값: 3)",
    )
    parser.add_argument(
        "--save",
        action="store_true",
        help="마크다운 파일로 저장 (옵시디언 호환)",
    )
    parser.add_argument(
        "--save-dir",
        default=".",
        help="마크다운 저장 경로 (기본값: 현재 폴더)",
    )
    parser.add_argument(
        "--langchain",
        action="store_true",
        help="LangChain 통합 예시 코드 출력",
    )

    args = parser.parse_args()

    if args.langchain:
        print(get_langchain_tool_example())
        return

    # 수집할 카테고리 결정
    categories = list(RSS_FEEDS.keys()) if args.category == "all" else [args.category]

    print(f"\n🔄 한국 뉴스 RSS 수집 중... (카테고리: {', '.join(categories)})\n")

    results = {}
    for cat_key in categories:
        print(f"  → {RSS_FEEDS[cat_key]['label']} 수집 중...")
        results[cat_key] = fetch_category(cat_key, limit=args.limit)

    # 터미널 출력
    print_results(results)

    # 마크다운 저장
    if args.save:
        save_to_markdown(results, output_dir=args.save_dir)

    print("\n✅ 완료!\n")


# if __name__ == "__main__":
#   main()
