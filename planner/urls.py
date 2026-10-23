from django.urls import path
from .views import api_dispatch

urlpatterns = [path("api/<str:module>/<str:method>/", api_dispatch, name="api_dispatch")]
