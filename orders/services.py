# orders/services.py

from decimal import Decimal

from django.db import transaction
from django.db.models import F
from rest_framework.exceptions import ValidationError

from cart.models import Cart, CartItem
from catalog.models import Product

from .models import Order, OrderItem


@transaction.atomic
def checkout(user):
    try:
        cart = Cart.objects.get(user=user)
    except Cart.DoesNotExist:
        raise ValidationError({"cart": "Your cart is empty."})

    items = list(CartItem.objects.filter(cart=cart).select_related("product"))
    if not items:
        raise ValidationError({"cart": "Your cart is empty."})

    # Check every item before changing anything
    for item in items:
        product = item.product
        if not product.is_active:
            raise ValidationError({"cart": f"{product.name} is no longer available."})
        if item.quantity > product.stock:
            raise ValidationError(
                {"cart": f"Only {product.stock} units of {product.name} are in stock."}
            )

    order = Order.objects.create(user=user)
    total = Decimal("0.00")

    for item in items:
        product = item.product

        # Copy name and price into the order so later catalog changes don't affect it
        OrderItem.objects.create(
            order=order,
            product=product,
            product_name=product.name,
            unit_price=product.price,
            quantity=item.quantity,
        )

        # Reduce stock in the database instead of computing it in Python
        Product.objects.filter(pk=product.pk).update(stock=F("stock") - item.quantity)

        total += product.price * item.quantity

    order.total = total
    order.save(update_fields=["total"])

    # Empty the cart only after the order was created
    CartItem.objects.filter(cart=cart).delete()

    return order

