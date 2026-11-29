from django import forms

from .models import Product


class ProductForm(forms.ModelForm):
    class Meta:
        model = Product
        fields = ("name", "category", "description", "price", "mrp", "stock", "image", "is_active")
        widgets = {"description": forms.Textarea(attrs={"rows": 4})}

    def clean(self):
        data = super().clean()
        price, mrp = data.get("price"), data.get("mrp")
        if price is not None and mrp is not None and price > mrp:
            self.add_error("price", "Selling price cannot be higher than MRP.")
        return data
