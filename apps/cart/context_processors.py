from .cart import Cart
from .models import Wishlist


def cart(request):
    return {'cart': Cart(request)}


def wishlist(request):
    """Barcha sahifalarda wishlist_ids va wishlist_count mavjud bo'ladi."""
    wishlist_ids = set()
    wishlist_count = 0
    if request.user.is_authenticated:
        try:
            wl = Wishlist.objects.get(user=request.user)
            ids = list(wl.products.values_list('id', flat=True))
            wishlist_ids = set(ids)
            wishlist_count = len(ids)
        except Wishlist.DoesNotExist:
            pass
    return {
        'wishlist_ids': wishlist_ids,
        'wishlist_count': wishlist_count,
    }
