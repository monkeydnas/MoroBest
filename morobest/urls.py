from django.contrib import admin
from django.urls import path
from movies import views

urlpatterns = [
    path("admin/", admin.site.urls),
    path("", views.home, name="home"),
    path("recommend/", views.recommend, name="recommend"),
    path("movie/<str:movie_id>/", views.movie_detail, name="movie_detail"),
]