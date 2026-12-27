
from django.db import transaction
from rest_framework.views import APIView
from rest_framework.response import Response
from rest_framework.permissions import IsAuthenticated
from rest_framework import status

from .models import Order, OrderItem
from .serializers import OrderSerializer
from cart.models import Cart


class OrderListCreateView(APIView):

    permission_classes = [IsAuthenticated]

    def get(self, request):

        orders = Order.objects.filter(
            user=request.user
        ).order_by('-created_at')

        serializer = OrderSerializer(orders, many=True)

        return Response(serializer.data)

    def post(self, request):

        shipping_address = request.data.get('shipping_address')

        if not shipping_address:
            return Response(
                {"error": "Shipping address is required"},
                status=status.HTTP_400_BAD_REQUEST
            )

        cart = Cart.objects.filter(
            user=request.user
        ).first()

        if not cart or not cart.items.exists():
            return Response(
                {"error": "Your cart is empty"},
                status=status.HTTP_400_BAD_REQUEST
            )

        with transaction.atomic():

            cart_items = cart.items.select_related('product').all()

            for item in cart_items:
                if not item.product.is_active or item.quantity > item.product.stock:
                    return Response(
                        {"error": f"Insufficient stock for {item.product.name}"},
                        status=status.HTTP_400_BAD_REQUEST
                    )

            total_amount = sum(
                item.product.price * item.quantity
                for item in cart_items
            )

            order = Order.objects.create(
                user=request.user,
                total_amount=total_amount,
                shipping_address=shipping_address
            )

            for item in cart_items:

                OrderItem.objects.create(
                    order=order,
                    product=item.product,
                    product_name=item.product.name,
                    price=item.product.price,
                    quantity=item.quantity
                )

                item.product.stock -= item.quantity
                item.product.save(update_fields=['stock'])

            cart.items.all().delete()

        serializer = OrderSerializer(order)

        return Response(
            {
                "message": "Order placed successfully",
                "order": serializer.data
            },
            status=status.HTTP_201_CREATED
        )