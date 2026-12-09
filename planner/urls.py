from django.urls import path

from . import views

urlpatterns = [path("<str:service>/<str:method>/", views.call)]
