# ai로 하여금 질문 내용에 따라서 고급인지 아닌지 판단하면 됩니다.

from openai import OpenAI
import os
import json
from datetime import datetime
from dotenv import load_dotenv

load_dotenv()
client = OpenAI(api_key=os.getenv("OPENAI_API_KEY"))
models = ["gpt-4o-mini","gpt-4o","gpt-5"]
def ai_routing(model,question):
    messages = [{"role": "system", 
    "content": "너는 질문 내용에 따라서 고급인지 아닌지 판단하는 역할을 해. 고급인지 아닌지 판단하고 그 결과를 '고급' 또는 '심플'로 반환해."}]
    messages.append({"role": "user", "content": question})
    response = client.chat.completions.create(model=model, messages=messages, temperature=1)
    return model,response.choices[0].message.content

for model in models:
    output = ai_routing(model, "한국의 AI산업의 발전을 위해서 정부의 각 부처에서 준비하고 실행해야 할 내용을 정리해줘")
    print(output[0],":",output[1])


# output = ai_routing("나는 중학생이야. 나는 중학생 국어 학습을 열심히 하고 싶어. 나는 중학생 국어 학습을 열심히 하고 싶어.")
# output = ai_routing("한국의 AI산업의 발전을 위해서 정부의 각 부처에서 준비하고 실행해야 할 내용을 정리해줘")
# output = ai_routing("f(x) = x^2 + 2x + 1의 도함수를 알려줘")
# print(output)

# if output == "고급":
#     model = "gpt-5o"
# else:
#     model = "gpt-4o-mini"