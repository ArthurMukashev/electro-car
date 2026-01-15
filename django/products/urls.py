from django.urls import path

from . import views

app_name = 'products'

urlpatterns = [
    path('', views.IndexView.as_view(), name='index'),
    path('telegram/', views.TelegramView.as_view(), name='telegram'),
    path('privacy/', views.get_privacy, name='privacy'),
    path('<str:slug>/', views.DetailView.as_view(), name='detail'),
]
