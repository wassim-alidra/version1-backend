from django.db import models

class Delivery(models.Model):
    STATUS_CHOICES = (
        ('waiting', 'Waiting'),
        ('assigned', 'Assigned'),
        ('in_transit', 'In Transit'),
        ('delivered', 'Delivered'),
        ('failed', 'Failed'),
        ('cancelled', 'Cancelled'),
    )
    order = models.OneToOneField('orders.Order', on_delete=models.CASCADE, related_name='delivery')
    transporter = models.ForeignKey('users.Transporter', on_delete=models.SET_NULL, null=True, blank=True, related_name='deliveries')
    delivery_status = models.CharField(max_length=20, choices=STATUS_CHOICES, default='waiting')
    assigned_at = models.DateTimeField(null=True, blank=True)
    picked_up_at = models.DateTimeField(null=True, blank=True)
    delivered_at = models.DateTimeField(null=True, blank=True)
    current_location = models.CharField(max_length=255, blank=True, null=True)
    tracking_notes = models.TextField(blank=True, null=True)

    def __str__(self):
        return f"Delivery for Order #{self.order.id}"
