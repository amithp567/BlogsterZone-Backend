from rest_framework.generics import (
    GenericAPIView,
    ListAPIView
)
from rest_framework.permissions import (
    IsAuthenticated,
    AllowAny
)
from django.shortcuts import get_object_or_404
from apps.authentication.models import User, Account
from rest_framework.exceptions import (
    ValidationError
)
from .models import Follow
from apps.common.responses import api_response
from apps.common.paginations import StandardPagination
from .serializers import (
    FollowerSerializer,
    FollowingSerializer
)


class FollowView(GenericAPIView):
    permission_classes = [IsAuthenticated]

    def post(self, request, username):
        following = get_object_or_404(
            User,
            username=username,
            is_active=True
        )

        follower = request.user

        if follower == following:
            raise ValidationError(
                "You cannot follow yourself."
            )

        follow, created = Follow.objects.get_or_create(
            follower=follower,
            following=following,
            defaults={"status": True}
        )

        if created:
            return api_response(
                message="Successfully followed."
            )

        if follow.status:
            return api_response(
                message="Already following."
            )

        follow.status = True
        follow.save(update_fields=["status"])

        return api_response(
            message="Successfully followed."
        )


class UnFollowView(GenericAPIView):
    permission_classes = [IsAuthenticated]

    def post(self, request, username):
        following = get_object_or_404(
            User,
            username=username,
            is_active=True
        )

        follower = request.user

        if follower == following:
            raise ValidationError(
                "Invalid operation."
            )

        follow = Follow.objects.filter(
            following=following,
            follower=follower
        ).first()

        if not follow or not follow.status:
            return api_response(
                message="You are not following this user."
            )

        follow.status = False
        follow.save(update_fields=["status"])

        return api_response(
            message="Successfully unfollowed."
        )


class ListFollowers(ListAPIView):
    permission_classes = [AllowAny]
    pagination_class = StandardPagination
    serializer_class = FollowerSerializer

    def get_queryset(self):
        username = self.kwargs['username']

        other = get_object_or_404(
            User,
            username=username,
            is_active=True
        )

        user = self.request.user

        if other.account == Account.PRIVATE:

            if not user.is_authenticated:
                return Follow.objects.none()

            if user == other:
                pass
            else:
                is_following = Follow.objects.filter(
                    follower=user,
                    following=other,
                    status=True
                ).exists()

                if not is_following:
                    return Follow.objects.none()

        return Follow.objects.filter(
            following=other,
            status=True
        ).select_related('follower')


class ListFollowing(ListAPIView):
    permission_classes = [AllowAny]
    pagination_class = StandardPagination
    serializer_class = FollowingSerializer

    def get_queryset(self):
        username = self.kwargs['username']

        other = get_object_or_404(
            User,
            username=username,
            is_active=True
        )

        user = self.request.user

        if other.account == Account.PRIVATE:

            if not user.is_authenticated:
                return Follow.objects.none()

            if user != other:
                is_following = Follow.objects.filter(
                    follower=user,
                    following=other,
                    status=True
                ).exists()

                if not is_following:
                    return Follow.objects.none()

        return Follow.objects.filter(
            follower=other,
            status=True
        ).select_related('following')
