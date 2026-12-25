# PDF QnA
PDF 기반 질의응답

## RAG (검색 증강 생성)
### 동작
``` 
PDF 업로드 -> PDF 텍스트 추출 -> 텍스트를 langchain 전달 -> 텍스트를 청크 단위로 분할
-> 임베딩(Embedding) API로 전달 -> 각 청크의 임베딩 결과를 리스트로 반환 
-> FALSS 벡터 스토어 (벡터 DB에 임베딩 결과 저장
⬇️
입력값 -> langchain에 입력값 전달 -> 질문을 임베딩하여 벡터 형태 반환 -> 
질문 벡터값으로 벡터 DB에서 유사한 문서(청크) 검색  (시멘틱 검색) 
-> 벡터 DB에서 유사한 문서 반환 -> 반환된 문서로 프롬프트 생성 -> LLM API 전달해서 질문 -> LLM API가 답변 반환 

Embedding: 문자, 단어를 수치 벡터로 변환하는 방법
        문자열, 단어를 일련의 숫자(소수점 포함값)로 변환 -> 벡터로 표현

Vectorstore(벡터 DB): 벡터를 체계적으로 관리하는 DB 
                DB 검색시 의미적 가장 가까운 벡터 검색
                
시멘틱 검색 (Semantic Search): 문장의 의미를 이해하여 관련 문서를 검색하는 방식
                        벡터 DB에 저장된 벡터(문서 청크)와 입력값(벡터)의 
                        코사인 유사도 등을 이용하여 의미적 유사도를 계산
                        ⚠️ 시멘틱 검색은 임베딩 결과에 의존하기 때문에 다른 문서를 가져오는 경우도 존재 
                        -> 키워드 검색과 함께 사용하는하이브리드 검색으로 해결
```
PDF 업로드 및 PyMuPDF
```
pdf_file = PDF
    if pdf_file:
        pdf_text = ""
        with st.spinner("PDF 로딩 중 ..."):
            # PyMuPDF로 PDF를 읽어들인다
            pdf_doc = fitz.open(stream=pdf_file.read(), filetype="pdf")
            for page in pdf_doc:
                pdf_text += page.get_text()

        # RecursiveCharacterTextSplitter로 텍스트를 청크 단위로 분할
        text_splitter = RecursiveCharacterTextSplitter.from_tiktoken_encoder(
            model_name="text-embedding-3-small",
            # 적절한 chunk size는 PDF 종류에 따라 조정이 필요
            # 너무 크게 설정하면 여러 위치의 정보를 참조하기 어려워짐
            # 너무 작으면 하나의 청크에 충분한 문맥이 들어가지 않음
            chunk_size=500,
            chunk_overlap=0,
        )
        return text_splitter.split_text(pdf_text)
    else:
        return None

PyMuPDF에 PDF의 텍스트, 이미지 읽기 등의 기능과 다양한 파일 형식을 지원
dimensions: 출력 차원 수 변경
        출력 차원 수: 텍스트를 벡터로 변환할 때 벡터를 구성하는 숫자의 개수를 줄임
        ex)
        차원 수 5: [0.12, 1.34, 4.23, 1.32, 4.32]
        차원 수 3: [0.12, 1.33, 0.79]
            § 저장 공간 감소. 검색 속도 향상, 메모리 사용 감소
            § 검색 정확도 저하
    
    - Huggin model 사용
    langchain-huggingface sentence-transformers transformers (패키지)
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
```
⚠️ Embedding 모델은 PDF, 입력값 같은 모델을 사용할 것

## 벡터 DB <- 임베딩 결과 저장
```
def build_vector_store(pdf_text):
    with st.spinner("벡터 스토어 저장 중 ..."):
        if "vectorstore" in st.session_state:
            st.session_state.vectorstore.add_texts(pdf_text)
        else:
            # 벡터 DB 초기화와 문서 추가를 동시에 수행
            st.session_state.vectorstore = FAISS.from_texts(
                pdf_text, OpenAIEmbeddings(model="text-embedding-3-small")
            )

    - Huggin model 사용
    langchain-huggingface sentence-transformers transformers (패키지)
        embeddings = get_embedding_model()
        if "vectorstore" in st.session_state:
            st.session_state.vectorstore.add_texts(pdf_text)
        else:
            # FAISS 벡터 DB 생성 및 문서 저장
            st.session_state.vectorstore = FAISS.from_texts(
                pdf_text,
                embeddings
```
✅ langchain의 Document Loader를 사용하면 text(문자열)이 아닌 Document 객체 반환 -> from_documents 사용

