
from rest_framework import viewsets
from rest_framework.permissions import BasePermission, SAFE_METHODS

from .models import Category
from .serializers import CategorySerializer


class IsAdminOrReadOnly(BasePermission):

    def has_permission(self, request, view):

        if request.method in SAFE_METHODS:
            return True

        return bool(
            request.user
            and request.user.is_authenticated
            and request.user.is_staff
        )


class CategoryViewSet(viewsets.ModelViewSet):

    queryset = Category.objects.filter(is_active=True)
    serializer_class = CategorySerializer
    permission_classes = [IsAdminOrReadOnly]