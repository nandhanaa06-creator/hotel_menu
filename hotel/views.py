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
from django.shortcuts import render, redirect
from django.contrib.auth.decorators import user_passes_test
from django.db.models import Sum
# ⚠️ IMPORT RESERVATION HERE
from .models import MenuItem, Order, Reservation 
from .forms import MenuItemForm

# Check if user is admin
def is_admin(user):
    return user.is_superuser

@user_passes_test(is_admin)
def admin_dashboard(request):
    # 1. Fetch Basic Data
    menu_items = MenuItem.objects.all().order_by('-id')
    pending_orders = Order.objects.filter(status='Pending').order_by('-id')
    
    # 2. NEW: FETCH RESERVATIONS (Fixes the missing table!)
    reservations = Reservation.objects.all().order_by('-date', '-time')

    # 3. ANALYTICS CALCULATIONS
    # Get Completed Orders QuerySet (needed for counts and revenue)
    completed_orders = Order.objects.filter(status='Completed')
    
    # Calculate Total Revenue (Only from 'Completed' orders)
    total_revenue = completed_orders.aggregate(Sum('total_price'))['total_price__sum'] or 0
    
    # Count stats for the chart
    total_completed = completed_orders.count()
    total_pending = pending_orders.count()
    
    # 4. Handle "Add Menu Item" Form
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
        'completed_orders': completed_orders, # Pass this so {{ completed_orders.count }} works in HTML
        
        # Pass Reservation data to template
        'reservations': reservations, 
        
        # Pass Analytics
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

from django.shortcuts import render
from .models import MenuItem, Category
from django.db.models import Count  # <--- Make sure to import Count

def menu(request):
    filter_type = request.GET.get('filter') # Get 'Veg', 'Non-Veg'
    categories = Category.objects.all()
    all_items = MenuItem.objects.filter(is_available=True)

    # --- 1. BESTSELLER LOGIC (New) ---
    # Count how many orders have this item, sort by highest, pick top 3
    top_items = MenuItem.objects.annotate(
        num_orders=Count('order')
    ).order_by('-num_orders')[:3]
    
    # Create a simple list of IDs (e.g., [1, 5, 12]) to check easily in HTML
    bestseller_ids = [item.id for item in top_items]

    # --- 2. FILTER LOGIC (Existing) ---
    if filter_type and filter_type in ['Veg', 'Non-Veg']:
        all_items = all_items.filter(food_type=filter_type)
        
    context = {
        'categories': categories,
        'all_items': all_items,
        'current_filter': filter_type,
        'bestseller_ids': bestseller_ids, # <--- Pass this to template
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

from decimal import Decimal # <--- Ensure this is imported at the top

def place_order(request):
    if request.method == 'POST':
        name = request.POST.get('name')
        order_type = request.POST.get('order_type')
        
        # 1. Table Number Logic
        if order_type == 'Takeaway':
            table_num = 'Parcel'
        else:
            table_num = request.POST.get('table')

        cart_ids = request.session.get('cart', [])
        cart_items = MenuItem.objects.filter(id__in=cart_ids)
        
        if not cart_items:
            return redirect('menu')

        # 2. Calculate Base Total
        base_total = sum(item.price for item in cart_items)
        final_total = Decimal(base_total)

        # 3. Add FLAT ₹10 Packaging Charge if Takeaway
        if order_type == 'Takeaway':
            final_total += Decimal('10.00') # <--- Adds exactly ₹10

        # 4. Create Order
        new_order = Order.objects.create(
            customer_name=name,
            table_number=table_num,
            total_price=final_total,
            status='Pending',
            order_type=order_type
        )
        new_order.items.set(cart_items)
        new_order.save()
        
        request.session['cart'] = []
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

from django.http import HttpResponse
from django.template.loader import get_template
from django.utils import timezone
from xhtml2pdf import pisa
from django.db.models import Sum
# ... existing imports ...
# --- PDF REPORT GENERATION ---
# --- SPECIFIC PDF REPORT GENERATION ---
@user_passes_test(is_admin)
def download_specific_report(request, report_type):
    # Base Query: Only 'Completed' orders
    completed_orders = Order.objects.filter(status='Completed').order_by('-created_at')
    
    # Initialize variables
    orders = []
    revenue = 0
    title = ""
    filename = "report.pdf"
    today = timezone.now().date()

    # FILTER LOGIC
    if report_type == 'today':
        orders = completed_orders.filter(created_at__date=today)
        revenue = orders.aggregate(Sum('total_price'))['total_price__sum'] or 0
        title = "Today's Revenue Report"
        filename = f"revenue_today_{today}.pdf"

    elif report_type == 'month':
        current_month = timezone.now().month
        current_year = timezone.now().year
        orders = completed_orders.filter(created_at__month=current_month, created_at__year=current_year)
        revenue = orders.aggregate(Sum('total_price'))['total_price__sum'] or 0
        title = f"Monthly Revenue ({timezone.now().strftime('%B %Y')})"
        filename = f"revenue_month_{current_month}_{current_year}.pdf"

    elif report_type == 'total':
        orders = completed_orders
        revenue = orders.aggregate(Sum('total_price'))['total_price__sum'] or 0
        title = "Total Lifetime Revenue Report"
        filename = "revenue_total_lifetime.pdf"

    # DATA FOR TEMPLATE
    context = {
        'report_title': title,
        'generated_date': today,
        'revenue_amount': revenue,
        'orders': orders,
        'order_count': orders.count()
    }

    # GENERATE PDF
    template_path = 'revenue_report.html'
    response = HttpResponse(content_type='application/pdf')
    response['Content-Disposition'] = f'attachment; filename="{filename}"'
    
    template = get_template(template_path)
    html = template.render(context)
    pisa_status = pisa.CreatePDF(html, dest=response)
    
    if pisa_status.err:
        return HttpResponse('PDF Error')
    return response

from .forms import ReservationForm # <--- Import this at the top
from django.contrib import messages
from .models import Reservation # <--- Import messages for success alerts

# ... existing views ...

# ... imports ...

def book_table(request):
    if request.method == 'POST':
        form = ReservationForm(request.POST)
        if form.is_valid():
            reservation = form.save() # Save and capture the object
            
            # REDIRECT to the success page with the ID
            return redirect('booking_success', reservation_id=reservation.id)
    else:
        form = ReservationForm()

    return render(request, 'book_table.html', {'form': form})

# NEW VIEW FOR CONFIRMATION
def booking_success(request, reservation_id):
    reservation = Reservation.objects.get(id=reservation_id)
    return render(request, 'booking_success.html', {'reservation': reservation})

def accept_reservation(request, reservation_id):
    if request.user.is_superuser:
        reservation = get_object_or_404(Reservation, id=reservation_id)
        reservation.status = 'Confirmed'
        reservation.save()
        messages.success(request, f"Reservation for {reservation.name} has been confirmed!")
    return redirect('admin_dashboard')