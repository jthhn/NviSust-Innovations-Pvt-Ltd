# inventory/serializers.py

# import serializer base classes
from rest_framework import serializers
# import transaction for atomic stock updates
from django.db import transaction
# import models referenced by serializers
from .models import Product, Supplier, Stock, Order, OrderItem

# define a simple supplier serializer for listing/creation
class SupplierSerializer(serializers.ModelSerializer):
    # meta tells DRF which model/fields to use
    class Meta:
        model = Supplier
        fields = ['id', 'name', 'email', 'phone', 'created_at']


# define a stock serializer to expose quantity
class StockSerializer(serializers.ModelSerializer):
    # meta binds to Stock model
    class Meta:
        model = Stock
        fields = ['quantity', 'replenished_at']


# define product serializer for read/write
class ProductSerializer(serializers.ModelSerializer):
    # nest stock info read-only
    stock = StockSerializer(read_only=True)
    # accept supplier IDs for linking
    supplier_ids = serializers.PrimaryKeyRelatedField(
        queryset=Supplier.objects.all(),
        write_only=True,
        many=True,
        required=False
    )

    # meta configuration
    class Meta:
        model = Product
        fields = ['id', 'sku', 'name', 'description', 'price', 'is_active', 'created_at', 'stock', 'supplier_ids']

    # override create to also create stock and m2m
    def create(self, validated_data):
        # extract supplier IDs if provided
        suppliers = validated_data.pop('supplier_ids', [])
        # create product row
        product = Product.objects.create(**validated_data)
        # ensure stock row exists at zero if not provided elsewhere
        Stock.objects.create(product=product, quantity=0)
        # attach suppliers (if any)
        if suppliers:
            product.suppliers.set(suppliers)
        # return the created product
        return product


# define order item serializer used within order creation
class OrderItemCreateSerializer(serializers.Serializer):
    # product id required for each line
    product_id = serializers.IntegerField()
    # positive integer quantity required
    quantity = serializers.IntegerField(min_value=1)

    # convert ids to model instances and add price snapshot
    def validate(self, attrs):
        # fetch product or raise readable error
        try:
            product = Product.objects.get(id=attrs['product_id'], is_active=True)
        except Product.DoesNotExist:
            raise serializers.ValidationError({'product_id': 'Invalid or inactive product.'})
        # attach product instance for later phases
        attrs['product'] = product
        # attach current price snapshot
        attrs['unit_price'] = product.price
        # return enriched attrs
        return attrs


# define order serializer that handles atomic stock deduction
class OrderCreateSerializer(serializers.ModelSerializer):
    # array of order lines passed in request
    items = OrderItemCreateSerializer(many=True)

    # meta maps to Order
    class Meta:
        model = Order
        fields = ['id', 'customer_name', 'status', 'total_amount', 'created_at', 'items']
        read_only_fields = ['status', 'total_amount', 'created_at']

    # atomic create ensures consistent stock updates
    @transaction.atomic
    def create(self, validated_data):
        # pull out nested items
        items_data = validated_data.pop('items', [])
        # ensure at least one line provided
        if not items_data:
            raise serializers.ValidationError({'items': 'At least one item is required.'})

        # lock relevant stock rows for update to prevent race conditions
        # collect product ids first
        product_ids = [i['product'].id for i in items_data]
        # query and lock stock rows
        stocks = {s.product_id: s for s in Stock.objects.select_for_update().filter(product_id__in=product_ids)}

        # validate availability for each line
        for line in items_data:
            # get stock row for this product
            stock = stocks.get(line['product'].id)
            # if missing stock row, treat as zero
            if not stock:
                raise serializers.ValidationError({'items': f"No stock record for product {line['product'].id}."})
            # if not enough quantity, block order
            if stock.quantity < line['quantity']:
                raise serializers.ValidationError({'items': f"Insufficient stock for {line['product'].name}. Available: {stock.quantity}"})

        # create order header
        order = Order.objects.create(customer_name=validated_data['customer_name'], status='PLACED', total_amount=0)

        # running total accumulator
        total = 0
        # create each order item and deduct stock
        for line in items_data:
            # compute line total
            line_total = line['unit_price'] * line['quantity']
            # persist order line row
            OrderItem.objects.create(
                order=order,
                product=line['product'],
                quantity=line['quantity'],
                unit_price=line['unit_price'],
                line_total=line_total
            )
            # update running total
            total += line_total
            # deduct stock safely
            stock = stocks[line['product'].id]
            stock.quantity -= line['quantity']
            stock.save(update_fields=['quantity'])

        # write total to order header
        order.total_amount = total
        order.save(update_fields=['total_amount'])

        # return created order with items relation
        return order


# read serializer for orders (list/detail)
class OrderReadItemSerializer(serializers.ModelSerializer):
    # include product name for convenience
    product_name = serializers.CharField(source='product.name', read_only=True)

    class Meta:
        model = OrderItem
        fields = ['product', 'product_name', 'quantity', 'unit_price', 'line_total']


class OrderReadSerializer(serializers.ModelSerializer):
    # nest items for GET responses
    items = OrderReadItemSerializer(many=True, read_only=True)

    class Meta:
        model = Order
        fields = ['id', 'customer_name', 'status', 'total_amount', 'created_at', 'items']
