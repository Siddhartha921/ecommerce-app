# orders/tests.py

from decimal import Decimal

from django.contrib.auth import get_user_model
from django.urls import reverse
from rest_framework.test import APITestCase

from cart.models import Cart, CartItem
from catalog.models import Category, Product

from .models import Order

User = get_user_model()


class CheckoutTests(APITestCase):
    @classmethod
    def setUpTestData(cls):
        cls.category = Category.objects.create(name="Electronics")
        cls.phone = Product.objects.create(
            category=cls.category, name="Phone", price="499.00", stock=5
        )
        cls.tablet = Product.objects.create(
            category=cls.category, name="Tablet", price="299.00", stock=2
        )
        cls.alice = User.objects.create_user(username="alice", password="test-pass-123")
        cls.bob = User.objects.create_user(username="bob", password="test-pass-123")

    def setUp(self):
        self.client.force_authenticate(user=self.alice)

    def add_to_cart(self, product, quantity):
        cart, _ = Cart.objects.get_or_create(user=self.alice)
        return CartItem.objects.create(cart=cart, product=product, quantity=quantity)

    def test_checkout_creates_order_and_clears_cart(self):
        self.add_to_cart(self.phone, 2)

        response = self.client.post(reverse("checkout"))

        self.assertEqual(response.status_code, 201)
        order = Order.objects.get(user=self.alice)
        self.assertEqual(order.total, Decimal("998.00"))
        self.assertEqual(order.items.count(), 1)
        self.assertEqual(CartItem.objects.filter(cart__user=self.alice).count(), 0)

    def test_checkout_reduces_stock(self):
        self.add_to_cart(self.phone, 2)

        self.client.post(reverse("checkout"))

        self.phone.refresh_from_db()
        self.assertEqual(self.phone.stock, 3)

    def test_order_keeps_price_after_product_price_changes(self):
        self.add_to_cart(self.phone, 1)
        self.client.post(reverse("checkout"))

        self.phone.price = Decimal("600.00")
        self.phone.save()

        order_item = Order.objects.get(user=self.alice).items.get()
        self.assertEqual(order_item.unit_price, Decimal("499.00"))
        self.assertEqual(order_item.product_name, "Phone")

    def test_empty_cart_is_rejected(self):
        response = self.client.post(reverse("checkout"))

        self.assertEqual(response.status_code, 400)
        self.assertFalse(Order.objects.exists())

    def test_failed_checkout_changes_nothing(self):
        # Phone is available, but tablet asks for more units than exist
        self.add_to_cart(self.phone, 2)
        self.add_to_cart(self.tablet, 3)

        response = self.client.post(reverse("checkout"))

        self.assertEqual(response.status_code, 400)
        self.assertFalse(Order.objects.exists())
        self.phone.refresh_from_db()
        self.tablet.refresh_from_db()
        self.assertEqual(self.phone.stock, 5)
        self.assertEqual(self.tablet.stock, 2)
        self.assertEqual(CartItem.objects.filter(cart__user=self.alice).count(), 2)

    def test_inactive_product_is_rejected_at_checkout(self):
        self.add_to_cart(self.phone, 1)
        self.phone.is_active = False
        self.phone.save()

        response = self.client.post(reverse("checkout"))

        self.assertEqual(response.status_code, 400)
        self.assertFalse(Order.objects.exists())

    def test_order_list_shows_only_own_orders(self):
        self.add_to_cart(self.phone, 1)
        self.client.post(reverse("checkout"))
        Order.objects.create(user=self.bob, total=Decimal("0.00"))

        response = self.client.get(reverse("order-list"))

        self.assertEqual(response.status_code, 200)
        self.assertEqual(len(response.data), 1)

    def test_user_cannot_see_another_users_order(self):
        bobs_order = Order.objects.create(user=self.bob, total=Decimal("0.00"))

        response = self.client.get(reverse("order-detail", args=[bobs_order.pk]))

        self.assertEqual(response.status_code, 404)