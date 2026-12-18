from django.urls import path
from .views import (
    MyBlogsView,
    BlogListCreateView,
    BlogImageCreateView,
    BlogDetailView
)

urlpatterns = [
    path('blogs/my/', MyBlogsView.as_view(), name='my-blogs'),
    path('blogs/', BlogListCreateView.as_view(), name='blog-list'),
    path(
        'blogs/<uuid:blog_id>/',
        BlogDetailView.as_view(),
        name='blog-detail'
    ),
    path(
        '<uuid:blog_id>/images/',
        BlogImageCreateView.as_view(),
        name='blog-image-create'
    ),
    path(
        '<uuid:blog_id>/images/<uuid:image_id>/',
        BlogImageCreateView.as_view(),
        name='blog-image-detail'
    ),
]
