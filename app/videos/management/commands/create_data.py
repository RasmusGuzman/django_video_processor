import random
from django.core.management.base import BaseCommand
from django.utils import timezone
from django.utils.crypto import get_random_string
from django.contrib.auth.models import User
from videos.models import Video, VideoFile, Like  # Замените на ваш путь к моделям


class Command(BaseCommand):
    help = 'Создает тестовые данные: 10000 пользователей и 100000 видео'

    def add_arguments(self, parser):
        parser.add_argument(
            '--users',
            type=int,
            default=10000,
            help='Количество пользователей для создания'
        )
        parser.add_argument(
            '--videos',
            type=int,
            default=100000,
            help='Количество видео для создания'
        )
        parser.add_argument(
            '--batch-size',
            type=int,
            default=100,
            help='Размер батча для создания пользователей'
        )

    def create_users(self, count, batch_size):
        self.stdout.write(f'Создание {count} пользователей...')
        for start in range(0, count, batch_size):
            end = min(start + batch_size, count)
            self.stdout.write(f'Создаем пользователей {start}-{end}...')

            users = []
            for i in range(start, end):
                username = f'user_{get_random_string(8)}'
                email = f'{username}@example.com'
                user = User(
                    username=username,
                    email=email,
                    first_name=f'First{i}',
                    last_name=f'Last{i}'
                )
                user.set_password('testpassword')
                users.append(user)

            User.objects.bulk_create(users)

        return User.objects.all()[:count]

    def create_videos(self, users, total_videos):
        self.stdout.write(f'Создание {total_videos} видео...')
        titles = [
            'Видеоурок по Python',
            'Как создать веб-приложение',
            'Основы Django',
            'Продвинутая работа с ORM',
            'Оптимизация запросов',
            'Тестирование в Django',
            'Работа с API',
            'Микросервисы',
            'DevOps практики',
            'Масштабирование приложений'
        ]

        videos = []
        for _ in range(total_videos):
            user = random.choice(users)
            video = Video(
                owner=user,
                name=random.choice(titles),
                total_likes=random.randint(0, 1000),
                created_at=timezone.now(),
                is_published=True
            )
            videos.append(video)

            if len(videos) >= 1000:
                Video.objects.bulk_create(videos)
                videos = []

        if videos:
            Video.objects.bulk_create(videos)

    def create_video_files(self, videos):
        self.stdout.write('Создание файлов видео...')
        qualities = ['HD', 'FHD', '4K']
        for video in videos:
            for _ in range(random.randint(1, 3)):
                VideoFile.objects.create(
                    video=video,
                    quality=random.choice(qualities)
                )

    def create_likes(self, videos, users):
        self.stdout.write('Создание лайков...')
        for video in random.sample(list(videos), 1000):
            likers = random.sample(list(users), random.randint(1, 5))
            for user in likers:
                Like.objects.create(
                    user=user,
                    video=video
                )

    def handle(self, *args, **kwargs):
        users_count = kwargs['users']
        videos_count = kwargs['videos']
        batch_size = kwargs['batch_size']
        users = self.create_users(users_count, batch_size)
        self.create_videos(users, videos_count)
        self.create_video_files(Video.objects.all())
        self.create_likes(Video.objects.all(), users)

        self.stdout.write(self.style.SUCCESS('Тестовые данные успешно созданы!'))