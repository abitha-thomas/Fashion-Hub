from rest_framework.views import APIView
from rest_framework.response import Response
from rest_framework.permissions import IsAuthenticated
from rest_framework import status

from .models import Wishlist, WishlistItem
from .serializers import WishlistSerializer
from products.models import Product


class WishlistView(APIView):

    permission_classes = [IsAuthenticated]

    def get(self, request):

        wishlist, created = Wishlist.objects.get_or_create(
            user=request.user
        )

        serializer = WishlistSerializer(wishlist)

        return Response(serializer.data)


class AddToWishlistView(APIView):

    permission_classes = [IsAuthenticated]

    def post(self, request):

        product_id = request.data.get('product_id')

        try:
            product = Product.objects.get(
                id=product_id,
                is_active=True
            )

            wishlist, created = Wishlist.objects.get_or_create(
                user=request.user
            )

            item, created = WishlistItem.objects.get_or_create(
                wishlist=wishlist,
                product=product
            )

            if not created:
                return Response(
                    {"message": "Product already in wishlist"},
                    status=status.HTTP_200_OK
                )

            return Response(
                {"message": "Product added to wishlist successfully"},
                status=status.HTTP_201_CREATED
            )

        except Product.DoesNotExist:
            return Response(
                {"error": "Product not found"},
                status=status.HTTP_404_NOT_FOUND
            )


class RemoveFromWishlistView(APIView):

    permission_classes = [IsAuthenticated]

    def delete(self, request, item_id):

        try:
            item = WishlistItem.objects.get(
                id=item_id,
                wishlist__user=request.user
            )

            item.delete()

            return Response(
                {"message": "Product removed from wishlist successfully"},
                status=status.HTTP_200_OK
            )

        except WishlistItem.DoesNotExist:
            return Response(
                {"error": "Wishlist item not found"},
                status=status.HTTP_404_NOT_FOUND
            )
