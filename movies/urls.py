from django.urls import path
from . import views

urlpatterns = [
    path('', views.home),
    path('movie/<str:movie_id>/', views.movie_detail),
    path('recommend/', views.recommend),
    path('rate/', views.rate),
]