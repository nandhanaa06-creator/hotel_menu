from django.urls import path
from . import views

urlpatterns = [
    # --- 1. Authentication ---
    path('login/', views.login_view, name='login'),
    path('logout/', views.logout_view, name='logout'),
    path('signup/', views.signup_view, name='signup'),

    # --- 2. Customer Pages ---
    path('', views.home, name='home'),
    path('about/', views.about, name='about'),
    path('contact/', views.contact, name='contact'),
    
    # --- 3. Menu & Diet Selection ---
    path('select-diet/', views.diet_selection, name='diet_selection'),
    path('menu/', views.menu, name='menu'),
    
    # --- 4. Cart & Ordering ---
    path('add-to-cart/<int:item_id>/', views.add_to_cart, name='add_to_cart'),
    path('cart/', views.cart_view, name='cart_view'),
    path('place-order/', views.place_order, name='place_order'),
    
    # --- 5. Payment & Tracking (NEW) ---
    path('payment/<int:order_id>/', views.payment_gateway, name='payment'),
    path('payment-success/<int:order_id>/', views.payment_success, name='payment_success'),
    path('track-order/<int:order_id>/', views.track_order, name='track_order'),

    # --- 6. Manager Dashboard ---
    path('dashboard/', views.admin_dashboard, name='admin_dashboard'),
    path('delete-item/<int:item_id>/', views.delete_item, name='delete_item'),
    path('complete-order/<int:order_id>/', views.complete_order, name='complete_order'),
    
    # --- 7. QR Code Logic (Optional) ---
    path('qr/<int:table_num>/', views.qr_scan, name='qr_scan'),
    path('kitchen/', views.kitchen_view, name='kitchen_view'),  
    path('reset-system/', views.reset_system, name='reset_system'),
    path('download-report/<str:report_type>/', views.download_specific_report, name='download_specific_report'),
    path('book-table/', views.book_table, name='book_table'),
    path('booking-confirmed/<int:reservation_id>/', views.booking_success, name='booking_success'),
    path('accept-reservation/<int:reservation_id>/', views.accept_reservation, name='accept_reservation'),

 ]