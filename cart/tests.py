# cart/tests.py

from django.contrib.auth import get_user_model
from django.urls import reverse
from rest_framework.test import APITestCase

from catalog.models import Category, Product

from .models import Cart, CartItem

User = get_user_model()


class CartAPITests(APITestCase):
    @classmethod
    def setUpTestData(cls):
        cls.category = Category.objects.create(name="Electronics")
        cls.phone = Product.objects.create(
            category=cls.category, name="Phone", price="499.00", stock=5
        )
        cls.hidden = Product.objects.create(
            category=cls.category, name="Old Phone", price="99.00", stock=5, is_active=False
        )
        cls.user = User.objects.create_user(username="alice", password="test-pass-123")
        cls.other = User.objects.create_user(username="bob", password="test-pass-123")

    def setUp(self):
        # Log in as alice for each test. force_authenticate skips the token step.
        self.client.force_authenticate(user=self.user)

    def make_item(self, user, product, quantity=1):
        cart, _ = Cart.objects.get_or_create(user=user)
        return CartItem.objects.create(cart=cart, product=product, quantity=quantity)

    def test_cart_requires_login(self):
        self.client.force_authenticate(user=None)
        response = self.client.get(reverse("cart"))
        self.assertEqual(response.status_code, 401)

    def test_add_item_to_cart(self):
        response = self.client.post(
            reverse("cart-item-add"),
            {"product_id": self.phone.pk, "quantity": 2},
            format="json",
        )
        self.assertEqual(response.status_code, 201)
        self.assertEqual(CartItem.objects.get(cart__user=self.user).quantity, 2)

    def test_adding_same_product_increases_quantity(self):
        url = reverse("cart-item-add")
        self.client.post(url, {"product_id": self.phone.pk, "quantity": 1}, format="json")
        self.client.post(url, {"product_id": self.phone.pk, "quantity": 2}, format="json")

        item = CartItem.objects.get(cart__user=self.user)
        self.assertEqual(item.quantity, 3)
        self.assertEqual(CartItem.objects.filter(cart__user=self.user).count(), 1)

    def test_cannot_add_more_than_stock(self):
        response = self.client.post(
            reverse("cart-item-add"),
            {"product_id": self.phone.pk, "quantity": 6},
            format="json",
        )
        self.assertEqual(response.status_code, 400)
        self.assertFalse(CartItem.objects.filter(cart__user=self.user).exists())

    def test_cannot_add_inactive_product(self):
        response = self.client.post(
            reverse("cart-item-add"),
            {"product_id": self.hidden.pk, "quantity": 1},
            format="json",
        )
        self.assertEqual(response.status_code, 400)

    def test_update_quantity_within_stock(self):
        item = self.make_item(self.user, self.phone, quantity=1)
        response = self.client.patch(
            reverse("cart-item-detail", args=[item.pk]),
            {"quantity": 4},
            format="json",
        )
        self.assertEqual(response.status_code, 200)
        item.refresh_from_db()
        self.assertEqual(item.quantity, 4)

    def test_update_quantity_over_stock_rejected(self):
        item = self.make_item(self.user, self.phone, quantity=1)
        response = self.client.patch(
            reverse("cart-item-detail", args=[item.pk]),
            {"quantity": 10},
            format="json",
        )
        self.assertEqual(response.status_code, 400)
        item.refresh_from_db()
        self.assertEqual(item.quantity, 1)

    def test_user_cannot_update_another_users_item(self):
        item = self.make_item(self.other, self.phone, quantity=1)
        response = self.client.patch(
            reverse("cart-item-detail", args=[item.pk]),
            {"quantity": 2},
            format="json",
        )
        self.assertEqual(response.status_code, 404)

    def test_delete_item(self):
        item = self.make_item(self.user, self.phone)
        response = self.client.delete(reverse("cart-item-detail", args=[item.pk]))
        self.assertEqual(response.status_code, 204)
        self.assertFalse(CartItem.objects.filter(pk=item.pk).exists())

    def test_cart_total(self):
        self.make_item(self.user, self.phone, quantity=2)
        response = self.client.get(reverse("cart"))
        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.data["total"], "998.00")