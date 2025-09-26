from django.urls import path
from .views import (
    send_message,
    send_message_stream,
    get_conversation_prompt,
    share_conversation,
    unshare_conversation,
    view_shared_prompt
)

app_name = 'api'

urlpatterns = [
    path('send-message/', send_message, name='send_message'),
    path('send-message-stream/', send_message_stream, name='send_message_stream'),
    path('conversation/<int:conversation_id>/prompt/', get_conversation_prompt, name='get_conversation_prompt'),
    path('conversation/<int:conversation_id>/share/', share_conversation, name='share_conversation'),
    path('conversation/<int:conversation_id>/unshare/', unshare_conversation, name='unshare_conversation'),
    path('shared/<str:share_url>/', view_shared_prompt, name='view_shared_prompt'),
]