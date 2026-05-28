import streamlit as st
from agent import create_news_agent
from send_email import send_email
from category_handler import add_category_selected, remove_category_selected, get_category_selected, save_category_selected
import json
import os

if "query_result" not in st.session_state:
    st.session_state.query_result = ""
if "last_query" not in st.session_state:
    st.session_state.last_query = ""
if "show_share_text" not in st.session_state:
    st.session_state.show_share_text = False

st.title("한국 뉴스 분석 AI 어시스턴트")
st.write("한국 뉴스를 분석하는 AI 어시스턴트입니다. RSS 툴을 사용해 최신 뉴스를 가져와 분석합니다.")
st.sidebar.header("Category 입력")
categories = ["경제/기업", "과학/기술", "역사/문화", "도서 리뷰"]
default_selected = ["경제/기업", "과학/기술"]  # 기본 선택된 카테고리
st.sidebar.write("카테고리를 최대 2개까지 선택하세요:")

# Use a temporary list to collect checkbox states
selected_categories = get_category_selected()
for cat in categories:
    checked = cat in selected_categories
    new_checked = st.sidebar.checkbox(cat, key=f"cat_{cat}", value=checked)
    if new_checked and cat not in selected_categories:
        if len(selected_categories) < 2:
            selected_categories.append(cat)
            add_category_selected(cat)
    elif not new_checked and cat in selected_categories:
        selected_categories.remove(cat)
        remove_category_selected(cat)
print("Selected categories:", selected_categories)

if len(selected_categories) > 2:
    st.sidebar.warning("카테고리는 최대 2개까지 선택할 수 있습니다.")
    selected_categories = selected_categories[:2]
    save_category_selected()

category_str = ", ".join(selected_categories) if selected_categories else "카테고리 없음"
query = st.text_input("질문을 입력하세요:", f"오늘 한국 {category_str} 뉴스 중 Category별 중요한 것 5개씩 요약하고 결과를 구독자에게 이메일로 전송해줘")
submit_clicked = st.button("Submit")

if submit_clicked and query:
    news_agent = create_news_agent()
    result = news_agent.invoke({"messages": [{"role": "user", "content": query}]})
    st.session_state.query_result = result["messages"][-1].content
    st.session_state.last_query = query
    st.session_state.show_share_text = False

if st.session_state.query_result:
    st.write(st.session_state.query_result)

    download_col, share_col = st.columns(2)

    with download_col:
        st.download_button(
            label="Download",
            data=st.session_state.query_result,
            file_name="news_summary.txt",
            mime="text/plain",
        )

    with share_col:
        if st.button("Share"):
            st.session_state.show_share_text = True

    if st.session_state.show_share_text:
        share_text = f"질문: {st.session_state.last_query}\n\n결과:\n{st.session_state.query_result}"
        st.info("아래 텍스트를 복사해서 공유하거나 이메일로 보낼 수 있습니다.")
        st.text_area("공유 텍스트", value=share_text, height=220)

        with st.form("email_form", clear_on_submit=False):
            email_addr = st.text_input("이메일 주소를 입력하세요:")
            send_clicked = st.form_submit_button("Send Email")
            if send_clicked and email_addr:
                try:
                    send_email(
                        to_addr=email_addr,
                        subject="[뉴스 요약] AI 어시스턴트 결과",
                        body=share_text,
                    )
                    st.success(f"메일이 {email_addr} 주소로 전송되었습니다.")
                except Exception as e:
                    st.error(f"메일 전송 실패: {e}")
                    
st.sidebar.markdown("---")
st.sidebar.header("구독자 관리")
from subscriber_manager import add_subscriber, remove_subscriber, get_subscribers
subscribers = get_subscribers()
st.sidebar.write(f"현재 구독자 수: {len(subscribers)}")
for email in subscribers:
    col1, col2 = st.sidebar.columns([3, 1])
    col1.write(email)
    if col2.button("삭제", key=f"remove_{email}"):
        remove_subscriber(email)
        st.sidebar.success(f"{email}이 구독자 목록에서 제거되었습니다.")
        subscribers = get_subscribers()  # 구독자 목록 업데이트
new_email = st.sidebar.text_input("구독자 이메일 추가:")
if st.sidebar.button("구독자 추가") and new_email:
    add_subscriber(new_email)
    st.sidebar.success(f"{new_email}이 구독자 목록에 추가되었습니다.")

    # 구독자 목록 업데이트
    subscribers = get_subscribers()
    st.sidebar.write(f"현재 구독자 수: {len(subscribers)}")