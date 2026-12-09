from django.contrib import admin
from django.urls import path
from movies import views

urlpatterns = [
    path("admin/", admin.site.urls),
    path("", views.home),
    path("recommend/", views.recommend),
    path("movie/<str:movie_id>/", views.movie_detail),
    path("rate/", views.rate),
    path("register/", views.register),
    path("login/", views.login),
]