from django.db import models
import uuid
from apps.authentication.models import User


class Visibility(models.TextChoices):
    PUBLIC = "PUBLIC", "Public"
    PRIVATE = "PRIVATE", "Private"
    PROTECTED = "PROTECTED", "Protected"


class Category(models.TextChoices):
    TECHNOLOGY = "TECHNOLOGY", "Technology"
    ENTERTAINMENT = "ENTERTAINMENT", "Entertainment"
    EDUCATION = "EDUCATION", "Education"
    BUSINESS = "BUSINESS", "Business"
    FINANCE = "FINANCE", "Finance"
    HEALTH = "HEALTH", "Health"
    LIFESTYLE = "LIFESTYLE", "Lifestyle"
    TRAVEL = "TRAVEL", "Travel"
    FOOD = "FOOD", "Food"
    SPORTS = "SPORTS", "Sports"
    SCIENCE = "SCIENCE", "Science"
    POLITICS = "POLITICS", "Politics"
    INTERNATIONAL = "INTERNATIONAL", "International"
    NEWS = "NEWS", "News"
    PERSONAL = "PERSONAL", "Personal"
    OTHER = "OTHER", "Other"


class Blog(models.Model):

    id = models.UUIDField(
        primary_key=True,
        default=uuid.uuid4,
        editable=False
    )

    author = models.ForeignKey(
        User,
        on_delete=models.CASCADE,
        related_name='blog'
    )

    title = models.CharField(
        max_length=250
    )

    slug = models.SlugField(
        max_length=500
    )

    content = models.TextField()

    thumbnail = models.ImageField(
        upload_to='blogster/blog-thumbnail',
        null=True,
        blank=True
    )

    publish = models.BooleanField(default=True)

    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    deleted_at = models.DateTimeField(null=True, blank=True)

    is_deleted = models.BooleanField(default=False)

    visibility = models.CharField(
        max_length=10,
        choices=Visibility.choices,
        default=Visibility.PUBLIC
    )

    category = models.CharField(
        max_length=20,
        choices=Category.choices,
        default=Category.PERSONAL
    )



class BlogImages(models.Model):

    id = models.UUIDField(
        primary_key=True,
        default=uuid.uuid4,
        editable=False
    )

    blog = models.ForeignKey(
        Blog,
        on_delete=models.CASCADE,
        related_name='images'
    )

    image = models.ImageField(
        upload_to='blogster/blog-image',
        null=True,
        blank=True
    )

    order = models.IntegerField(default=0)

    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)





