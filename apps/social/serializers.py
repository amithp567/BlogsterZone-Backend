from .models import Follow
from rest_framework import serializers
from apps.authentication.models import User



class PublicProfileSerializer(serializers.ModelSerializer):
    class Meta:
        model = User
        fields = [
            "username",
            "full_name",
            "profile_photo",
            "bio"
        ]

class FollowerSerializer(serializers.ModelSerializer):
    follower = PublicProfileSerializer(read_only=True)

    class Meta:
        model = Follow
        fields = [
            "id",
            "follower",
            "created_at"
        ]

class FollowingSerializer(serializers.ModelSerializer):
    following = PublicProfileSerializer(read_only=True)

    class Meta:
        model = Follow
        fields = [
            "id",
            "following",
            "created_at"
        ]