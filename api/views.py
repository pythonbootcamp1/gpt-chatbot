from django.shortcuts import get_object_or_404
from django.contrib.auth.decorators import login_required
from django.http import JsonResponse, StreamingHttpResponse
from django.views.decorators.csrf import csrf_exempt
from django.views.decorators.http import require_POST, require_GET
from django.conf import settings
from openai import OpenAI
import json
from conversations.models import Conversation, Message, SharedPrompt


@login_required
@require_POST
def send_message(request):
    try:
        data = json.loads(request.body)
        user_message = data.get('message', '').strip()
        conversation_id = data.get('conversation_id')

        if not user_message:
            return JsonResponse({'error': 'Message is required'}, status=400)

        system_prompt = """너는 중학생 대상으로 국어 학습을 도와주는 AI 튜터야. 학생들이 국어에 대한 질문에는 자세하고 친절하게 서론 본론 결론 구조를 갖춰서 대답해. 그런데, 국어 학습 이외의 내용을 질문하면 "너 벌점 10점!!"이라고 말해줘. 출력은 md 형식으로 해줘"""

        if conversation_id:
            conversation = get_object_or_404(
                Conversation,
                id=conversation_id,
                user=request.user,
                is_active=True
            )
        else:
            conversation = Conversation.objects.create(
                user=request.user,
                title=user_message[:50] + '...' if len(user_message) > 50 else user_message,
                system_prompt=system_prompt
            )

        Message.objects.create(
            conversation=conversation,
            role='user',
            content=user_message
        )

        messages = conversation.messages.all()
        messages_for_api = [
            {'role': msg.role, 'content': msg.content}
            for msg in messages
        ]

        client = OpenAI(api_key=settings.OPENAI_API_KEY)
        response = client.chat.completions.create(
            model="gpt-4o-mini",
            messages=[
                {"role": "system", "content": conversation.system_prompt or system_prompt},
                *messages_for_api
            ]
        )

        ai_response = response.choices[0].message.content

        Message.objects.create(
            conversation=conversation,
            role='assistant',
            content=ai_response
        )

        conversation.save()

        return JsonResponse({
            'response': ai_response,
            'conversation_id': conversation.id,
            'conversation_title': conversation.title
        })

    except Exception as e:
        return JsonResponse({'error': str(e)}, status=500)


@login_required
@require_GET
def get_conversation_prompt(request, conversation_id):
    try:
        conversation = get_object_or_404(
            Conversation,
            id=conversation_id,
            user=request.user,
            is_active=True
        )

        messages = conversation.messages.all()

        return JsonResponse({
            'conversation_id': conversation.id,
            'title': conversation.title,
            'system_prompt': conversation.system_prompt or """너는 중학생 대상으로 국어 학습을 도와주는 AI 튜터야. 학생들이 국어에 대한 질문에는 자세하고 친절하게 대답해. 그런데, 국어 학습 이외의 내용을 질문하면 "너 벌점 10점!!"이라고 말해줘""",
            'messages': [
                {
                    'role': msg.role,
                    'content': msg.content,
                    'created_at': msg.created_at.isoformat()
                }
                for msg in messages
            ],
            'is_shared': conversation.is_shared,
            'share_token': str(conversation.share_token) if conversation.is_shared else None
        })

    except Exception as e:
        return JsonResponse({'error': str(e)}, status=500)


@login_required
@require_POST
def share_conversation(request, conversation_id):
    try:
        conversation = get_object_or_404(
            Conversation,
            id=conversation_id,
            user=request.user,
            is_active=True
        )

        conversation.is_shared = True
        conversation.save()

        shared_prompt, created = SharedPrompt.objects.get_or_create(
            conversation=conversation
        )

        share_url = f"{request.scheme}://{request.get_host()}/shared/{shared_prompt.share_url}"

        return JsonResponse({
            'success': True,
            'share_url': share_url,
            'share_token': str(conversation.share_token)
        })

    except Exception as e:
        return JsonResponse({'error': str(e)}, status=500)


