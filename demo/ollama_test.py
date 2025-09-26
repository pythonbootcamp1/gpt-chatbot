from openai import OpenAI
from dotenv import load_dotenv
import os
load_dotenv()
# 클라이언트 구성: base_url을 Ollama 엔드포인트로, api_key는 dummy 값 사용
client = OpenAI(
    base_url=os.getenv("OLLAMA_BASE_URL"),
    api_key="ollama",  # 실제 인증은 Ollama 내부가 처리하므로 unused
)

response = client.chat.completions.create(
    model=os.getenv("OLLAMA_MODEL"),
    messages=[
        # {"role": "system", "content": "너는 정보를 토대로 해서 레포트를 작성하는 역할을 해. 레포트 작성 시 서론 본론 결론 구조를 갖춰서 작성해."},
        {"role": "user", "content": "너는 언제까지의 정보로 학습되어 있니??"},
    ],
)

print(response.choices[0].message.content)
