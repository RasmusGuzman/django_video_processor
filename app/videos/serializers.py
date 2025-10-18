from rest_framework.serializers import ModelSerializer, Serializer, CharField, IntegerField

from .models import Video, VideoFile, Like


class VideoFileSerializer(ModelSerializer):
    class Meta:
        model = VideoFile
        fields = ['file', 'quality']


class VideoSerializer(ModelSerializer):
    files = VideoFileSerializer(source='files.all', many=True, read_only=True)

    class Meta:
        model = Video
        fields = ['id', 'owner', 'name', 'total_likes', 'created_at', 'is_published', 'files']


class LikeSerializer(ModelSerializer):
    class Meta:
        model = Like
        fields = ['user', 'video']

class UserStatsSerializer(Serializer):
    username = CharField()
    likes_sum = IntegerField()


