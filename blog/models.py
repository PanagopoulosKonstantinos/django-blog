from django.conf import settings      # πρόσβαση στο AUTH_USER_MODEL
from django.db import models          # βασικές κλάσεις μοντέλων
from django.utils import timezone     # timezone-aware ημερομηνίες
from django.urls import reverse

class PublishedManager(models.Manager):
    def get_queryset(self):
        return(
            super().get_queryset().filter(status=Post.Status.PUBLISHED)
        )

class AdminAuthorManager(models.Manager):
    def get_queryset(self):
        return(
            super().get_queryset().filter(author__username='admin')
        )

# Create your models here.
class Post(models.Model):
    class Status(models.TextChoices):
        DRAFT = 'DF','Draft'
        PUBLISHED = 'PB','Published'

    title = models.CharField(max_length=250)
    slug = models.SlugField(max_length=250, unique_for_date='publish')
    author = models.ForeignKey(
        settings.AUTH_USER_MODEL,  # δείχνει στο auth.User (ευέλικτο)
        on_delete=models.CASCADE,  # διαγραφή user → διαγραφή posts του
        related_name='blog_posts'  # user.blog_posts.all()
    )
    body = models.TextField()
    publish = models.DateTimeField(default=timezone.now)  # χρόνος δημοσίευσης
    created = models.DateTimeField(auto_now_add=True)  # μία φορά, στη δημιουργία
    updated = models.DateTimeField(auto_now=True)  # σε κάθε save()
    status = models.CharField(
        max_length=2,
        choices=Status,
        default=Status.DRAFT,
    )

    objects = models.Manager()
    published = PublishedManager()
    author_admin = AdminAuthorManager()

    class Meta:
        ordering = ['-publish']                    # νεότερα πρώτα (default)
        verbose_name = "Post"
        verbose_name_plural = "Posts"
        indexes = [
            models.Index(fields=['-publish']),  # index για γρήγορο ordering/filtering
        ]


    def __str__(self):
        return self.title

    def get_absolute_url(self):
        return reverse('blog:post_detail',
                        kwargs={
                        'year': self.publish.year,
                        'month': self.publish.month,
                        'day': self.publish.day,
                        'post_slug': self.slug,
                    })
