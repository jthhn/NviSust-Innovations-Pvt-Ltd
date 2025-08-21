# inventory/views.py

# import DRF utilities
from rest_framework import generics, permissions
# import our models and serializers
from .models import Product, Order
from .serializers import ProductSerializer, OrderCreateSerializer, OrderReadSerializer

# custom permission: allow GET for anyone, but write only for admins
class ReadOnlyOrAdmin(permissions.BasePermission):
    # safe methods list check
    def has_permission(self, request, view):
        # allow GET/HEAD/OPTIONS for all
        if request.method in permissions.SAFE_METHODS:
            return True
        # restrict POST/PUT/PATCH/DELETE to admin users
        return bool(request.user and request.user.is_staff)


# /products GET (list) + POST (create) with admin restriction on POST
class ProductListCreateView(generics.ListCreateAPIView):
    # queryset for listing
    queryset = Product.objects.select_related('stock').all()
    # serializer for input/output
    serializer_class = ProductSerializer
    # permissions according to policy
    permission_classes = [ReadOnlyOrAdmin]


# /orders GET (list, read serializer) and POST (create, create serializer)
class OrderListCreateView(generics.ListCreateAPIView):
    # base queryset for GET
    queryset = Order.objects.prefetch_related('items__product').all()
    # dynamic serializer selection for GET vs POST
    def get_serializer_class(self):
        # GET uses read serializer
        if self.request.method in ('GET',):
            return OrderReadSerializer
        # POST uses create serializer to enforce stock logic
        return OrderCreateSerializer
    # everyone can place an order in this example; tighten as needed
    permission_classes = [permissions.AllowAny]
