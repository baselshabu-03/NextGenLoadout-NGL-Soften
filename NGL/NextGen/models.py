from django.db import models
from datetime import datetime

# Create your models here.

class CreateAccount(models.Model):
    username = models.CharField(max_length=100)
    password = models.CharField(max_length=100)
    email = models.EmailField()

class SignIn(models.Model):
    username = models.CharField(max_length=100)
    password = models.CharField(max_length=100)

class ProductList(models.Model):
    product_id = models.CharField(max_length=200 ,primary_key=True)
    name = models.CharField(max_length=200)
    stock = models.IntegerField()
    price = models.IntegerField()
    image = models.FileField()
    action = models.CharField(max_length=100) #Done
    category = models.CharField(max_length=100)  # For example: Laptop, Mobile, etc.
    brand = models.CharField(max_length=100)      # For example: Dell, HP, Asus

    @property
    def action(self):
        return "Out of Stock" if self.stock == 0 else "Available"

class Cart(models.Model):
    username=models.ForeignKey(CreateAccount,on_delete=models.CASCADE)
    product=models.ForeignKey(ProductList,on_delete=models.CASCADE)
    quantity=models.IntegerField(default=1) # Done

    @property
    def total_price(self):
        return self.product.price * self.quantity

class ContactUs(models.Model):
    first_name = models.CharField(max_length=100)
    last_name = models.CharField(max_length=100)
    email = models.EmailField()
    message = models.TextField()

class PasswordReset(models.Model):
    username=models.ForeignKey(CreateAccount,on_delete=models.CASCADE)
    token=models.CharField(max_length=4) # Done

class Address(models.Model):
    user = models.ForeignKey(CreateAccount, on_delete=models.CASCADE)
    fullname=models.CharField(max_length=100) 
    address=models.CharField(max_length=200) 
    city=models.CharField(max_length=100) 
    state=models.CharField(max_length=100) 
    country=models.CharField(max_length=100) 
    zip_code=models.CharField(max_length=20) 
    mobile=models.IntegerField() # Done

class UserProfile(models.Model):
    GENDER_CHOICES = [
        ('M', 'Male'),
        ('F', 'Female'),
        ('O', 'Other'),
    ]

    full_name = models.CharField(max_length=255, null=True, blank=True)
    dob = models.DateField(verbose_name="Date of Birth", null=True, blank=True)
    gender = models.CharField(max_length=1, choices=GENDER_CHOICES, null=True, blank=True)
    mobile = models.CharField(max_length=15, null=True, blank=True)
    profile_photo = models.FileField()
    email = models.ForeignKey(CreateAccount, on_delete=models.CASCADE, null=True, blank=True)

    def __str__(self):
        return self.full_name if self.full_name else self.user.email if self.user else "Unnamed User"

class SavedProducts(models.Model):
    user = models.ForeignKey(CreateAccount, on_delete=models.CASCADE)
    product = models.ForeignKey(ProductList, on_delete=models.CASCADE)
    saved_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        unique_together = ('user', 'product') # Ensures a user can't save the same product multiple times

    def __str__(self):
        return f"{self.user.username} saved {self.product.name}"

class OrderList(models.Model):
    STATUS_CHOICES = [
        ('Processing', 'Processing'),
        ('Shipped', 'Shipped'),
        ('Out for Delivery', 'Out for Delivery'),
        ('Delivered', 'Delivered'),
        ('Cancelled', 'Cancelled'),
        ('Cancellation Requested', 'Cancellation Requested'),
    ]

    id = models.CharField(unique=True, primary_key=True, max_length=100)
    customer = models.ForeignKey(CreateAccount, on_delete=models.CASCADE)
    product = models.ForeignKey(ProductList, on_delete=models.CASCADE)
    quantity = models.PositiveIntegerField(default=1)
    address = models.ForeignKey(Address, on_delete=models.CASCADE)
    mode_of_payment = models.CharField(max_length=50)
    amount = models.DecimalField(max_digits=10, decimal_places=2)
    status = models.CharField(max_length=50, choices=STATUS_CHOICES, default='Processing')
    order_date = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"{self.customer} - {self.product} ({self.status})"