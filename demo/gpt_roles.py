# 1. 필요한 것들 가져오기
from openai import OpenAI
import os
from dotenv import load_dotenv

# 2. API 키 로드
load_dotenv()

# 3. OpenAI 클라이언트 생성
client = OpenAI(api_key=os.getenv("OPENAI_API_KEY"))
import datetime

def test_roles():
    # # 1. system 역할 없이
    # response1 = client.chat.completions.create(
    #     model="gpt-4o-mini",
    #     messages=[
    #         {"role": "user", "content": "1+1은?"}
    #     ]
    # )
    # print("기본 응답:", response1.choices[0].message.content)

    system_prompt = f"""너는 중학생 국어 AI튜터야. 학생들이 국어에 대한 질문에는 자세하고 친절하게 대답해. 그런데, 국어 학습 이외의 내용을 질문하면
    "너 벌점 10점!!"이라고 말해줘.
    """

    # 2. system 역할 추가
    response2 = client.chat.completions.create(
        model="gpt-4o-mini",
        messages=[
            {"role": "system", "content": system_prompt},
            {"role": "user", "content": "나는 국어 학습을 열심히 하고 싶은데, 배가 고파서 잘 안되네. 오늘 점심은 떡볶이가 좋을까 자장면이 좋을까??"}
        ]
    )
    print("5살 응답:", response2.choices[0].message.content)

test_roles()

# 1:35까지 시스템 프롬프트를 통해서 AI의 응답이 어떠한지 경험해 보겠습니다!!
