from django.db import models

class Farm(models.Model):
    farmer = models.ForeignKey('users.Farmer', on_delete=models.CASCADE, related_name='farms')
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
    farmer = models.ForeignKey('users.Farmer', on_delete=models.CASCADE, related_name='fire_captures')
    farm = models.ForeignKey(Farm, on_delete=models.SET_NULL, null=True, blank=True)
    location = models.CharField(max_length=255, help_text="GPS Coordinates or physical location")
    capture_date = models.DateTimeField(auto_now_add=True)
    alert_level = models.CharField(max_length=50)
    description = models.TextField(blank=True, null=True)
    image = models.ImageField(upload_to='fire_captures/', blank=True, null=True)
    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default='detected')

    def __str__(self):
        return f"Fire Alert at {self.location} on {self.capture_date}"
