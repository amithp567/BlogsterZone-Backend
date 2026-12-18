from rest_framework import serializers
from .models import Blog, BlogImages
from django.utils.text import slugify
import uuid
from datetime import timedelta


class BlogListSerializer(serializers.ModelSerializer):

    username = serializers.CharField(
        source='author.username',
        read_only=True
    )
    owner = serializers.SerializerMethodField()
    edited = serializers.SerializerMethodField()

    class Meta:
        model = Blog
        fields = [
            'id',
            'author',
            'title',
            'slug',
            'thumbnail',
            'publish',
            'visibility',
            'category',
            'created_at',
            'updated_at',
            'owner',
            'edited',
            'username'
        ]
        read_only_fields = fields

    def get_owner(self, obj):
        request = self.context.get('request')

        if not request or not request.user.is_authenticated:
            return False

        return obj.author_id == request.user.id

    def get_edited(self, obj):
        return not obj.created_at == obj.updated_at


class BlogCreateSerializer(serializers.ModelSerializer):

    class Meta:
        model = Blog
        fields = [
            'id',
            'title',
            'content',
            'thumbnail',
            'publish',
            'visibility',
            'category'
        ]
        read_only_fields = ['id']
        
    def create(self, validated_data):

        title = validated_data['title']
        base_slug = slugify(title)

        while True:
            slug = f"{base_slug}-{uuid.uuid4().hex[:8]}"

            if not Blog.objects.filter(slug=slug).exists():
                break

        validated_data['author'] = self.context['request'].user
        validated_data['slug'] = slug

        return Blog.objects.create(**validated_data)


class BlogImageSerializer(serializers.ModelSerializer):

    class Meta:
        model = BlogImages
        fields = [
            'id',
            'image',
            'order',
            'created_at'
        ]
        read_only_fields = [
            'id',
            'created_at'
        ]

    def validate_image(self, value):
        if not value:
            raise serializers.ValidationError(
                "Image is required."
            )
        return value


class BlogImageUpdateSerializer(serializers.ModelSerializer):

    class Meta:
        model = BlogImages
        fields = ['order']


class BlogUpdateSerializer(serializers.ModelSerializer):

    class Meta:
        model = Blog
        fields = [
            'title',
            'content',
            'thumbnail',
            'publish',
            'visibility',
            'category'
        ]


class BlogDetailSerializer(serializers.ModelSerializer):

    username = serializers.CharField(
        source='author.username',
        read_only=True
    )

    images = BlogImageSerializer(
        many=True,
        read_only=True
    )

    edited = serializers.SerializerMethodField()

    owner = serializers.SerializerMethodField()

    class Meta:
        model = Blog
        fields = [
            'id',
            'author',
            'username',
            'title',
            'slug',
            'content',
            'thumbnail',
            'publish',
            'visibility',
            'category',
            'images',
            'created_at',
            'updated_at',
            'edited',
            'owner'
        ]

        read_only_fields = fields

    def get_edited(self, obj):
        return obj.updated_at - obj.created_at > timedelta(seconds=1)

    def get_owner(self, obj):
        request = self.context.get('request')

        if not request or not request.user.is_authenticated:
            return False

        return obj.author_id == request.user.id

