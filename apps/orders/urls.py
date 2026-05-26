from django.urls import path
from . import views

app_name = 'orders'

urlpatterns = [
    path('checkout/', views.CheckoutView.as_view(), name='checkout'),
    path('create/', views.OrderCreateView.as_view(), name='create'),
    path('<int:pk>/', views.OrderDetailView.as_view(), name='detail'),
    path('history/', views.OrderHistoryView.as_view(), name='history'),
    path('payment/<int:order_id>/', views.PaymentView.as_view(), name='payment'),
    path('payment/<int:order_id>/confirm/', views.PaymentConfirmView.as_view(), name='payment_confirm'),
    path('payment/success/', views.PaymentSuccessView.as_view(), name='payment_success'),
    path('payment/cancel/', views.PaymentCancelView.as_view(), name='payment_cancel'),
]
