import base64
import streamlit as st

from langchain_google_genai import ChatGoogleGenerativeAI
from langchain_core.messages import HumanMessage

from dotenv import load_dotenv
load_dotenv()


def init_page():
    st.set_page_config(
        page_title="Image Recognizer",
        page_icon="📷"
    )
    st.header("이미지 인식기 📷")
    st.sidebar.title("Options")


def generate_response(query):
    llm = ChatGoogleGenerativeAI(
            temperature=0,
            model="gemini-3.5-flash-lite"
        )
    for chunk in llm.stream(query):
        if isinstance(chunk.content, str):
            yield chunk.content
        else:
            for item in chunk.content:
                if item.get("type") == "text":
                    yield item["text"]

def main():
    init_page()

    uploaded_file = st.file_uploader(
        label="이미지를 업로드해 주세요",
        type=["png", "jpg", "jpeg", "webp"]
    )

    if uploaded_file:
        if user_input := st.chat_input("질문 내용을 입력해 주세요"):

            image_base64 = base64.b64encode(
                uploaded_file.getvalue()
            ).decode("utf-8")

            image = (
                f"data:{uploaded_file.type};base64,{image_base64}"
            )

            query = [
                HumanMessage(
                    content=[
                        {
                            "type": "text",
                            "text": user_input
                        },
                        {
                            "type": "image_url",
                            "image_url": {
                                "url": image
                            }
                        }
                    ]
                )
            ]

            st.markdown("질문")
            st.write(user_input)

            st.image(uploaded_file)

            st.markdown("답변")

            st.write_stream(generate_response(query))

    else:
        st.write("먼저 이미지를 업로드해 주세요")


if __name__ == "__main__":
    main()



