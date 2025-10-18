from django.db.models.functions import Coalesce
from rest_framework import viewsets, mixins, permissions, status, generics
from rest_framework.decorators import action
from rest_framework.permissions import IsAdminUser
from rest_framework.response import Response
from django_filters.rest_framework import DjangoFilterBackend
from django.contrib.auth.models import User
from django.db.models import Q, Subquery, Sum, OuterRef, Value
from django.db import transaction
from drf_spectacular.utils import extend_schema, inline_serializer
from rest_framework import serializers

from .models import Video, VideoFile, Like
from .permissions import IsStaffPermission
from .serializers import VideoSerializer, VideoFileSerializer, LikeSerializer, UserStatsSerializer


class VideoViewSet(mixins.RetrieveModelMixin, mixins.ListModelMixin, viewsets.GenericViewSet):
    queryset = Video.objects.all()
    serializer_class = VideoSerializer
    permission_classes = [permissions.IsAuthenticatedOrReadOnly]

    def get_queryset(self):
        queryset = super().get_queryset()
        user = self.request.user

        # Проверяем, что пользователь авторизован
        if not user.is_authenticated:
            return queryset.filter(is_published=True).order_by('-created_at')

        if not user.is_staff:
            return queryset.filter(Q(is_published=True) | Q(owner=user)).order_by('-created_at')

        return queryset

    @extend_schema(responses={status.HTTP_201_CREATED: None})
    @action(detail=True, methods=['post'], permission_classes=[permissions.IsAuthenticated])
    def like(self, request, pk=None):
        video = self.get_object()
        with transaction.atomic():
            try:
                like = Like.objects.select_for_update().get(user=request.user, video=video)
                like.delete()
                video.total_likes -= 1
                video.save()
                return Response({"message": "Like removed"}, status=status.HTTP_200_OK)
            except Like.DoesNotExist:
                Like.objects.create(user=request.user, video=video)
                video.total_likes += 1
                video.save()
                return Response({"message": "Liked successfully"}, status=status.HTTP_201_CREATED)

    @extend_schema(responses={status.HTTP_200_OK: inline_serializer(
        name="ListOfIds",
        fields={"ids": serializers.ListField(child=serializers.IntegerField())})})
    @action(detail=False, methods=['get'], permission_classes=[IsStaffPermission])
    def ids(self, request):
        videos = self.get_queryset().filter(is_published=True).values_list('id', flat=True)
        return Response(videos)

    @extend_schema(responses={status.HTTP_200_OK: UserStatsSerializer(many=True)})
    @action(
        detail=False,
        methods=['get'],
        permission_classes=[IsStaffPermission],
        url_path="statistics-subquery"
    )
    def statistics_subquery(self, request):
        # Создаем подзапрос с агрегацией для каждого пользователя
        likes_subquery = Video.objects.filter(
            owner=OuterRef('pk'),
            is_published=True
        ).values('owner').annotate(
            likes_sum=Sum('total_likes')
        ).values('likes_sum')[:1]

        users = User.objects.annotate(
            likes_sum=Coalesce(Subquery(likes_subquery), Value(0))
        ).order_by('-likes_sum')

        serializer = UserStatsSerializer(users, many=True)
        return Response(serializer.data)


    @extend_schema(responses={status.HTTP_200_OK: UserStatsSerializer(many=True)})
    @action(
        detail=False,
        methods=['get'],
        permission_classes=[IsAdminUser],
        url_path="statistics-group-by"
    )
    def statistics_group_by(self, request):
        # Группировка через JOIN
        users = User.objects.annotate(
            likes_sum=Sum('videos__total_likes')
        ).filter(
            videos__is_published=True
        ).order_by('-likes_sum')

        serializer = UserStatsSerializer(users, many=True)
        return Response(serializer.data)