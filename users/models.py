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
