from django.conf import settings
from django.db import models


class Profile(models.Model):
    CUSTOMER = "customer"
    SELLER = "seller"
    ROLE_CHOICES = [(CUSTOMER, "Customer"), (SELLER, "Seller")]

    user = models.OneToOneField(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name="profile")
    role = models.CharField(max_length=10, choices=ROLE_CHOICES, default=CUSTOMER)
    phone = models.CharField(max_length=15, blank=True)
    address = models.TextField(blank=True)

    def __str__(self):
        return f"{self.user.username} ({self.role})"
