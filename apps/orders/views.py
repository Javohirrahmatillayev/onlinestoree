import stripe
from django.conf import settings
from django.contrib import messages
from django.contrib.auth.mixins import LoginRequiredMixin
from django.http import JsonResponse
from django.shortcuts import redirect, get_object_or_404
from django.utils import timezone
from django.views import View
from django.views.generic import DetailView, ListView, TemplateView
from apps.cart.cart import Cart
from .models import Order, OrderItem
from .forms import OrderCreateForm

stripe.api_key = settings.STRIPE_SECRET_KEY


class CheckoutView(LoginRequiredMixin, TemplateView):
    template_name = 'orders/checkout.html'

    def get(self, request, *args, **kwargs):
        cart = Cart(request)
        if len(cart) == 0:
            messages.warning(request, 'Savat bo\'sh. Avval mahsulot qo\'shing.')
            return redirect('cart:detail')
        return super().get(request, *args, **kwargs)

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context['form'] = OrderCreateForm(user=self.request.user)
        context['cart'] = Cart(self.request)
        return context


class OrderCreateView(LoginRequiredMixin, View):
    def post(self, request):
        cart = Cart(request)
        if len(cart) == 0:
            return redirect('cart:detail')

        form = OrderCreateForm(request.POST, user=request.user)
        if form.is_valid():
            order = form.save(commit=False)
            order.user = request.user
            order.total_price = cart.get_total_price()
            order.save()
            for item in cart:
                OrderItem.objects.create(
                    order=order,
                    product=item['product'],
                    product_name=item['product'].name,
                    price=item['price'],
                    quantity=item['quantity'],
                )
            cart.clear()
            return redirect('orders:payment', order_id=order.id)

        # Form noto'g'ri bo'lsa, checkout sahifasiga qayt
        messages.error(request, 'Iltimos, barcha maydonlarni to\'g\'ri to\'ldiring.')
        return redirect('orders:checkout')


class PaymentView(LoginRequiredMixin, TemplateView):
    template_name = 'orders/payment.html'

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        order = get_object_or_404(Order, id=kwargs['order_id'], user=self.request.user)

        # Stripe PaymentIntent yaratish
        client_secret = None
        if settings.STRIPE_SECRET_KEY and not settings.STRIPE_SECRET_KEY.startswith('sk_test_your'):
            try:
                intent = stripe.PaymentIntent.create(
                    amount=int(order.total_price * 100),  # sentlarda
                    currency='usd',
                    metadata={'order_id': order.id},
                )
                client_secret = intent.client_secret
                order.stripe_payment_intent = intent.id
                order.save(update_fields=['stripe_payment_intent'])
            except stripe.error.StripeError:
                pass

        context['order'] = order
        context['client_secret'] = client_secret
        context['stripe_public_key'] = settings.STRIPE_PUBLIC_KEY
        return context


class PaymentConfirmView(LoginRequiredMixin, View):
    """Stripe to'lovdan keyin buyurtmani 'paid' qilish.
    AJAX so'rovlar uchun JSON, oddiy form POST uchun redirect."""

    def post(self, request, order_id):
        order = get_object_or_404(Order, id=order_id, user=request.user)
        payment_intent_id = request.POST.get('payment_intent_id', '')

        order.paid = True
        order.paid_at = timezone.now()
        order.status = 'processing'
        if payment_intent_id:
            order.stripe_payment_intent = payment_intent_id
        order.save(update_fields=['paid', 'paid_at', 'status', 'stripe_payment_intent'])

        success_url = f"{'/orders/payment/success/'}?order={order.id}"

        # AJAX so'rov (Stripe.js) uchun JSON
        if request.headers.get('x-requested-with') == 'XMLHttpRequest' or \
           request.content_type == 'application/json':
            return JsonResponse({'status': 'ok', 'redirect': success_url})

        # Oddiy form POST (demo to'lov) uchun redirect
        messages.success(request, f'Buyurtma #{order.id} muvaffaqiyatli to\'landi!')
        return redirect(success_url)


class OrderDetailView(LoginRequiredMixin, DetailView):
    model = Order
    template_name = 'orders/detail.html'
    context_object_name = 'order'

    def get_queryset(self):
        return Order.objects.filter(user=self.request.user).prefetch_related('items')


class OrderHistoryView(LoginRequiredMixin, ListView):
    model = Order
    template_name = 'orders/history.html'
    context_object_name = 'orders'
    paginate_by = 10

    def get_queryset(self):
        return Order.objects.filter(user=self.request.user).prefetch_related('items').order_by('-created_at')


class PaymentSuccessView(TemplateView):
    template_name = 'orders/payment_success.html'


class PaymentCancelView(TemplateView):
    template_name = 'orders/payment_cancel.html'
