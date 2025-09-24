import os
from dotenv import load_dotenv

load_dotenv()

api_key = os.getenv("OPENAI_API_KEY")
print("API_KEY: ",api_key)

# 11:35까지 실습 환경 구성 확인하겠습니다!
# pip install openai python-dotenv