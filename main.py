import streamlit as st
from agent import create_news_agent
from send_email import send_email
from category_handler import add_category_selected, remove_category_selected, get_category_selected, save_category_selected
import json
import os

print("한국 뉴스를 분석하는 AI 어시스턴트입니다. RSS 툴을 사용해 최신 뉴스를 가져와 분석합니다.")
categories = ["경제/기업", "과학/기술", "역사/문화", "도서 리뷰"]
default_selected = ["경제/기업", "과학/기술"]  # 기본 선택된 카테고리

# Use a temporary list to collect checkbox states
selected_categories = get_category_selected()
print("Selected categories:", selected_categories)


category_str = ", ".join(selected_categories) if selected_categories else "카테고리 없음"
query = f"오늘 한국 {category_str} 뉴스 중 Category별 중요한 것 5개씩 요약하고 결과를 구독자에게 이메일로 전송해줘"

news_agent = create_news_agent()
result = news_agent.invoke({"messages": [{"role": "user", "content": query}]})
print(result["messages"][-1].content)


                
 