from django.contrib import admin
from django.urls import path
from api.views import ChatAPI

urlpatterns = [
    path('admin/', admin.site.urls),
    path('api/chat/', ChatAPI.as_view()),
]