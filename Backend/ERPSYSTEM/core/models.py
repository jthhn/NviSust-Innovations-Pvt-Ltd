# inventory/models.py

# import core Django model base classes
from django.db import models

# define Supplier entity
class Supplier(models.Model):
    # supplier's display name
    name = models.CharField(max_length=120)
    # optional email contact
    email = models.EmailField(blank=True, null=True)
    # optional phone contact
    phone = models.CharField(max_length=40, blank=True, null=True)
    # audit timestamp when created
    created_at = models.DateTimeField(auto_now_add=True)

    # human-readable representation in admin
    def __str__(self):
        return self.name


# define Product entity
class Product(models.Model):
    # external unique SKU used by ERP
    sku = models.CharField(max_length=64, unique=True)
    # product name/title
    name = models.CharField(max_length=180)
    # longer description text
    description = models.TextField(blank=True, null=True)
    # unit price at present
    price = models.DecimalField(max_digits=12, decimal_places=2, default=0)
    # whether product is available for sale
    is_active = models.BooleanField(default=True)
    # audit timestamp when created
    created_at = models.DateTimeField(auto_now_add=True)
    # many-to-many link to suppliers via implicit through table
    suppliers = models.ManyToManyField('Supplier', through='ProductSupplier', related_name='products')

    # human-readable representation
    def __str__(self):
        return f"{self.sku} - {self.name}"


# explicit through table for product↔supplier
class ProductSupplier(models.Model):
    # connected product
    product = models.ForeignKey(Product, on_delete=models.CASCADE)
    # connected supplier
    supplier = models.ForeignKey(Supplier, on_delete=models.CASCADE)

    # avoid duplicates
    class Meta:
        unique_together = ('product', 'supplier')


# single stock row per product (simple inventory)
class Stock(models.Model):
    # the product this stock belongs to (one-to-one semantics via unique)
    product = models.OneToOneField(Product, on_delete=models.CASCADE, related_name='stock')
    # available sellable quantity
    quantity = models.IntegerField(default=0)
    # last time the stock was replenished/edited
    replenished_at = models.DateTimeField(blank=True, null=True)

    # string display for debugging
    def __str__(self):
        return f"{self.product.sku} = {self.quantity}"


# order header
class Order(models.Model):
    # name of customer placing order
    customer_name = models.CharField(max_length=180)
    # order status lifecycle
    status = models.CharField(max_length=20, default='PLACED')
    # denormalized total for quick reads
    total_amount = models.DecimalField(max_digits=12, decimal_places=2, default=0)
    # audit when order created
    created_at = models.DateTimeField(auto_now_add=True)

    # representation text
    def __str__(self):
        return f"Order #{self.id} - {self.customer_name}"


# order line item
class OrderItem(models.Model):
    # backref to order header
    order = models.ForeignKey(Order, related_name='items', on_delete=models.CASCADE)
    # product being sold
    product = models.ForeignKey(Product, on_delete=models.PROTECT)
    # quantity of product in this line
    quantity = models.IntegerField()
    # captured price at time of order
    unit_price = models.DecimalField(max_digits=12, decimal_places=2)
    # line total = quantity * unit_price
    line_total = models.DecimalField(max_digits=12, decimal_places=2)

    # prevent duplicate product lines in same order
    class Meta:
        unique_together = ('order', 'product')
