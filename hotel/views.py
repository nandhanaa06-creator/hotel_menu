from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth import login, authenticate, logout
from django.contrib.auth.forms import UserCreationForm
from django.contrib.auth.decorators import user_passes_test
from django.contrib import messages
from .models import MenuItem, Category, Order, Table
from .forms import MenuItemForm, TableForm 

# =========================================
# 1. AUTHENTICATION VIEWS
# =========================================

def login_view(request):
    if request.method == 'POST':
        username = request.POST.get('username')
        password = request.POST.get('password')
        
        user = authenticate(request, username=username, password=password)
        
        if user is not None:
            login(request, user)
            if user.is_superuser:
                return redirect('admin_dashboard')
            else:
                return redirect('home')
        else:
            messages.error(request, "Invalid username or password.")
    
    return render(request, 'registration/login.html')

def logout_view(request):
    logout(request)
    return redirect('home')

def signup_view(request):
    # Optional: Kept in case you need it later
    if request.method == 'POST':
        form = UserCreationForm(request.POST)
        if form.is_valid():
            user = form.save()
            login(request, user)
            return redirect('home')
    else:
        form = UserCreationForm()
    return render(request, 'registration/signup.html', {'form': form})


# =========================================
# 2. MANAGER DASHBOARD (ADMIN)
# =========================================

def is_admin(user):
    return user.is_superuser

from django.db.models import Sum # <--- Import this at the very top

# ... inside admin_dashboard function ...
@user_passes_test(is_admin)
def admin_dashboard(request):
    # 1. Fetch Data
    menu_items = MenuItem.objects.all().order_by('-id')
    pending_orders = Order.objects.filter(status='Pending').order_by('-id')
    
    # 2. NEW: ANALYTICS CALCULATIONS
    # Calculate Total Revenue (Only from 'Completed' orders)
    total_revenue = Order.objects.filter(status='Completed').aggregate(Sum('total_price'))['total_price__sum'] or 0
    
    # Count stats for the chart
    total_completed = Order.objects.filter(status='Completed').count()
    total_pending = pending_orders.count()
    
    # 3. Forms
    menu_form = MenuItemForm()
    if request.method == 'POST':
        if 'add_dish' in request.POST:
            menu_form = MenuItemForm(request.POST, request.FILES)
            if menu_form.is_valid():
                menu_form.save()
                return redirect('admin_dashboard')

    context = {
        'items': menu_items,
        'menu_form': menu_form,
        'pending_orders': pending_orders,
        
        # Pass data to template
        'total_revenue': total_revenue,
        'total_completed': total_completed,
        'total_pending': total_pending,
    }
    return render(request, 'admin_dashboard.html', context)

@user_passes_test(is_admin)
def delete_item(request, item_id):
    item = get_object_or_404(MenuItem, id=item_id)
    item.delete()
    return redirect('admin_dashboard')

@user_passes_test(is_admin)
def complete_order(request, order_id):
    # Mark order as completed and remove from dashboard list
    order = get_object_or_404(Order, id=order_id)
    order.status = 'Completed'
    order.save()
    return redirect('admin_dashboard')


# =========================================
# 3. CUSTOMER BROWSING & CART
# =========================================

def home(request):
    # Check for active order cookie to show alert banner
    active_order_id = request.COOKIES.get('active_order_id')
    return render(request, 'home.html', {'active_order_id': active_order_id})

def about(request):
    return render(request, 'about.html')

def contact(request):
    return render(request, 'contact.html')

def diet_selection(request):
    return render(request, 'diet_selection.html')

def menu(request):
    filter_type = request.GET.get('filter') # Get 'Veg', 'Non-Veg'
    categories = Category.objects.all()
    all_items = MenuItem.objects.filter(is_available=True)
    
    # Backend filtering (Hybrid approach with JS)
    if filter_type and filter_type in ['Veg', 'Non-Veg']:
        all_items = all_items.filter(food_type=filter_type)
        
    context = {
        'categories': categories,
        'all_items': all_items,
        'current_filter': filter_type
    }
    return render(request, 'menu.html', context)

def add_to_cart(request, item_id):
    cart = request.session.get('cart', [])
    cart.append(item_id)
    request.session['cart'] = cart
    # Redirect straight to cart so user sees it added
    return redirect('cart_view')

def cart_view(request):
    cart_ids = request.session.get('cart', [])
    cart_items = MenuItem.objects.filter(id__in=cart_ids)
    total_price = sum(item.price for item in cart_items)
    
    return render(request, 'cart.html', {
        'cart_items': cart_items, 
        'total_price': total_price
    })


# =========================================
# 4. ORDERING, PAYMENT & TRACKING FLOW
# =========================================

def place_order(request):
    if request.method == 'POST':
        name = request.POST.get('name')
        table_num = request.POST.get('table')
        
        cart_ids = request.session.get('cart', [])
        cart_items = MenuItem.objects.filter(id__in=cart_ids)
        
        if not cart_items:
            return redirect('menu')

        total = sum(item.price for item in cart_items)
        
        # Create Order (Pending)
        new_order = Order.objects.create(
            customer_name=name,
            table_number=table_num,
            total_price=total,
            status='Pending'
        )
        new_order.items.set(cart_items)
        new_order.save()
        
        # Clear Cart
        request.session['cart'] = []
        
        # Redirect to Fake Payment Gateway
        return redirect('payment', order_id=new_order.id)
        
    return redirect('cart_view')

def payment_gateway(request, order_id):
    order = get_object_or_404(Order, id=order_id)
    return render(request, 'payment.html', {'order': order})

def payment_success(request, order_id):
    order = get_object_or_404(Order, id=order_id)
    
    # --- CRITICAL FIX: Ensure Session Saves ---
    request.session['last_order_id'] = order.id
    request.session.modified = True 
    # ------------------------------------------
    
    response = render(request, 'order_success.html', {'order': order})
    
    # Also set a cookie for long-term memory (4 hours)
    response.set_cookie('active_order_id', order.id, max_age=14400)
    
    return response

def track_order(request, order_id):
    order = get_object_or_404(Order, id=order_id)
    return render(request, 'order_status.html', {'order': order})

# Optional: If you use the simulated QR links
def qr_scan(request, table_num):
    request.session['table_number'] = table_num
    return redirect('menu')

# Kitchen Display System (KDS) View
@user_passes_test(is_admin)
def kitchen_view(request):
    # Fetch pending orders, oldest first (First In, First Out)
    pending_orders = Order.objects.filter(status='Pending').order_by('created_at')
    
    return render(request, 'kitchen.html', {'pending_orders': pending_orders})

# ... existing imports ...

@user_passes_test(is_admin)
def reset_system(request):
    # This deletes ALL orders in the database
    # It effectively resets Revenue and Kitchen tickets to 0
    Order.objects.all().delete()
    return redirect('admin_dashboard')