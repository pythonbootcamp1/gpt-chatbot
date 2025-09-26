from openai import OpenAI
import json
import os
from dotenv import load_dotenv

load_dotenv()
client = OpenAI(base_url=os.getenv("OLLAMA_BASE_URL"))

system_prompt = """
너는 사용자에게 도움이 되는 정보를 제공하는 역할을 해.
그런데, 외부 도구를 이용하려면
{"name":도구이름,"args":{매개변수1:값1, 매개변수2:값2...}}
형식으로 응답하면 돼.
네가 쓸수 있는 도구는
{get_current_time():현재시간을 알수 있음}
"""

user_prompt = "지금 몇시야?"
response = client.chat.completions.create(
    model=os.getenv("OLLAMA_MODEL"),
    messages=[
        {"role": "system", "content": system_prompt},
        {"role": "user", "content": user_prompt}
    ]
)
print(response.choices[0].message.content)
pass