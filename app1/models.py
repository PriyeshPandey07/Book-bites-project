from django.db import models
import uuid
from django.utils.timezone import now
# Create your models here.
class clientuser(models.Model):
    name=models.CharField(max_length=30)
    email=models.EmailField()
    phone=models.CharField(max_length=10)
    password=models.CharField(max_length=16)
    
    def __str__(self):
        return self.name

class Book(models.Model):
    title = models.CharField(max_length=255)
    authar=models.CharField(max_length=100)
    p_img=models.ImageField(upload_to='book_img/')
    price = models.DecimalField(max_digits=10, decimal_places=2)
    date=models.DateTimeField(auto_now_add=True)
    def __str__(self):
        return self.title

class Cart(models.Model):
    user = models.ForeignKey(clientuser, on_delete=models.CASCADE)  # User who owns the cart
    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"Cart of {self.user.name}"
    
class CartItem(models.Model):
    cart = models.ForeignKey(Cart, related_name='items', on_delete=models.CASCADE)  # Cart that the item belongs to
    book = models.ForeignKey(Book, on_delete=models.CASCADE)  # Book being added to the cart
    quantity = models.PositiveIntegerField(default=1)  # Quantity of the book

    def __str__(self):
        return f"{self.book.title} - {self.quantity}"
    
    def total_price(self):
        return self.book.price * self.quantity
    
class Payment(models.Model):
    transaction_id = models.UUIDField(default=uuid.uuid4, unique=True, editable=False)
    user = models.ForeignKey("clientuser", on_delete=models.CASCADE)
    amount = models.DecimalField(max_digits=10, decimal_places=2)
    status = models.CharField(max_length=20, choices=[("SUCCESS", "Success"), ("FAILED", "Failed")], default="SUCCESS")
    date = models.DateTimeField(default=now)

    def __str__(self):
        return f"Transaction {self.transaction_id} - {self.status}"
    
class Order(models.Model):
    PAYMENT_CHOICES = [
        ('online', 'Online Payment'),
        ('cod', 'Cash on Delivery'),
    ]

    user = models.ForeignKey(clientuser, on_delete=models.CASCADE)
    total_price = models.DecimalField(max_digits=10, decimal_places=2)
    payment_method = models.CharField(max_length=10, choices=PAYMENT_CHOICES)
    transaction_id = models.CharField(max_length=100, unique=True, blank=True, null=True)
    status = models.CharField(max_length=20, default="Pending")
    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"Order {self.id} - {self.user.name}"
    

