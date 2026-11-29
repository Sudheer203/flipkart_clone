from django.contrib.auth.models import User
from django.core.management.base import BaseCommand

from accounts.models import Profile
from catalog.models import Category, Product


class Command(BaseCommand):
    help = "Create demo seller, customer, categories and products."

    def handle(self, *args, **options):
        seller, created = User.objects.get_or_create(username="seller1", defaults={"email": "seller1@example.com"})
        if created:
            seller.set_password("seller@123")
            seller.save()
        Profile.objects.get_or_create(user=seller, defaults={"role": Profile.SELLER})

        customer, created = User.objects.get_or_create(username="customer1", defaults={"email": "customer1@example.com"})
        if created:
            customer.set_password("customer@123")
            customer.save()
        Profile.objects.get_or_create(user=customer, defaults={"role": Profile.CUSTOMER})

        data = {
            "Mobiles": [("Galaxy M34 5G 128GB", 16999, 24999, 25), ("Redmi Note 13 Pro", 23999, 28999, 40)],
            "Laptops": [("Lenovo IdeaPad Slim 3", 38990, 56000, 12), ("HP 15s Core i5", 45990, 62000, 8)],
            "Fashion": [("Men's Cotton Casual Shirt", 599, 1499, 100), ("Women's Running Shoes", 1299, 2999, 60)],
            "Home & Kitchen": [("Non-stick Cookware Set (3 pcs)", 1199, 2499, 35)],
        }
        for cat_name, products in data.items():
            category, _ = Category.objects.get_or_create(name=cat_name)
            for name, price, mrp, stock in products:
                Product.objects.get_or_create(
                    name=name,
                    seller=seller,
                    defaults={
                        "category": category,
                        "price": price,
                        "mrp": mrp,
                        "stock": stock,
                        "description": f"{name} - quality product sold by FlipClone seller.",
                    },
                )
        self.stdout.write(self.style.SUCCESS("Demo data ready. seller1 / seller@123, customer1 / customer@123"))
