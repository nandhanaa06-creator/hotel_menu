from django import forms
from .models import MenuItem, Table

class MenuItemForm(forms.ModelForm):
    class Meta:
        model = MenuItem
        fields = ['name', 'description', 'price', 'category', 'food_type', 'image', 'is_available']
        widgets = {
            'name': forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'Dish Name'}),
            'description': forms.Textarea(attrs={'class': 'form-control', 'rows': 3, 'placeholder': 'Ingredients/Details'}),
            'price': forms.NumberInput(attrs={'class': 'form-control', 'placeholder': 'Price'}),
            'category': forms.Select(attrs={'class': 'form-select'}),
            'food_type': forms.Select(attrs={'class': 'form-select'}),
            'image': forms.URLInput(attrs={'class': 'form-control', 'placeholder': 'https://example.com/image.jpg'}),
            'is_available': forms.CheckboxInput(attrs={'class': 'form-check-input'}),
        }

class TableForm(forms.ModelForm):
    class Meta:
        model = Table
        fields = ['table_number', 'capacity']
        widgets = {
            'table_number': forms.NumberInput(attrs={'class': 'form-control', 'placeholder': 'Enter Table No.'}),
            'capacity': forms.NumberInput(attrs={'class': 'form-control', 'placeholder': 'Seats (e.g., 4)'}),
        }

from django import forms
from .models import Reservation

class ReservationForm(forms.ModelForm):
    class Meta:
        model = Reservation
        # Added 'seating_type' to the fields list
        fields = ['name', 'email', 'phone', 'date', 'time', 'guests', 'seating_type', 'message']
        
        widgets = {
            'date': forms.DateInput(attrs={'type': 'date', 'class': 'form-control'}),
            'time': forms.TimeInput(attrs={'type': 'time', 'class': 'form-control'}),
            'name': forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'Your Name'}),
            'email': forms.EmailInput(attrs={'class': 'form-control', 'placeholder': 'Email Address'}),
            'phone': forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'Phone Number'}),
            'guests': forms.NumberInput(attrs={'class': 'form-control', 'placeholder': 'Number of Guests'}),
            
            # NEW: Styling for the Seating Dropdown
            'seating_type': forms.Select(attrs={'class': 'form-select'}),
            
            'message': forms.Textarea(attrs={'class': 'form-control', 'rows': 3, 'placeholder': 'Special Requests (Optional)'}),
        }