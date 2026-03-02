from django.urls import path
from . import views

app_name = 'results'

urlpatterns = [
    path('', views.login_view, name='login'),
    path('result/', views.result_detail_view, name='result_detail'),
    path('logout/', views.logout_view, name='logout'),
]
