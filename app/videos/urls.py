from django.urls import path, include
from rest_framework.routers import SimpleRouter
from .views import VideoViewSet


app_name = "videos"

router = SimpleRouter()
router.register("", VideoViewSet)


urlpatterns = [
    path("v1/videos/", include(router.urls)),
]
