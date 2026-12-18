from rest_framework.generics import (
    ListAPIView, 
    ListCreateAPIView, 
    GenericAPIView, 
    RetrieveUpdateDestroyAPIView
)
from rest_framework.permissions import IsAuthenticated, AllowAny
from rest_framework.filters import SearchFilter, OrderingFilter
from django_filters.rest_framework import DjangoFilterBackend
from django.db.models import Q
from .models import Blog, Visibility, BlogImages
from .serializers import (
    BlogListSerializer,
    BlogCreateSerializer,
    BlogImageSerializer,
    BlogImageUpdateSerializer,
    BlogUpdateSerializer,
    BlogDetailSerializer
)
from apps.social.models import Follow
from apps.common.paginations import StandardPagination
from django.db import transaction
from rest_framework.parsers import (
    JSONParser,
    FormParser,
    MultiPartParser
)
from django.shortcuts import get_object_or_404
from apps.common.responses import api_response
from rest_framework.exceptions import PermissionDenied, NotFound
from django.utils import timezone



class MyBlogsView(ListAPIView):

    serializer_class = BlogListSerializer
    permission_classes = [IsAuthenticated]

    filter_backends = [
        DjangoFilterBackend,
        SearchFilter,
        OrderingFilter
    ]

    filterset_fields = [
        'publish',
        'visibility',
        'category'
    ]

    search_fields = ['title']

    ordering_fields = [
        'created_at',
        'title'
    ]

    ordering = ['-created_at']

    def get_queryset(self):
        return Blog.objects.filter(
            author=self.request.user,
            is_deleted=False
        )


class BlogListCreateView(ListCreateAPIView):
    pagination_class = StandardPagination
    filter_backends = [
        DjangoFilterBackend,
        SearchFilter,
        OrderingFilter
    ]
    filterset_fields = ['category']
    search_fields = ['title']
    ordering_fields = ['created_at']
    ordering = ['-created_at']
    parser_classes = [
        JSONParser,
        FormParser,
        MultiPartParser
    ]

    def get_permissions(self):
        if self.request.method == 'POST':
            return [IsAuthenticated()]
        return [AllowAny()]

    def get_serializer_class(self):
        if self.request.method == 'POST':
            return BlogCreateSerializer
        return BlogListSerializer

    def get_queryset(self):

        user = self.request.user

        queryset = Blog.objects.filter(
            publish=True,
            is_deleted=False
        )

        if not user.is_authenticated:
            return queryset.filter(
                visibility=Visibility.PUBLIC
            )

        following_users = Follow.objects.filter(
            follower=user,
            status=True
        ).values_list('following_id', flat=True)

        queryset = queryset.filter(
            Q(visibility=Visibility.PUBLIC) |
            Q(
                visibility=Visibility.PRIVATE,
                author_id__in=following_users
            ) |
            Q(
                visibility=Visibility.PRIVATE,
                author=user
            ) |
            Q(
                visibility=Visibility.PROTECTED,
                author=user
            )
        )

        return queryset


    def create(self, request, *args, **kwargs):
        response = super().create(request, *args, **kwargs)

        return api_response(
            data=response.data,
            message="Blog created successfully.",
            status_code=response.status_code
        )


class BlogDetailView(RetrieveUpdateDestroyAPIView):

    permission_classes = [IsAuthenticated]
    lookup_field = 'id'
    lookup_url_kwarg = 'blog_id'

    def get_object(self):

        blog = get_object_or_404(
            Blog,
            id=self.kwargs['blog_id'],
            is_deleted=False
        )

        user = self.request.user

        is_owner = user.is_authenticated and blog.author_id == user.id

        if self.request.method in ['PATCH', 'PUT', 'DELETE']:

            if not is_owner:
                raise PermissionDenied(
                    "You do not have permission to modify this blog."
                )

        else:

            if not is_owner:

                if not blog.publish:
                    raise NotFound("Blog not found.")

                if blog.visibility == Visibility.PRIVATE:

                    if not user.is_authenticated:
                        raise NotFound("Blog not found.")

                    is_following = Follow.objects.filter(
                        follower=user,
                        following=blog.author,
                        status=True
                    ).exists()

                    if not is_following:
                        raise NotFound("Blog not found.")

                elif blog.visibility == Visibility.PROTECTED:
                    raise NotFound("Blog not found.")

        return blog

    def get_serializer_class(self):

        if self.request.method in ['PATCH', 'PUT']:
            return BlogUpdateSerializer

        return BlogDetailSerializer

    def retrieve(self, request, *args, **kwargs):

        blog = self.get_object()

        serializer = self.get_serializer(blog)

        return api_response(
            message='Blog retrieved successfully.',
            data=serializer.data
        )

    def update(self, request, *args, **kwargs):

        partial = kwargs.pop('partial', False)

        blog = self.get_object()

        serializer = self.get_serializer(
            blog,
            data=request.data,
            partial=partial
        )

        serializer.is_valid(raise_exception=True)

        with transaction.atomic():
            blog = serializer.save()

        return api_response(
            message='Blog updated successfully.',
            data=BlogDetailSerializer(
                blog,
                context=self.get_serializer_context()
            ).data
        )

    def destroy(self, request, *args, **kwargs):

        blog = self.get_object()

        with transaction.atomic():
            blog.is_deleted = True
            blog.deleted_at = timezone.now()

            blog.save(
                update_fields=['is_deleted', 'deleted_at']
            )

        return api_response(
            message='Blog deleted successfully.'
        )


class BlogImageCreateView(GenericAPIView):

    permission_classes = [IsAuthenticated]
    parser_classes = [MultiPartParser, FormParser]

    def get_blog(self, request, blog_id):
        return get_object_or_404(
            Blog,
            id=blog_id,
            author=request.user,
            is_deleted=False
        )

    def get_image(self, blog, image_id):
        return get_object_or_404(
            BlogImages,
            id=image_id,
            blog=blog
        )

    def post(self, request, blog_id):
        blog = self.get_blog(request, blog_id)

        serializer = BlogImageSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)

        with transaction.atomic():
            blog_image = serializer.save(blog=blog)

        return api_response(
            message='Blog image uploaded successfully.',
            status_code=201,
            data=BlogImageSerializer(blog_image).data
        )

    def patch(self, request, blog_id, image_id):
        blog = self.get_blog(request, blog_id)
        blog_image = self.get_image(blog, image_id)

        serializer = BlogImageUpdateSerializer(
            blog_image,
            data=request.data,
            partial=True
        )
        serializer.is_valid(raise_exception=True)

        with transaction.atomic():
            blog_image = serializer.save()

        return api_response(
            message='Blog image order updated successfully.',
            data=BlogImageSerializer(blog_image).data
        )

    def delete(self, request, blog_id, image_id):
        blog = self.get_blog(request, blog_id)
        blog_image = self.get_image(blog, image_id)

        with transaction.atomic():
            blog_image.delete()

        return api_response(
            message='Blog image deleted successfully.'
        )


