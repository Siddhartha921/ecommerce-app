# orders/views.py

from django.db import IntegrityError
from rest_framework import generics, status
from rest_framework.response import Response
from rest_framework.views import APIView

from .models import Order
from .serializers import OrderSerializer
from .services import checkout


class CheckoutView(APIView):
    def post(self, request):
        try:
            order = checkout(request.user)
        except IntegrityError:
            # The database refused a stock value below zero, so another checkout
            # took the last units after our check. The transaction was rolled back.
            return Response(
                {"detail": "Stock changed while you were checking out. Please review your cart."},
                status=status.HTTP_400_BAD_REQUEST,
            )
        return Response(OrderSerializer(order).data, status=status.HTTP_201_CREATED)


class OrderListView(generics.ListAPIView):
    serializer_class = OrderSerializer

    def get_queryset(self):
        return (
            Order.objects.filter(user=self.request.user)
            .prefetch_related("items")
        )


class OrderDetailView(generics.RetrieveAPIView):
    serializer_class = OrderSerializer

    def get_queryset(self):
        return (
            Order.objects.filter(user=self.request.user)
            .prefetch_related("items")
        )