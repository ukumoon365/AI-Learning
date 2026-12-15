# Chapter 6 Practice
## Image_Recognizer
이미지 인식 기능을 지원하는 모델에서는 URL, Base64로 인코딩된 이미지를 함께 전달하는 방식으로 활용 가능

✔️ 이미지 처리 모드

✅ GPT의 경우 이미지 인식 기능에 저해상도 모드, 고해상도 모드가 존재
        ○ 저해상도: 512x512 픽셀 크기로 축소 -> 고정된 토큰만 사용 -> 비용 절감 (이미지 1장당 85토큰 고정 소비)
        ○ 고해상도: 이미지 내부 기중네따라 조정 -> 512픽셀 단위로 타일 나누어 분석 -> 비용은 증가 / 자세한 분석 가능
        
    GPT의 경우
    detail 파라미터: low, high, auto 세가지 옵션 / 기본값은 auto
    
    
⚠️ 이미지 인식 기능의 한계
    모델 별 이미지 인식의 한계가 있음 공식 페이지를 참고 할 것

✔️ st.file_uploader
    이미지를 업로드하는 컴포넌트
    
    파리미터
        ○ label: 파일 업로드 창에 표시되는 레이블
        ○ type: 업로드 가능한 파일 확장자를 배열로 지정 / 기본값은 None -> 모든 확장자 허용
        ○ accept_multiple_files: True로 설정시 여러 파일을 동시 업로드 가능 / 기본값 False
        ○ key: 위젯의 고유 키로 사용할 문자열 or 정수
        ○ help: 파일 업로더 옆에 표시되는 도움말 툴팁
        ○ on_change: 파일이 업로드되면 자동으로 호출될 함수 지정
        ○ disabled: 파일 업로더를 비활성화 여부를 설정하는 boolean값 / 기본 False
        ○ label_visibilty: 레이블 표시 여부를 설정 / 기본값 visible / hidden 설정 시 레이블 표시는 안되지만 빈 공간으로 남음

    ✅ streamit의 file_uploader는 사용자가 파일을 한 번 업로드하면 페이지를 새로고침 하지않는 한 파일 계속 유지
    # clear_on_submit True설정
        with st.form("my-form", clear_on_submit=True): 
    -> 업로드 버튼을 누를 때마다 파일을 다시 선택하도록 설정 (True)
    기본값 false 
    
    
    ✅ 기본 업로드 할 수 있는 파일 크기는 200MB 
        - sever.maxUploadSize로 변경 가능
    

✔️ 이미지 인식 기능 요청
    1) 이미지 URL을 지정하는 방법
    res = llm.invoke([(
    "user", [ {"type": "text", "text": user.input}, 
    {"type": "image_url", 
    "image_url": {"url": 이미지 주소, "detail": 설정값}
                    }
                ]
            )
        ]
    )
    

    2) base64로 인코딩된 이미지를 지정
  image_base64 = base64.b64encode(uploaded_file.getvalue()).decode("utf-8")
            image = (f"data:{uploaded_file.type};base64,{image_base64}")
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


✅ 1,2 모두 여러개의 이미지 처리 가능

Streamlit에서 이미지 표시
st.markdown("질문")
st.write(user_input)
st.image(uploaded_file)
st.markdown("답변")
st.write_stream(generate_response(query))

주요 파라미터
매개변수	자료형	기본값	설명
image	다양한 자료형	필수	출력할 이미지 파일, 경로, URL, 이미지 데이터
caption	str	None	이미지 아래에 표시할 설명
width	int / str	"content"	이미지 너비 (픽셀 또는 "stretch", "content")
clamp	bool	False	이미지 픽셀값을 0~255 범위로 제한
channels	str	"RGB"	이미지의 색상 채널 순서 (RGB 또는 BGR)
output_format	str	"auto"	이미지 전송 형식 (JPEG, PNG, auto)
link	str	None	이미지 클릭 시 이동할 URL
alt	str	None	이미지 대체 텍스트 (접근성 지원)
use_column_width	str / bool	"auto"	컬럼 너비에 따른 이미지 크기 조절 (구버전 매개변수)
└ "auto"	str	-	원본 크기를 유지하되 컬럼 너비를 초과하지 않음
└ "always" / True	str / bool	-	컬럼 너비에 맞춰 이미지 확장
└ "never" / False	str / bool	-	이미지 원본 크기 유지
