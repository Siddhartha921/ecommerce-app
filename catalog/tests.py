# catalog/tests.py

from django.urls import reverse
from rest_framework.test import APITestCase

from .models import Category, Product


class CatalogAPITests(APITestCase):
    @classmethod
    def setUpTestData(cls):
        # Runs once for the whole class. Creates the data every test reads.
        cls.category = Category.objects.create(name="Electronics")
        cls.active = Product.objects.create(
            category=cls.category, name="Phone", price="499.00", stock=5, is_active=True
        )
        cls.hidden = Product.objects.create(
            category=cls.category, name="Old Phone", price="99.00", stock=0, is_active=False
        )

    def test_category_list_is_public(self):
        response = self.client.get(reverse("category-list"))
        self.assertEqual(response.status_code, 200)
        self.assertEqual(len(response.data), 1)

    def test_product_list_shows_only_active_products(self):
        response = self.client.get(reverse("product-list"))
        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.data["count"], 1)
        self.assertEqual(response.data["results"][0]["name"], "Phone")

    def test_inactive_product_detail_returns_404(self):
        response = self.client.get(reverse("product-detail", args=[self.hidden.pk]))
        self.assertEqual(response.status_code, 404)

    def test_search_filters_products(self):
        response = self.client.get(reverse("product-list"), {"search": "Phone"})
        self.assertEqual(response.data["count"], 1)

    def test_invalid_category_filter_does_not_crash(self):
        response = self.client.get(reverse("product-list"), {"category": "abc"})
        self.assertEqual(response.status_code, 200)