from openai import OpenAI
import os
import json
from datetime import datetime
from dotenv import load_dotenv
import sys
import time
load_dotenv()
client = OpenAI(api_key=os.getenv("OPENAI_API_KEY"))

def stream_with_status(prompt):
    """상태 표시와 함께 스트리밍"""
    import itertools
    import threading

    # 로딩 애니메이션
    def show_loading():
        spinner = itertools.cycle(['⠋', '⠙', '⠹', '⠸', '⠼', '⠴', '⠦', '⠧', '⠇', '⠏'])
        while not done:
            sys.stdout.write(f'\r{next(spinner)} AI가 생각 중...')
            sys.stdout.flush()
            time.sleep(0.1)

    # 로딩 시작
    done = False
    loading_thread = threading.Thread(target=show_loading)
    loading_thread.start()

    # API 호출
    stream = client.chat.completions.create(
        model="gpt-4o-mini",
        messages=[{"role": "user", "content": prompt}],
        stream=True
    )

    # 첫 응답이 오면 로딩 중지
    first_chunk = True
    for chunk in stream:
        if first_chunk:
            done = True
            loading_thread.join()
            sys.stdout.write('\r' + ' ' * 20 + '\r')  # 로딩 텍스트 지우기
            print("🤖 AI: ", end='')
            first_chunk = False

        if chunk.choices[0].delta.content is not None:
            print(chunk.choices[0].delta.content, end='', flush=True)

    print()

stream_with_status("의료 AI 시장에 대해서 알려줘!")