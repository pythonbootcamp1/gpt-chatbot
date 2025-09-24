from django.urls import path
from .views import CustomLoginView, signup_view, logout_view, chat_home, send_message, new_conversation, delete_conversation

urlpatterns = [
    path('', chat_home, name='chat_home'),
    path('login/', CustomLoginView.as_view(), name='login'),
    path('signup/', signup_view, name='signup'),
    path('logout/', logout_view, name='logout'),
    path('send-message/', send_message, name='send_message'),
    path('new-conversation/', new_conversation, name='new_conversation'),
    path('delete-conversation/<int:conversation_id>/', delete_conversation, name='delete_conversation'),
]