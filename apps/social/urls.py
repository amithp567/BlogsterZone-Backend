from django.urls import path
from .views import (
    FollowView,
    UnFollowView,
    ListFollowers,
    ListFollowing
)


urlpatterns = [
    path(
        '<str:username>/follow/',
        FollowView.as_view(),
        name='follow-user'
    ),
    path(
        '<str:username>/unfollow/',
        UnFollowView.as_view(),
        name='unfollow-user'
    ),
    path(
        'list/<str:username>/followers/',
        ListFollowers.as_view(),
        name='list-followers'
    ),
    path(
        'list/<str:username>/following/',
        ListFollowing.as_view(),
        name='list-following'
    )
]