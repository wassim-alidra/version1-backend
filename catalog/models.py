from django.db import models
from django.conf import settings

class Category(models.Model):
    name = models.CharField(max_length=255)
    description = models.TextField(blank=True, null=True)

    def __str__(self):
        return self.name
    
    class Meta:
        verbose_name_plural = 'Categories'

class Product(models.Model):
    name = models.CharField(max_length=255)
    description = models.TextField(blank=True, null=True)
    image = models.ImageField(upload_to='official_products/', blank=True, null=True)
    category = models.ForeignKey(Category, on_delete=models.CASCADE, related_name='products')

    def __str__(self):
        return self.name

class FarmerProduct(models.Model):
    STATUS_CHOICES = (
        ('available', 'Available'),
        ('out_of_stock', 'Out of Stock'),
        ('archived', 'Archived'),
    )
    farmer = models.ForeignKey('users.Farmer', on_delete=models.CASCADE, related_name='farmer_products')
    product = models.ForeignKey(Product, on_delete=models.CASCADE, related_name='farmer_offers')
    quantity = models.DecimalField(max_digits=10, decimal_places=2, help_text="Quantity in kg")
    price_per_kg = models.DecimalField(max_digits=10, decimal_places=2)
    date_added = models.DateTimeField(auto_now_add=True)
    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default='available')

    def __str__(self):
        return f"{self.product.name} from {self.farmer.user.username} ({self.quantity}kg @ {self.price_per_kg})"

class OfficialPrice(models.Model):
    product = models.ForeignKey(Product, on_delete=models.CASCADE, related_name='official_prices')
    min_price = models.DecimalField(max_digits=10, decimal_places=2)
    max_price = models.DecimalField(max_digits=10, decimal_places=2)
    publication_date = models.DateField(auto_now_add=True)

    def __str__(self):
        return f"Prices for {self.product.name} on {self.publication_date}"

class Review(models.Model):
    buyer = models.ForeignKey('users.Buyer', on_delete=models.CASCADE, related_name='reviews')
    farmer_product = models.ForeignKey(FarmerProduct, on_delete=models.CASCADE, related_name='reviews')
    rating = models.PositiveSmallIntegerField(help_text="1 to 5")
    comment = models.TextField(blank=True, null=True)
    review_date = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"Review by {self.buyer.user.username} for {self.farmer_product.product.name}"
