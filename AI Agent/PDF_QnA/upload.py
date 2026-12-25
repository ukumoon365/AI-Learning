import fitz
import streamlit as st
from langchain_community.vectorstores import FAISS
from langchain_openai import OpenAIEmbeddings
from langchain_text_splitters import RecursiveCharacterTextSplitter


def init_page():
    st.set_page_config(page_title="Upload PDF(s)", page_icon="📄")
    st.sidebar.title("옵션")


def init_messages():
    clear_button = st.sidebar.button("DB 초기화", key="clear")
    if clear_button and "vectorstore" in st.session_state:
        del st.session_state.vectorstore



import streamlit as st
import fitz

from transformers import AutoTokenizer
from langchain_text_splitters import RecursiveCharacterTextSplitter
from langchain_huggingface import HuggingFaceEmbeddings
from langchain_community.vectorstores import FAISS


# 임베딩 모델 로드
@st.cache_resource
def get_embedding_model():
    return HuggingFaceEmbeddings(
        model_name="BAAI/bge-m3",
        model_kwargs={"device": "cpu"},
        encode_kwargs={"normalize_embeddings": True}
    )


# BGE-M3 토크나이저 로드
@st.cache_resource
def get_tokenizer():
    return AutoTokenizer.from_pretrained("BAAI/bge-m3")


def get_pdf_text():
    # PDF 업로드
    pdf_file = st.file_uploader(
        label="PDF를 업로드하세요 😇",
        type="pdf"
    )

    if pdf_file:
        pdf_text = ""

        with st.spinner("PDF 로딩 중 ..."):
            # PyMuPDF로 PDF 읽기
            pdf_doc = fitz.open(
                stream=pdf_file.read(),
                filetype="pdf"
            )

            for page in pdf_doc:
                pdf_text += page.get_text()

            pdf_doc.close()

        # BGE-M3 토크나이저
        tokenizer = get_tokenizer()

        # 텍스트 분할
        text_splitter = RecursiveCharacterTextSplitter(
            chunk_size=500,
            chunk_overlap=0,
            length_function=lambda text: len(
                tokenizer.encode(
                    text,
                    add_special_tokens=False
                )
            )
        )

        return text_splitter.split_text(pdf_text)

    else:
        return None


def build_vector_store(pdf_text):
    with st.spinner("벡터 스토어 저장 중 ..."):

        # 무료 로컬 임베딩 모델
        embeddings = get_embedding_model()

        if "vectorstore" in st.session_state:
            st.session_state.vectorstore.add_texts(pdf_text)

        else:
            # FAISS 벡터 DB 생성 및 문서 저장
            st.session_state.vectorstore = FAISS.from_texts(
                pdf_text,
                embeddings
            )


def page_pdf_upload_and_build_vector_db():
    st.title("PDF 업로드 📄")

    pdf_text = get_pdf_text()

    if pdf_text:
        build_vector_store(pdf_text)

def main():
    init_page()
    init_messages()
    page_pdf_upload_and_build_vector_db()


if __name__ == "__main__":
    main()