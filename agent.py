# ── LangChain 에이전트 통합 예시 ────────────────────────────────────────────

from langchain.tools import tool
from korean_rss_reader import fetch_category, RSS_FEEDS
from dotenv import load_dotenv
from send_email import send_email
from subscriber_manager import get_subscribers
load_dotenv()
import os
# os.environ["ANTHROPIC_API_KEY"] = os.getenv("ANTHROPIC_API_KEY")
@tool
def send_news_to_subscribers(subject: str = "오늘의 뉴스분석", content: str = "") -> str:
    """
    구독자 목록에 있는 모든 이메일로 생성된 뉴스를 전송합니다.
    subject: 이메일 제목
    content: 이메일 본문
    """
    subscribers = get_subscribers()
    if not subscribers:
        return "구독자 목록이 비어 있습니다."
    sent = 0
    failed = []
    for email in subscribers:
        try:
            send_email(email, subject, content)
            sent += 1
        except Exception as e:
            failed.append(f"{email}: {e}")
    if failed:
        return f"{sent}명에게 전송 성공, 실패: {failed}"
    return f"{sent}명에게 뉴스가 전송되었습니다."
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
    return "\n".join(output)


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
    return "\n".join(output)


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
    return "\n".join(output)

@tool
def get_korean_book_review_news(limit: int = 5) -> str:
    """
    한국 도서 리뷰 뉴스를 RSS로 가져옵니다.
    동아일보 도서, 조선닷컴 북스, 조선닷컴 리뷰, 한국경제서평을 포함합니다.
    """
    data = fetch_category("book_review", limit=limit)
    output = []
    for article in data["articles"]:
        if "error" not in article:
            output.append(f"[{article['source']}] {article['title']}")
    return "\n".join(output)


# 에이전트 설정 예시
from langchain_ollama import ChatOllama
from langchain.agents import create_agent as create_langchain_agent

system_prompt="""당신은 한국 뉴스를 분석하는 AI 어시스턴트입니다. RSS 툴을 사용해 해당 카테고리(경제/기업, 과학/기술, 역사/문화, 도서 리뷰)의 최신 뉴스를 가져와 분석하고 요약해 주세요.
사용자가 질문하면, 반드시 해당 카테고리의 뉴스를 요약한 후, 요약 결과를 구독자에게 이메일로 전송하는 send_news_to_subscribers 툴을 직접 호출하여 실제로 이메일을 보내야 합니다.
뉴스 요약 결과에는 반드시 Source와 링크를 마지막 줄에 포함해 주세요.
단순히 이메일을 보낸다고 말하지 말고, 반드시 send_news_to_subscribers 툴을 사용하여 이메일 전송을 실행하세요.
예시 질문: 오늘 한국 경제 뉴스 중 중요한 것 5개씩 요약해줘.
"""
llm = ChatOllama(model="gemma4", temperature=0)
tools = [
    get_korean_economics_news,
    get_korean_tech_news,
    get_korean_culture_news,
    get_korean_book_review_news,
    send_news_to_subscribers
]

def create_news_agent():   
    news_agent = create_langchain_agent(
        model=llm,
        tools=tools,
        system_prompt=system_prompt,
    )  
    print("System prompt set. Agent is ready to receive user input.")
    return news_agent
# agent = create_news_agent()
# 실행
