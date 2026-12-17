from django.db import models
import uuid
from apps.authentication.models import User


class Follow(models.Model):

    id = models.UUIDField(
        primary_key=True,
        default=uuid.uuid4,
        editable=False
    )

    follower = models.ForeignKey(
        User,
        related_name="following_users",
        on_delete=models.CASCADE
    )

    following = models.ForeignKey(
        User,
        related_name="follower_users",
        on_delete=models.CASCADE
    )

    status = models.BooleanField(default=True)

    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        constraints = [
            models.UniqueConstraint(
                fields=["follower", "following"],
                name="unique_user_follow"
            ),
            models.CheckConstraint(
                condition=~models.Q(follower=models.F("following")),
                name="prevent_self_follow"
            )
        ]

    def __str__(self):
        return f"{self.follower} follows {self.following}"
