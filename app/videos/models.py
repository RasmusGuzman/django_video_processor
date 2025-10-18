from django.db import models
from django.contrib.auth.models import User


class Video(models.Model):
    owner = models.ForeignKey(User, on_delete=models.CASCADE, related_name='videos')
    name = models.CharField(max_length=250)
    total_likes = models.PositiveIntegerField(default=0)
    created_at = models.DateTimeField(auto_now_add=True)
    is_published = models.BooleanField(default=False)

    def __str__(self):
        return self.name


class VideoFile(models.Model):
    video = models.ForeignKey(Video, related_name='files', on_delete=models.CASCADE)
    file = models.FileField(upload_to='videos/')
    quality = models.CharField(max_length=4, choices=[
        ('HD', 'High Definition'),
        ('FHD', 'Full High Definition'),
        ('4K', '4K Definition')
    ])

    def __str__(self):
        return f"{self.video.name}-{self.quality}"


class Like(models.Model):
    user = models.ForeignKey(User, on_delete=models.CASCADE)
    video = models.ForeignKey(Video, on_delete=models.CASCADE)
    liked_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        unique_together = ['user', 'video']