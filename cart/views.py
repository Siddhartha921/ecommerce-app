# cart/views.py

from rest_framework import generics, status
from rest_framework.exceptions import ValidationError
from rest_framework.response import Response
from rest_framework.views import APIView

from .models import Cart, CartItem
from .serializers import CartItemSerializer, CartItemUpdateSerializer, CartSerializer


def get_user_cart(user):
    cart, _ = Cart.objects.get_or_create(user=user)
    return cart


class CartView(generics.RetrieveAPIView):
    serializer_class = CartSerializer

    def get_object(self):
        cart = get_user_cart(self.request.user)
        return Cart.objects.prefetch_related("items__product").get(pk=cart.pk)


class AddCartItemView(APIView):
    def post(self, request):
        serializer = CartItemSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)

        product = serializer.validated_data["product"]
        quantity = serializer.validated_data["quantity"]
        cart = get_user_cart(request.user)

        item = CartItem.objects.filter(cart=cart, product=product).first()
        new_quantity = quantity + (item.quantity if item else 0)

        if new_quantity > product.stock:
            raise ValidationError(
                {"quantity": f"Only {product.stock} units of {product.name} are in stock."}
            )

        if item:
            item.quantity = new_quantity
            item.save()
        else:
            item = CartItem.objects.create(cart=cart, product=product, quantity=quantity)

        return Response(CartItemSerializer(item).data, status=status.HTTP_201_CREATED)


class CartItemDetailView(generics.RetrieveUpdateDestroyAPIView):
    serializer_class = CartItemUpdateSerializer

    def get_queryset(self):
        return CartItem.objects.filter(cart__user=self.request.user).select_related("product")

    def perform_update(self, serializer):
        quantity = serializer.validated_data.get("quantity", serializer.instance.quantity)
        product = serializer.instance.product

        if quantity > product.stock:
            raise ValidationError(
                {"quantity": f"Only {product.stock} units of {product.name} are in stock."}
            )

        serializer.save()