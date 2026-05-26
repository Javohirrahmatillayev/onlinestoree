from django.contrib.auth.mixins import LoginRequiredMixin
from django.http import JsonResponse
from django.shortcuts import get_object_or_404, redirect
from django.views import View
from django.views.generic import ListView, TemplateView
from apps.products.models import Product
from .cart import Cart
from .models import Wishlist


class CartDetailView(TemplateView):
    template_name = 'cart/detail.html'


class CartAddView(View):
    def post(self, request, product_id):
        cart = Cart(request)
        product = get_object_or_404(Product, id=product_id, is_active=True)
        quantity = int(request.POST.get('quantity', 1))
        override = request.POST.get('override', False)
        cart.add(product, quantity=quantity, override_quantity=bool(override))
        if request.headers.get('x-requested-with') == 'XMLHttpRequest':
            return JsonResponse({'cart_count': len(cart)})
        return redirect('cart:detail')


class CartUpdateView(View):
    def post(self, request, product_id):
        cart = Cart(request)
        product = get_object_or_404(Product, id=product_id)
        quantity = int(request.POST.get('quantity', 1))
        cart.update(product, quantity)
        if request.headers.get('x-requested-with') == 'XMLHttpRequest':
            from decimal import Decimal
            item_total = Decimal(cart.cart[str(product_id)]['price']) * quantity
            return JsonResponse({
                'cart_count': len(cart),
                'item_total': str(item_total),
                'cart_total': str(cart.get_total_price()),
            })
        return redirect('cart:detail')


class CartRemoveView(View):
    def post(self, request, product_id):
        cart = Cart(request)
        product = get_object_or_404(Product, id=product_id)
        cart.remove(product)
        if request.headers.get('x-requested-with') == 'XMLHttpRequest':
            return JsonResponse({
                'cart_count': len(cart),
                'cart_total': str(cart.get_total_price()),
            })
        return redirect('cart:detail')


# ──────────────── Wishlist ────────────────

class WishlistView(LoginRequiredMixin, ListView):
    template_name = 'cart/wishlist.html'
    context_object_name = 'wishlist_products'

    def get_queryset(self):
        wl, _ = Wishlist.objects.get_or_create(user=self.request.user)
        return wl.products.filter(is_active=True).select_related(
            'brand', 'category'
        ).prefetch_related('images')

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        wl, _ = Wishlist.objects.get_or_create(user=self.request.user)
        context['wishlist'] = wl
        return context


class WishlistToggleView(View):
    """AJAX yoki oddiy POST bilan mahsulotni wishlistga qo'shish/o'chirish."""

    def post(self, request, product_id):
        if not request.user.is_authenticated:
            if request.headers.get('x-requested-with') == 'XMLHttpRequest':
                return JsonResponse({'status': 'login_required'}, status=401)
            return redirect(f'/accounts/login/?next={request.path}')

        product = get_object_or_404(Product, id=product_id, is_active=True)
        wl, _ = Wishlist.objects.get_or_create(user=request.user)

        if product in wl.products.all():
            wl.products.remove(product)
            status = 'removed'
        else:
            wl.products.add(product)
            status = 'added'

        count = wl.products.count()

        if request.headers.get('x-requested-with') == 'XMLHttpRequest':
            return JsonResponse({'status': status, 'count': count})

        # Oddiy form POST — avvalgi sahifaga qayt
        referer = request.META.get('HTTP_REFERER', '/')
        return redirect(referer)

