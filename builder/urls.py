from django.urls import path
from . import views

urlpatterns = [ 
    path('', views.home, name='home'),
    path('chat/', views.chat, name='chat'),
    path('chat/api/', views.chat_api, name='chat_api'),
    path('site/<slug:slug>/', views.render_site, name='render_site'),
]
