from uuid import UUID

from django.core.exceptions import PermissionDenied
from django.db import transaction

from apps.accounts.models import User
from apps.song_carts.models import CartStatus, SongCart


def can_delete_submission(user: User, *, status: str | None = None) -> bool:
    """Check admin deletion permission and, if supplied, submission state."""
    return (
        user.is_active
        and user.is_staff
        and user.has_perm("song_carts.delete_songcart")
        and status in (None, CartStatus.DRAFT, CartStatus.PENDING)
    )


@transaction.atomic
def delete_submission(cart_id: UUID, *, user: User) -> None:
    """Delete a draft or pending submission after locking its current state."""
    cart = SongCart.objects.select_for_update().filter(pk=cart_id).first()
    if cart is None or not can_delete_submission(user, status=cart.status):
        raise PermissionDenied
    cart.delete()
