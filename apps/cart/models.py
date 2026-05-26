from django.db import models


class Wishlist(models.Model):
    user = models.OneToOneField('users.User', on_delete=models.CASCADE, related_name='wishlist')
    products = models.ManyToManyField('products.Product', blank=True)
    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"{self.user.email} wishlist"

