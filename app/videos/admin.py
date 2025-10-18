from django.contrib import admin
from .models import Video, VideoFile, Like

@admin.register(Video)
class VideoAdmin(admin.ModelAdmin):
    list_display = ('name', 'owner', 'is_published', 'total_likes', 'created_at')
    list_filter = ('is_published', 'owner')
    search_fields = ('name', 'owner__username')
    readonly_fields = ('total_likes', 'created_at')

@admin.register(VideoFile)
class VideoFileAdmin(admin.ModelAdmin):
    list_display = ('video', 'file', 'quality')
    list_filter = ('quality',)

@admin.register(Like)
class LikeAdmin(admin.ModelAdmin):
    list_display = ('user', 'video', 'liked_at')
    list_filter = ('user', 'video')