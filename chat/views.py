from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth import login, logout
from django.contrib.auth.decorators import login_required
from django.contrib.auth.views import LoginView
from django.http import JsonResponse
from django.views.decorators.csrf import csrf_exempt
from django.views.decorators.http import require_POST
from django.conf import settings
from openai import OpenAI
import json

from .models import Conversation, Message
from .forms import SignUpForm


class CustomLoginView(LoginView):
    template_name = 'chat/login.html'
    redirect_authenticated_user = True


def signup_view(request):
    if request.method == 'POST':
        form = SignUpForm(request.POST)
        if form.is_valid():
            user = form.save()
            login(request, user)
            return redirect('chat_home')
    else:
        form = SignUpForm()
    return render(request, 'chat/signup.html', {'form': form})


def logout_view(request):
    logout(request)
    return redirect('login')


@login_required
def chat_home(request):
    conversations = request.user.conversations.filter(is_active=True)
    conversation_id = request.GET.get('conversation')

    current_conversation = None
    messages = []

    if conversation_id:
        current_conversation = get_object_or_404(
            Conversation,
            id=conversation_id,
            user=request.user,
            is_active=True
        )
        messages = current_conversation.messages.all()

    context = {
        'conversations': conversations,
        'current_conversation': current_conversation,
        'messages': messages,
    }
    return render(request, 'chat/chat_home.html', context)


@login_required
@require_POST
def send_message(request):
    try:
        data = json.loads(request.body)
        user_message = data.get('message', '').strip()
        conversation_id = data.get('conversation_id')

        if not user_message:
            return JsonResponse({'error': 'Message is required'}, status=400)

        # Get or create conversation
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
                title=user_message[:50] + '...' if len(user_message) > 50 else user_message
            )

        # Save user message
        Message.objects.create(
            conversation=conversation,
            role='user',
            content=user_message
        )

        # Get all messages in conversation for context
        messages = conversation.messages.all()
        messages_for_api = [
            {'role': msg.role, 'content': msg.content}
            for msg in messages
        ]

        # Call OpenAI API
        client = OpenAI(api_key=settings.OPENAI_API_KEY)
        response = client.chat.completions.create(
            model="gpt-4o-mini",
            messages=[
                {"role": "system", "content": """너는 중학생 대상으로 국어 학습을 도와주는 AI 튜터야. 학생들이 국어에 대한 질문에는 자세하고 친절하게 대답해. 그런데, 국어 학습 이외의 내용을 질문하면 "너 벌점 10점!!"이라고 말해줘"""},
                *messages_for_api
            ]
        )

        ai_response = response.choices[0].message.content

        # Save AI response
        Message.objects.create(
            conversation=conversation,
            role='assistant',
            content=ai_response
        )

        conversation.save()  # Update updated_at

        return JsonResponse({
            'response': ai_response,
            'conversation_id': conversation.id,
            'conversation_title': conversation.title
        })

    except Exception as e:
        return JsonResponse({'error': str(e)}, status=500)


@login_required
@require_POST
def new_conversation(request):
    # Simply return success, actual conversation will be created when first message is sent
    return JsonResponse({'status': 'ok'})


@login_required
@require_POST
def delete_conversation(request, conversation_id):
    conversation = get_object_or_404(
        Conversation,
        id=conversation_id,
        user=request.user
    )
    conversation.is_active = False
    conversation.save()
    return JsonResponse({'status': 'ok'})