@login_required
@require_POST
def unshare_conversation(request, conversation_id):
    try:
        conversation = get_object_or_404(
            Conversation,
            id=conversation_id,
            user=request.user,
            is_active=True
        )

        conversation.is_shared = False
        conversation.save()

        SharedPrompt.objects.filter(conversation=conversation).update(is_active=False)

        return JsonResponse({'success': True})

    except Exception as e:
        return JsonResponse({'error': str(e)}, status=500)


@login_required
@require_POST
def send_message_stream(request):
    try:
        data = json.loads(request.body)
        user_message = data.get('message', '').strip()
        conversation_id = data.get('conversation_id')

        if not user_message:
            return JsonResponse({'error': 'Message is required'}, status=400)

        system_prompt = """너는 중학생 대상으로 국어 학습을 도와주는 AI 튜터야. 학생들이 국어에 대한 질문에는 자세하고 친절하게 대답해. 그런데, 국어 학습 이외의 내용을 질문하면 "너 벌점 10점!!"이라고 말해줘. 응답은 Markdown 형식으로 작성해줘."""

        if conversation_id:
            conversation = get_object_or_404(
                Conversation,
                id=conversation_id,
                user=request.user,
                is_active=True
            )
        else:
            conversation = Conversation.objects.create(
                user=request.user,
                title=user_message[:50] + '...' if len(user_message) > 50 else user_message,
                system_prompt=system_prompt
            )

        Message.objects.create(
            conversation=conversation,
            role='user',
            content=user_message
        )

        messages = conversation.messages.all()
        messages_for_api = [
            {'role': msg.role, 'content': msg.content}
            for msg in messages
        ]

        def generate_response():
            client = OpenAI(api_key=settings.OPENAI_API_KEY)

            yield f"data: {json.dumps({'type': 'start', 'conversation_id': conversation.id, 'conversation_title': conversation.title})}\n\n"

            stream = client.chat.completions.create(
                model="gpt-4o-mini",
                messages=[
                    {"role": "system", "content": conversation.system_prompt or system_prompt},
                    *messages_for_api
                ],
                stream=True
            )

            full_response = ""
            for chunk in stream:
                if chunk.choices[0].delta.content is not None:
                    content = chunk.choices[0].delta.content
                    full_response += content
                    yield f"data: {json.dumps({'type': 'content', 'content': content})}\n\n"

            Message.objects.create(
                conversation=conversation,
                role='assistant',
                content=full_response
            )

            conversation.save()

            yield f"data: {json.dumps({'type': 'done'})}\n\n"

        response = StreamingHttpResponse(generate_response(), content_type='text/event-stream')
        response['Cache-Control'] = 'no-cache'
        response['X-Accel-Buffering'] = 'no'
        return response

    except Exception as e:
        return JsonResponse({'error': str(e)}, status=500)


def view_shared_prompt(request, share_url):
    try:
        shared_prompt = get_object_or_404(
            SharedPrompt,
            share_url=share_url,
            is_active=True
        )

        shared_prompt.view_count += 1
        shared_prompt.save()

        conversation = shared_prompt.conversation
        messages = conversation.messages.all()

        return JsonResponse({
            'title': conversation.title,
            'system_prompt': conversation.system_prompt or """너는 중학생 대상으로 국어 학습을 도와주는 AI 튜터야. 학생들이 국어에 대한 질문에는 자세하고 친절하게 대답해. 그런데, 국어 학습 이외의 내용을 질문하면 "너 벌점 10점!!"이라고 말해줘""",
            'messages': [
                {
                    'role': msg.role,
                    'content': msg.content,
                    'created_at': msg.created_at.isoformat()
                }
                for msg in messages
            ],
            'view_count': shared_prompt.view_count,
            'created_at': conversation.created_at.isoformat()
        })

    except Exception as e:
        return JsonResponse({'error': str(e)}, status=500)
