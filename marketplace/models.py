from django.db import models
from django.contrib.auth.models import AbstractUser

class User(AbstractUser):
    ROLE_CHOICES = (
        ('farmer', 'Farmer'),
        ('buyer', 'Buyer'),
        ('transporter', 'Transporter'),
        ('admin', 'Admin'),
    )
    STATUS_CHOICES = (
        ('active', 'Active'),
        ('suspended', 'Suspended'),
        ('rejected', 'Rejected'),
    )
    
    full_name = models.CharField(max_length=255)
    phone = models.CharField(max_length=20, blank=True, null=True)
    address = models.TextField(blank=True, null=True)
    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default='active')
    role = models.CharField(max_length=20, choices=ROLE_CHOICES, default='buyer')

    def __str__(self):
        return f"{self.username} - {self.role}"


class Farmer(models.Model):
    user = models.OneToOneField(User, on_delete=models.CASCADE, related_name='farmer_profile')
    experience_years = models.PositiveIntegerField(default=0)

    def __str__(self):
        return f"Farmer: {self.user.full_name or self.user.username}"


class Buyer(models.Model):
    user = models.OneToOneField(User, on_delete=models.CASCADE, related_name='buyer_profile')

    def __str__(self):
        return f"Buyer: {self.user.full_name or self.user.username}"


class Transporter(models.Model):
    user = models.OneToOneField(User, on_delete=models.CASCADE, related_name='transporter_profile')
    vehicle_type = models.CharField(max_length=100)
    vehicle_number = models.CharField(max_length=50)
    availability = models.BooleanField(default=True)

    def __str__(self):
        return f"Transporter: {self.user.full_name or self.user.username} - {self.vehicle_number}"


class MinistryAdmin(models.Model):
    user = models.OneToOneField(User, on_delete=models.CASCADE, related_name='ministry_admin_profile')

    def __str__(self):
        return f"Admin: {self.user.full_name or self.user.username}"


class Category(models.Model):
    name = models.CharField(max_length=255)
    description = models.TextField(blank=True, null=True)

    def __str__(self):
        return self.name
    
    class Meta:
        verbose_name_plural = 'Categories'


class Product(models.Model):
    """
    Official/general product created by ministry only.
    """
    name = models.CharField(max_length=255)
    description = models.TextField(blank=True, null=True)
    image = models.ImageField(upload_to='official_products/', blank=True, null=True)
    category = models.ForeignKey(Category, on_delete=models.CASCADE, related_name='products')

    def __str__(self):
        return self.name


class FarmerProduct(models.Model):
    """
    The real published farmer offer based on an official Product.
    """
    STATUS_CHOICES = (
        ('available', 'Available'),
        ('out_of_stock', 'Out of Stock'),
        ('archived', 'Archived'),
    )

    farmer = models.ForeignKey(Farmer, on_delete=models.CASCADE, related_name='farmer_products')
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


class Cart(models.Model):
    STATUS_CHOICES = (
        ('active', 'Active'),
        ('checked_out', 'Checked Out'),
    )
    buyer = models.ForeignKey(Buyer, on_delete=models.CASCADE, related_name='carts')
    created_at = models.DateTimeField(auto_now_add=True)
    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default='active')

    def __str__(self):
        return f"Cart #{self.id} for {self.buyer.user.username}"


class CartItem(models.Model):
    cart = models.ForeignKey(Cart, on_delete=models.CASCADE, related_name='items')
    farmer_product = models.ForeignKey(FarmerProduct, on_delete=models.CASCADE)
    quantity = models.DecimalField(max_digits=10, decimal_places=2)
    unit_price = models.DecimalField(max_digits=10, decimal_places=2)

    def __str__(self):
        return f"{self.quantity}kg of {self.farmer_product.product.name}"


class Order(models.Model):
    STATUS_CHOICES = (
        ('pending', 'Pending'),
        ('accepted', 'Accepted'),
        ('rejected', 'Rejected'),
        ('preparing', 'Preparing'),
        ('shipped', 'Shipped'),
        ('delivered', 'Delivered'),
        ('cancelled', 'Cancelled'),
    )
    buyer = models.ForeignKey(Buyer, on_delete=models.CASCADE, related_name='orders')
    order_date = models.DateTimeField(auto_now_add=True)
    total_amount = models.DecimalField(max_digits=10, decimal_places=2, default=0.00)
    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default='pending')

    def __str__(self):
        return f"Order #{self.id} by {self.buyer.user.username}"