## QnA
``` 
def init_qa_chain():
    llm = select_model()
    prompt = ChatPromptTemplate.from_template(
        """
    다음 배경 지식을 사용해서 사용자 질문에 답변해 주세요.
    
    ===
    배경 지식
    {context}
    
    ===
    사용자 질문
    {question}
    """
    )
    retriever = st.session_state.vectorstore.as_retriever(
        # "mmr", "similarity_score_threshold" 등도 사용 가능
        search_type="similarity",
        # 몇 개의 문서를 가져올지 설정(기본값: 4)
        search_kwargs={"k": 10},
    )
    chain = (
        {"context": retriever, "question": RunnablePassthrough()}
        | prompt
        | llm
        | StrOutputParser()
    )
    return chain

def page_ask_my_pdf():
    chain = init_qa_chain()
    if query := st.text_input("PDF에 대한 질문을 입력하세요: ", key="input"):
        st.markdown("## 답변")
        st.write_stream(chain.stream(query))

```
## 동작
```
입력된 질문을 기반으로 두 작업을 병렬 수행하여 프롬포트 구성
    - retriever로 질문과 관련된 문맥을 벡터 DB에서 context에 전달
    - RunnablePassthrough로 질문 그대로 question에 전달
-> context와 question이 포함된 프롬포트를 LLM에 전달
```
## retriever: 
입력값을 바탕으로 벡터DB를 검색 -> 관련 정보를 가져오는 객체
```
as_retriever를 사용하여 벡터값을 retriever로 변환하여 chain으로 사용
            § search_type: 검색 방법 조정
                □ similarity (default): 벡터DB를 구축할 떄 설정한 거리함수로 유사도 계산
                □ mmr: 가급적 답변이 중복되지 않도록 검색 / 비슷한 문맥 정보를 걸러냄
                □ similarity_score_threshold: 유사도의 임계값을 설정하고 임계값 이하는 제외 / 
                                    search_kwargs의 score_threshold와 함께 사용
            § search_kwargs: 그 밖의 매개변수
                □ k: 검색하고 반환할 문서 개수 (기본값: 4)
                □ score_threshold: similarity_score_threshold설정시 사용 
                            유사도 임계값을 지정 -> 임계값 이상의 문서만 반환
                □ filiter: 벡터DB에 문서를 저장할 때, 설정한 메타데이터를 기준으로 검색 결과 필터링
```
## RunnablePassthrough: 
langchin의 체인 구축시 입력된 데이터를 다음 클래스로 전달하거나 인자를 추가해서 전달하는 클래스
```
            retriever로 가져온 문맥 정보와 사용자 입력값을 추가해 프롬포트로 전달하기 위한 용도로 사용됨
                □ passed: RunnablePassthrough()으로 입력값을 그대로 전달
                □ extra: RunnablePassthrough.assign()으로 입력값을 유지한 채 새로운값 추가
                □ modified: 람다식을 사용해서 값 설정
                
        ○ 응용
            § 문자열만 chain에 입력
            invoke()는 딕셔너리 형태의 데이터를 입력으로 받는다
            -> RunnablePassthrough()으로 문자열 하나만 입력으로 전달하는 chain
            
            § chain에 여러 개의 매개변수 전달
            itemgetter를 이용하여 필요한 요스를 추출해서 각각 다른 프롬포트에 변수 할당 가능
            
            § RunnableLambda를 사용해 함수 적용
            itemgetter로 추출한 요소를 함수에 적용
            
        from langchain_core.runnables import RunnablePassthrough
        
            § 문자열만 chain에 입력
        chain = RunnablePassthrough()
        result = chain.invoke("안녕하세요")
        print(result)
        
        from operator import itemgetter
        from langchain_core.runnables import RunnableParallel
        
            § chain에 여러 개의 매개변수 전달
        chain = RunnableParallel(
            name=itemgetter("name"),
            age=itemgetter("age"))
        result = chain.invoke({
            "name": "이름",
            "age": 20,})
        print(result)
        
            § RunnableLambda를 사용해 함수 적용
        from langchain_core.runnables import (RunnableParallel,RunnableLambd)
        # 일반 Python 함수
        def calculate(value):
            return value * 3
        chain = RunnableParallel(
            name=itemgetter("name"),
            mult=itemgetter("num") | RunnableLambda(calculate))
        result = chain.invoke({
            "name": "이름",
            "num": 5})
        print(result)
```