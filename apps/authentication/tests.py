from django.contrib.auth import get_user_model
from django.contrib.auth.hashers import check_password
from django.urls import reverse
from rest_framework.test import APITestCase
from rest_framework import status
from rest_framework_simplejwt.tokens import RefreshToken, TokenError

User = get_user_model()


class AuthenticationAPITest(APITestCase):

    def setUp(self):
        self.user = User.objects.create_user(
            email="test@example.com",
            username="testuser",
            full_name="Test User",
            password="StrongPass@123"
        )

        self.login_url = "/api/auth/login/"
        self.register_url = "/api/auth/register/"
        self.logout_url = "/api/auth/logout/"
        self.profile_url = "/api/profile/"
        self.change_password_url = "/api/password/change/"

    # LOGIN TESTS

    def test_login_success(self):
        response = self.client.post(
            self.login_url,
            {
                "email": "test@example.com",
                "password": "StrongPass@123"
            }
        )

        self.assertEqual(response.status_code, status.HTTP_200_OK)

        data = response.data["data"]

        self.assertIn("access", data)
        self.assertIn("refresh", data)
        self.assertEqual(data["name"], "Test User")

    def test_login_invalid_password(self):
        response = self.client.post(
            self.login_url,
            {
                "email": "test@example.com",
                "password": "WrongPassword@123"
            }
        )

        self.assertEqual(
            response.status_code,
            status.HTTP_401_UNAUTHORIZED
        )

    def test_login_invalid_email(self):
        response = self.client.post(
            self.login_url,
            {
                "email": "unknown@example.com",
                "password": "StrongPass@123"
            }
        )

        self.assertEqual(
            response.status_code,
            status.HTTP_401_UNAUTHORIZED
        )

    # REGISTER TESTS

    def test_register_success(self):
        response = self.client.post(
            self.register_url,
            {
                "email": "newuser@example.com",
                "username": "newuser",
                "full_name": "New User",
                "password": "NewStrongPass@123"
            }
        )

        self.assertEqual(
            response.status_code,
            status.HTTP_201_CREATED
        )

        self.assertTrue(
            User.objects.filter(email="newuser@example.com").exists()
        )

        self.assertIn("access", response.data["data"])
        self.assertIn("refresh", response.data["data"])

    def test_register_duplicate_email(self):
        response = self.client.post(
            self.register_url,
            {
                "email": "test@example.com",
                "username": "anotheruser",
                "full_name": "Another User",
                "password": "NewStrongPass@123"
            }
        )

        self.assertEqual(
            response.status_code,
            status.HTTP_400_BAD_REQUEST
        )

    def test_register_duplicate_username(self):
        response = self.client.post(
            self.register_url,
            {
                "email": "another@example.com",
                "username": "testuser",
                "full_name": "Another User",
                "password": "NewStrongPass@123"
            }
        )

        self.assertEqual(
            response.status_code,
            status.HTTP_400_BAD_REQUEST
        )

    # LOGOUT TESTS

    def test_logout_success(self):
        refresh = RefreshToken.for_user(self.user)

        self.client.force_authenticate(user=self.user)

        response = self.client.post(
            self.logout_url,
            {
                "refresh": str(refresh)
            }
        )

        self.assertEqual(
            response.status_code,
            status.HTTP_200_OK
        )

    def test_logout_without_authentication(self):
        response = self.client.post(
            self.logout_url,
            {
                "refresh": str(RefreshToken.for_user(self.user))
            }
        )

        self.assertEqual(
            response.status_code,
            status.HTTP_401_UNAUTHORIZED
        )

    # PROFILE TESTS

    def test_get_profile(self):
        self.client.force_authenticate(user=self.user)

        response = self.client.get(self.profile_url)

        self.assertEqual(
            response.status_code,
            status.HTTP_200_OK
        )

        self.assertEqual(
            response.data["data"]["email"],
            "test@example.com"
        )

    def test_update_profile(self):
        self.client.force_authenticate(user=self.user)

        response = self.client.patch(
            self.profile_url,
            {
                "full_name": "Updated User",
                "bio": "Python Django Developer"
            },
            format="json"
        )

        self.assertEqual(
            response.status_code,
            status.HTTP_200_OK
        )

        self.user.refresh_from_db()

        self.assertEqual(self.user.full_name, "Updated User")
        self.assertEqual(
            self.user.bio,
            "Python Django Developer"
        )

    def test_profile_without_authentication(self):
        response = self.client.get(self.profile_url)

        self.assertEqual(
            response.status_code,
            status.HTTP_401_UNAUTHORIZED
        )

    # CHANGE PASSWORD TESTS

    def test_change_password_success(self):
        self.client.force_authenticate(user=self.user)

        response = self.client.post(
            self.change_password_url,
            {
                "old_password": "StrongPass@123",
                "new_password": "UpdatedPass@123",
                "new_password_confirm": "UpdatedPass@123"
            }
        )

        self.assertEqual(
            response.status_code,
            status.HTTP_200_OK
        )

        self.user.refresh_from_db()

        self.assertTrue(
            check_password("UpdatedPass@123", self.user.password)
        )

    def test_change_password_wrong_old_password(self):
        self.client.force_authenticate(user=self.user)

        response = self.client.post(
            self.change_password_url,
            {
                "old_password": "WrongPassword@123",
                "new_password": "UpdatedPass@123",
                "new_password_confirm": "UpdatedPass@123"
            }
        )

        self.assertEqual(
            response.status_code,
            status.HTTP_400_BAD_REQUEST
        )

    def test_change_password_mismatch(self):
        self.client.force_authenticate(user=self.user)

        response = self.client.post(
            self.change_password_url,
            {
                "old_password": "StrongPass@123",
                "new_password": "UpdatedPass@123",
                "new_password_confirm": "DifferentPass@123"
            }
        )

        self.assertEqual(
            response.status_code,
            status.HTTP_400_BAD_REQUEST
        )

    def test_change_password_without_authentication(self):
        response = self.client.post(
            self.change_password_url,
            {
                "old_password": "StrongPass@123",
                "new_password": "UpdatedPass@123",
                "new_password_confirm": "UpdatedPass@123"
            }
        )

        self.assertEqual(
            response.status_code,
            status.HTTP_401_UNAUTHORIZED
        )
