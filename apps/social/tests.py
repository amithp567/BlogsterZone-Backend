from django.contrib.auth import get_user_model
from django.urls import reverse

from rest_framework.test import APITestCase
from rest_framework import status

from apps.authentication.models import Account
from .models import Follow


User = get_user_model()


class FollowAPITest(APITestCase):

    def setUp(self):
        self.user = User.objects.create_user(
            email="user@example.com",
            username="user",
            full_name="Test User",
            password="StrongPass@123",
            account=Account.PUBLIC
        )

        self.other = User.objects.create_user(
            email="other@example.com",
            username="other",
            full_name="Other User",
            password="StrongPass@123",
            account=Account.PUBLIC
        )

        self.third_user = User.objects.create_user(
            email="third@example.com",
            username="third",
            full_name="Third User",
            password="StrongPass@123",
            account=Account.PUBLIC
        )

        self.private_user = User.objects.create_user(
            email="private@example.com",
            username="private",
            full_name="Private User",
            password="StrongPass@123",
            account=Account.PRIVATE
        )

        self.follow_url = reverse(
            "follow-user",
            kwargs={"username": self.other.username}
        )

        self.unfollow_url = reverse(
            "unfollow-user",
            kwargs={"username": self.other.username}
        )

        self.followers_url = reverse(
            "list-followers",
            kwargs={"username": self.other.username}
        )

        self.following_url = reverse(
            "list-following",
            kwargs={"username": self.other.username}
        )

    # FOLLOW TESTS

    def test_follow_user_success(self):
        self.client.force_authenticate(user=self.user)

        response = self.client.post(self.follow_url)

        self.assertEqual(
            response.status_code,
            status.HTTP_200_OK
        )

        self.assertTrue(
            Follow.objects.filter(
                follower=self.user,
                following=self.other,
                status=True
            ).exists()
        )

    def test_follow_user_duplicate(self):
        Follow.objects.create(
            follower=self.user,
            following=self.other,
            status=True
        )

        self.client.force_authenticate(user=self.user)

        response = self.client.post(self.follow_url)

        self.assertEqual(
            response.status_code,
            status.HTTP_200_OK
        )

        self.assertEqual(
            Follow.objects.filter(
                follower=self.user,
                following=self.other
            ).count(),
            1
        )

    def test_follow_user_again_after_unfollow(self):
        Follow.objects.create(
            follower=self.user,
            following=self.other,
            status=False
        )

        self.client.force_authenticate(user=self.user)

        response = self.client.post(self.follow_url)

        self.assertEqual(
            response.status_code,
            status.HTTP_200_OK
        )

        follow = Follow.objects.get(
            follower=self.user,
            following=self.other
        )

        self.assertTrue(follow.status)

    def test_follow_yourself(self):
        self.client.force_authenticate(user=self.user)

        url = reverse(
            "follow-user",
            kwargs={"username": self.user.username}
        )

        response = self.client.post(url)

        self.assertEqual(
            response.status_code,
            status.HTTP_400_BAD_REQUEST
        )

    def test_follow_nonexistent_user(self):
        self.client.force_authenticate(user=self.user)

        url = reverse(
            "follow-user",
            kwargs={"username": "unknown"}
        )

        response = self.client.post(url)

        self.assertEqual(
            response.status_code,
            status.HTTP_404_NOT_FOUND
        )

    def test_follow_without_authentication(self):
        response = self.client.post(self.follow_url)

        self.assertEqual(
            response.status_code,
            status.HTTP_401_UNAUTHORIZED
        )

    # UNFOLLOW TESTS

    def test_unfollow_user_success(self):
        Follow.objects.create(
            follower=self.user,
            following=self.other,
            status=True
        )

        self.client.force_authenticate(user=self.user)

        response = self.client.post(self.unfollow_url)

        self.assertEqual(
            response.status_code,
            status.HTTP_200_OK
        )

        follow = Follow.objects.get(
            follower=self.user,
            following=self.other
        )

        self.assertFalse(follow.status)

    def test_unfollow_user_not_following(self):
        self.client.force_authenticate(user=self.user)

        response = self.client.post(self.unfollow_url)

        self.assertEqual(
            response.status_code,
            status.HTTP_200_OK
        )

        self.assertFalse(
            Follow.objects.filter(
                follower=self.user,
                following=self.other
            ).exists()
        )

    def test_unfollow_already_unfollowed_user(self):
        Follow.objects.create(
            follower=self.user,
            following=self.other,
            status=False
        )

        self.client.force_authenticate(user=self.user)

        response = self.client.post(self.unfollow_url)

        self.assertEqual(
            response.status_code,
            status.HTTP_200_OK
        )

    def test_unfollow_yourself(self):
        self.client.force_authenticate(user=self.user)

        url = reverse(
            "unfollow-user",
            kwargs={"username": self.user.username}
        )

        response = self.client.post(url)

        self.assertEqual(
            response.status_code,
            status.HTTP_400_BAD_REQUEST
        )

    def test_unfollow_without_authentication(self):
        response = self.client.post(self.unfollow_url)

        self.assertEqual(
            response.status_code,
            status.HTTP_401_UNAUTHORIZED
        )

    # LIST FOLLOWERS TESTS

    def test_list_followers_public_account(self):
        Follow.objects.create(
            follower=self.user,
            following=self.other,
            status=True
        )

        response = self.client.get(self.followers_url)

        self.assertEqual(
            response.status_code,
            status.HTTP_200_OK
        )

        self.assertContains(response, "user")

    def test_list_followers_private_account_anonymous(self):
        url = reverse(
            "list-followers",
            kwargs={"username": self.private_user.username}
        )

        Follow.objects.create(
            follower=self.user,
            following=self.private_user,
            status=True
        )

        response = self.client.get(url)

        self.assertEqual(
            response.status_code,
            status.HTTP_200_OK
        )

        self.assertNotContains(response, "user@example.com")

    def test_list_followers_private_account_owner(self):
        Follow.objects.create(
            follower=self.user,
            following=self.private_user,
            status=True
        )

        url = reverse(
            "list-followers",
            kwargs={"username": self.private_user.username}
        )

        self.client.force_authenticate(user=self.private_user)

        response = self.client.get(url)

        self.assertEqual(
            response.status_code,
            status.HTTP_200_OK
        )

        self.assertContains(response, "user")

    def test_list_followers_private_account_follower(self):
        Follow.objects.create(
            follower=self.user,
            following=self.private_user,
            status=True
        )

        url = reverse(
            "list-followers",
            kwargs={"username": self.private_user.username}
        )

        self.client.force_authenticate(user=self.user)

        response = self.client.get(url)

        self.assertEqual(
            response.status_code,
            status.HTTP_200_OK
        )

        self.assertContains(response, "user")

    def test_list_followers_private_account_non_follower(self):
        url = reverse(
            "list-followers",
            kwargs={"username": self.private_user.username}
        )

        self.client.force_authenticate(user=self.third_user)

        response = self.client.get(url)

        self.assertEqual(
            response.status_code,
            status.HTTP_200_OK
        )

        self.assertNotContains(response, "user")

    # LIST FOLLOWING TESTS

    def test_list_following_public_account(self):
        Follow.objects.create(
            follower=self.other,
            following=self.user,
            status=True
        )

        response = self.client.get(self.following_url)

        self.assertEqual(
            response.status_code,
            status.HTTP_200_OK
        )

        self.assertContains(response, "user")

    def test_list_following_private_account_anonymous(self):
        Follow.objects.create(
            follower=self.private_user,
            following=self.user,
            status=True
        )

        url = reverse(
            "list-following",
            kwargs={"username": self.private_user.username}
        )

        response = self.client.get(url)

        self.assertEqual(
            response.status_code,
            status.HTTP_200_OK
        )

        self.assertNotContains(response, "user")

    def test_list_following_private_account_owner(self):
        Follow.objects.create(
            follower=self.private_user,
            following=self.user,
            status=True
        )

        url = reverse(
            "list-following",
            kwargs={"username": self.private_user.username}
        )

        self.client.force_authenticate(user=self.private_user)

        response = self.client.get(url)

        self.assertEqual(
            response.status_code,
            status.HTTP_200_OK
        )

        self.assertContains(response, "user")

    def test_list_following_private_account_follower(self):
        Follow.objects.create(
            follower=self.user,
            following=self.private_user,
            status=True
        )

        Follow.objects.create(
            follower=self.private_user,
            following=self.other,
            status=True
        )

        url = reverse(
            "list-following",
            kwargs={"username": self.private_user.username}
        )

        self.client.force_authenticate(user=self.user)

        response = self.client.get(url)

        self.assertEqual(
            response.status_code,
            status.HTTP_200_OK
        )

        self.assertContains(response, "other")

    def test_list_following_private_account_non_follower(self):
        url = reverse(
            "list-following",
            kwargs={"username": self.private_user.username}
        )

        self.client.force_authenticate(user=self.third_user)

        response = self.client.get(url)

        self.assertEqual(
            response.status_code,
            status.HTTP_200_OK
        )

        self.assertNotContains(response, "other")
