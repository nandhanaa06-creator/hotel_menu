from django.db import models

class Category(models.Model):
    name = models.CharField(max_length=100)
    description = models.TextField(blank=True)

    def __str__(self):
        return self.name

class MenuItem(models.Model):
    VEG = 'Veg'
    NON_VEG = 'Non-Veg'
    TYPE_CHOICES = [
        (VEG, 'Vegetarian'),
        (NON_VEG, 'Non-Vegetarian'),
    ]

    name = models.CharField(max_length=100)
    description = models.TextField()
    price = models.DecimalField(max_digits=6, decimal_places=2)
    category = models.ForeignKey(Category, on_delete=models.CASCADE)
    food_type = models.CharField(max_length=10, choices=TYPE_CHOICES, default=VEG)
    image = models.URLField(max_length=500, blank=True, null=True)
    is_available = models.BooleanField(default=True)

    def __str__(self):
        return self.name
    
from django.db import models
from django.utils import timezone

# Make sure MenuItem is defined above this or imported
# class MenuItem(models.Model): ...

class Order(models.Model):
    # --- CHOICES ---
    STATUS_CHOICES = [
        ('Pending', 'Pending'),
        ('Cooking', 'Cooking'),
        ('Served', 'Served'),
        ('Completed', 'Completed'), # Required for Revenue Reports
    ]

    ORDER_TYPE_CHOICES = [
        ('Dine-In', 'Dine-In'),
        ('Takeaway', 'Takeaway'), # New Option
    ]

    # --- FIELDS ---
    customer_name = models.CharField(max_length=100)
    
    # Updated: CharField allows writing "Parcel" instead of just numbers
    table_number = models.CharField(max_length=50, blank=True, null=True)
    
    items = models.ManyToManyField('MenuItem') 
    total_price = models.DecimalField(max_digits=10, decimal_places=2, default=0)
    
    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default='Pending')
    
    # New Field: Stores "Dine-In" or "Takeaway"
    order_type = models.CharField(max_length=20, choices=ORDER_TYPE_CHOICES, default='Dine-In')
    
    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        if self.order_type == 'Takeaway':
            return f"Parcel Order #{self.id} - {self.status}"
        return f"Table {self.table_number} - {self.status}"
    
class Table(models.Model):
    table_number = models.IntegerField(unique=True)
    capacity = models.IntegerField(default=4)
    is_occupied = models.BooleanField(default=False)

    def __str__(self):
        return f"Table {self.table_number}"
    
class Reservation(models.Model):
    name = models.CharField(max_length=100)
    email = models.EmailField()
    phone = models.CharField(max_length=15)
    date = models.DateField()
    time = models.TimeField()
    guests = models.IntegerField()
    message = models.TextField(blank=True, null=True)
    created_at = models.DateTimeField(auto_now_add=True)
    SEATING_CHOICES = [
        ('Any', 'Any Preference'),
        ('Window', 'Window View'),
        ('Private', 'Private Corner'),
        ('Center', 'Center Table'),
        ('Outdoor', 'Outdoor/Patio'),
    ]
    
    # NEW FIELD
    seating_type = models.CharField(max_length=20, choices=SEATING_CHOICES, default='Any')
    STATUS_CHOICES = [
        ('Pending', 'Pending'),
        ('Confirmed', 'Confirmed'),
    ]
    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default='Pending')

    def __str__(self):
        return f"{self.name} - {self.date} at {self.time}"