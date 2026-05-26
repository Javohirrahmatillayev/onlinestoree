from django.urls import path
from . import views

app_name = 'cart'

urlpatterns = [
    path('', views.CartDetailView.as_view(), name='detail'),
    path('add/<int:product_id>/', views.CartAddView.as_view(), name='add'),
    path('update/<int:product_id>/', views.CartUpdateView.as_view(), name='update'),
    path('remove/<int:product_id>/', views.CartRemoveView.as_view(), name='remove'),
    # Wishlist
    path('wishlist/', views.WishlistView.as_view(), name='wishlist'),
    path('wishlist/toggle/<int:product_id>/', views.WishlistToggleView.as_view(), name='wishlist_toggle'),
]
