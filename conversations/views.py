from django.shortcuts import render, get_object_or_404
from django.contrib.auth.decorators import login_required
from django.http import JsonResponse
from django.views.decorators.http import require_POST
from .models import Conversation, Message, SharedPrompt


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
    return render(request, 'conversations/chat_home.html', context)


@login_required
@require_POST
def new_conversation(request):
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


def view_shared_prompt(request, share_url):
    return render(request, 'conversations/shared_prompt.html')
