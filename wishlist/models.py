from django.db import models

class Product(models.Model):
    name = models.CharField(max_length=150, unique=True)
    price = models.DecimalField(max_digits=10, decimal_places=2)
    link = models.URLField(blank=True, null=True)

    def __str__(self):
        return f"{self.name} ({self.price})"


class WishlistItem(models.Model):
    product = models.ForeignKey(Product, on_delete=models.CASCADE, related_name='wishlist_items')
    user_email = models.EmailField()
    last_notified_price = models.DecimalField(max_digits=10, decimal_places=2, null=True, blank=True)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        unique_together = ('product', 'user_email')

    def __str__(self):
        return f"{self.user_email} → {self.product.name}"

from django.db import models

class Product(models.Model):
    name = models.CharField(max_length=150, unique=True)
    price = models.DecimalField(max_digits=10, decimal_places=2)
    link = models.URLField(blank=True, null=True)

    def __str__(self):
        return f"{self.name} ({self.price})"


class WishlistItem(models.Model):
    product = models.ForeignKey(Product, on_delete=models.CASCADE, related_name='wishlist_items')
    user_email = models.EmailField()
    last_notified_price = models.DecimalField(max_digits=10, decimal_places=2, null=True, blank=True)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        unique_together = ('product', 'user_email')

    def __str__(self):
        return f"{self.user_email} → {self.product.name}"



class Notification(models.Model):
    user_email = models.EmailField()
    product = models.ForeignKey(Product, on_delete=models.CASCADE)
    message = models.TextField()
    created_at = models.DateTimeField(auto_now_add=True)
    is_read = models.BooleanField(default=False)

    def __str__(self):
        return f"Notification for {self.user_email}: {self.product.name}"