class OrderItem(models.Model):
    order = models.ForeignKey(Order, on_delete=models.CASCADE, related_name='items')
    farmer_product = models.ForeignKey(FarmerProduct, on_delete=models.SET_NULL, null=True)
    quantity = models.DecimalField(max_digits=10, decimal_places=2)
    unit_price = models.DecimalField(max_digits=10, decimal_places=2)
    subtotal = models.DecimalField(max_digits=10, decimal_places=2)

    def __str__(self):
        return f"Item for Order #{self.order.id}"


class Delivery(models.Model):
    STATUS_CHOICES = (
        ('waiting', 'Waiting'),
        ('assigned', 'Assigned'),
        ('in_transit', 'In Transit'),
        ('delivered', 'Delivered'),
        ('failed', 'Failed'),
        ('cancelled', 'Cancelled'),
    )
    order = models.OneToOneField(Order, on_delete=models.CASCADE, related_name='delivery')
    transporter = models.ForeignKey(Transporter, on_delete=models.SET_NULL, null=True, blank=True, related_name='deliveries')
    delivery_status = models.CharField(max_length=20, choices=STATUS_CHOICES, default='waiting')
    assigned_at = models.DateTimeField(null=True, blank=True)
    picked_up_at = models.DateTimeField(null=True, blank=True)
    delivered_at = models.DateTimeField(null=True, blank=True)
    current_location = models.CharField(max_length=255, blank=True, null=True)
    tracking_notes = models.TextField(blank=True, null=True)

    def __str__(self):
        return f"Delivery for Order #{self.order.id}"


class Review(models.Model):
    buyer = models.ForeignKey(Buyer, on_delete=models.CASCADE, related_name='reviews')
    farmer_product = models.ForeignKey(FarmerProduct, on_delete=models.CASCADE, related_name='reviews')
    rating = models.PositiveSmallIntegerField(help_text="1 to 5")
    comment = models.TextField(blank=True, null=True)
    review_date = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"Review by {self.buyer.user.username} for {self.farmer_product.product.name}"


class Complaint(models.Model):
    STATUS_CHOICES = (
        ('open', 'Open'),
        ('in_progress', 'In Progress'),
        ('resolved', 'Resolved'),
        ('rejected', 'Rejected'),
    )
    user = models.ForeignKey(User, on_delete=models.CASCADE, related_name='complaints')
    subject = models.CharField(max_length=255)
    message = models.TextField()
    complaint_date = models.DateTimeField(auto_now_add=True)
    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default='open')

    def __str__(self):
        return f"Complaint #{self.id} from {self.user.username}"


class Notification(models.Model):
    user = models.ForeignKey(User, on_delete=models.CASCADE, related_name='notifications')
    title = models.CharField(max_length=255)
    message = models.TextField()
    created_at = models.DateTimeField(auto_now_add=True)
    is_read = models.BooleanField(default=False)

    def __str__(self):
        return f"Notification for {self.user.username}: {self.title}"


class Farm(models.Model):
    farmer = models.ForeignKey(Farmer, on_delete=models.CASCADE, related_name='farms')
    name = models.CharField(max_length=255)
    location = models.CharField(max_length=255)
    area = models.DecimalField(max_digits=10, decimal_places=2, help_text="Area in hectares or acres")
    description = models.TextField(blank=True, null=True)

    def __str__(self):
        return f"{self.name} ({self.farmer.user.username})"


class FireCapture(models.Model):
    STATUS_CHOICES = (
        ('detected', 'Detected'),
        ('confirmed', 'Confirmed'),
        ('resolved', 'Resolved'),
    )
    farmer = models.ForeignKey(Farmer, on_delete=models.CASCADE, related_name='fire_captures')
    farm = models.ForeignKey(Farm, on_delete=models.SET_NULL, null=True, blank=True)
    location = models.CharField(max_length=255, help_text="GPS Coordinates or physical location")
    capture_date = models.DateTimeField(auto_now_add=True)
    alert_level = models.CharField(max_length=50)
    description = models.TextField(blank=True, null=True)
    image = models.ImageField(upload_to='fire_captures/', blank=True, null=True)
    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default='detected')

    def __str__(self):
        return f"Fire Alert at {self.location} on {self.capture_date}"
