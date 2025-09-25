"""
테스트 스크립트: 프롬프트 조회 및 공유 시스템 테스트
"""

import os
import django

os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'config.settings')
django.setup()

from conversations.models import Conversation, Message, SharedPrompt
from django.contrib.auth.models import User

def test_prompt_system():
    print("프롬프트 조회 및 공유 시스템 테스트 시작...\n")

    # 1. 테스트 데이터 확인
    print("1. 기존 대화 데이터 확인")
    conversations = Conversation.objects.all()
    print(f"   - 전체 대화 수: {conversations.count()}")

    if conversations.exists():
        conv = conversations.first()
        print(f"   - 첫 번째 대화: {conv.title}")
        print(f"   - 시스템 프롬프트 저장 여부: {'있음' if conv.system_prompt else '없음'}")
        print(f"   - 공유 토큰: {conv.share_token}")
        print(f"   - 공유 상태: {'공유됨' if conv.is_shared else '비공유'}")

        # 2. 메시지 확인
        messages = conv.messages.all()
        print(f"\n2. 메시지 확인")
        print(f"   - 메시지 수: {messages.count()}")

        # 3. 공유 프롬프트 테스트
        print(f"\n3. 공유 프롬프트 생성 테스트")
        shared, created = SharedPrompt.objects.get_or_create(
            conversation=conv
        )

        if created:
            print(f"   - 새 공유 프롬프트 생성됨")
        else:
            print(f"   - 기존 공유 프롬프트 사용")

        print(f"   - 공유 URL: /shared/{shared.share_url}/")
        print(f"   - 조회수: {shared.view_count}")

        # 4. 대화 공유 상태 업데이트
        if not conv.is_shared:
            conv.is_shared = True
            conv.save()
            print(f"\n4. 대화 공유 상태 업데이트됨")

    else:
        print("   - 테스트할 대화가 없습니다. 먼저 대화를 생성해주세요.")

    print("\n테스트 완료!")

    # 5. 시스템 상태 요약
    print("\n=== 시스템 상태 요약 ===")
    print(f"총 사용자 수: {User.objects.count()}")
    print(f"총 대화 수: {Conversation.objects.count()}")
    print(f"공유된 대화 수: {Conversation.objects.filter(is_shared=True).count()}")
    print(f"공유 프롬프트 수: {SharedPrompt.objects.count()}")
    print(f"활성 공유 프롬프트: {SharedPrompt.objects.filter(is_active=True).count()}")

if __name__ == "__main__":
    test_prompt_system()