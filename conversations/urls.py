from django.urls import path
from .views import chat_home, new_conversation, delete_conversation, view_shared_prompt

app_name = 'conversations'

urlpatterns = [
    path('', chat_home, name='chat_home'),
    path('new/', new_conversation, name='new_conversation'),
    path('delete/<int:conversation_id>/', delete_conversation, name='delete_conversation'),
    path('shared/<str:share_url>/', view_shared_prompt, name='view_shared_prompt'),
]