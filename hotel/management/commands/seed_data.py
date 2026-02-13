from django.core.management.base import BaseCommand
from hotel.models import Category, MenuItem, Table


class Command(BaseCommand):
    help = 'Seeds the database with initial data for Crave Restaurant'

    def handle(self, *args, **options):
        self.stdout.write(self.style.WARNING('Clearing existing data...'))
        
        # Clear existing data
        MenuItem.objects.all().delete()
        Category.objects.all().delete()
        Table.objects.all().delete()
        
        self.stdout.write(self.style.SUCCESS('✓ Cleared old data'))
        
        # Create Categories
        self.stdout.write(self.style.WARNING('\nCreating categories...'))
        categories = {
            'Starters': Category.objects.create(
                name='Starters',
                description='Delicious appetizers to start your meal'
            ),
            'Main Course': Category.objects.create(
                name='Main Course',
                description='Hearty main dishes from around the world'
            ),
            'Desserts': Category.objects.create(
                name='Desserts',
                description='Sweet treats to end your meal'
            ),
            'Drinks': Category.objects.create(
                name='Drinks',
                description='Refreshing beverages'
            ),
            'Specials': Category.objects.create(
                name='Specials',
                description='Chef\'s special creations'
            ),
        }
        self.stdout.write(self.style.SUCCESS(f'✓ Created {len(categories)} categories'))
        
        # Create Menu Items
        self.stdout.write(self.style.WARNING('\nCreating menu items...'))
        
        menu_items = [
            # Starters
            {
                'name': 'Paneer Tikka',
                'description': 'Cottage cheese marinated in spices and grilled to perfection',
                'price': 250.00,
                'category': categories['Starters'],
                'food_type': 'Veg',
                'image': 'https://images.unsplash.com/photo-1567188040759-fb8a883dc6d8?w=400&h=300&fit=crop',
            },
            {
                'name': 'Chicken Wings',
                'description': 'Crispy chicken wings tossed in spicy sauce',
                'price': 320.00,
                'category': categories['Starters'],
                'food_type': 'Non-Veg',
                'image': 'https://images.unsplash.com/photo-1608039829572-78524f79c4c7?w=400&h=300&fit=crop',
            },
            {
                'name': 'Spring Rolls',
                'description': 'Crispy vegetable rolls served with sweet chili sauce',
                'price': 180.00,
                'category': categories['Starters'],
                'food_type': 'Veg',
                'image': 'https://images.unsplash.com/photo-1529006557810-274b9b2fc783?w=400&h=300&fit=crop',
            },
            {
                'name': 'Garlic Bread',
                'description': 'Toasted bread with garlic butter and herbs',
                'price': 150.00,
                'category': categories['Starters'],
                'food_type': 'Veg',
                'image': 'https://images.unsplash.com/photo-1573140401552-3fab0b24f2b4?w=400&h=300&fit=crop',
            },
            
            # Main Course
            {
                'name': 'Butter Chicken',
                'description': 'Tender chicken in rich tomato and butter gravy',
                'price': 450.00,
                'category': categories['Main Course'],
                'food_type': 'Non-Veg',
                'image': 'https://images.unsplash.com/photo-1603894584373-5ac82b2ae398?w=400&h=300&fit=crop',
            },
            {
                'name': 'Paneer Butter Masala',
                'description': 'Cottage cheese cubes in creamy tomato gravy',
                'price': 380.00,
                'category': categories['Main Course'],
                'food_type': 'Veg',
                'image': 'https://images.unsplash.com/photo-1631452180519-c014fe946bc7?w=400&h=300&fit=crop',
            },
            {
                'name': 'Chicken Biryani',
                'description': 'Aromatic basmati rice with spiced chicken',
                'price': 420.00,
                'category': categories['Main Course'],
                'food_type': 'Non-Veg',
                'image': 'https://images.unsplash.com/photo-1563379091339-03b21ab4a4f8?w=400&h=300&fit=crop',
            },
            {
                'name': 'Veg Biryani',
                'description': 'Fragrant rice with mixed vegetables and spices',
                'price': 350.00,
                'category': categories['Main Course'],
                'food_type': 'Veg',
                'image': 'https://images.unsplash.com/photo-1642821373181-696a54913e93?w=400&h=300&fit=crop',
            },
            {
                'name': 'Pasta Alfredo',
                'description': 'Creamy white sauce pasta with herbs',
                'price': 340.00,
                'category': categories['Main Course'],
                'food_type': 'Veg',
                'image': 'https://images.unsplash.com/photo-1621996346565-e3dbc646d9a9?w=400&h=300&fit=crop',
            },
            {
                'name': 'Grilled Fish',
                'description': 'Fresh fish grilled with lemon and herbs',
                'price': 520.00,
                'category': categories['Main Course'],
                'food_type': 'Non-Veg',
                'image': 'https://images.unsplash.com/photo-1580959375944-0b7b5e5d6e2e?w=400&h=300&fit=crop',
            },
            {
                'name': 'Dal Makhani',
                'description': 'Slow-cooked black lentils in creamy gravy',
                'price': 280.00,
                'category': categories['Main Course'],
                'food_type': 'Veg',
                'image': 'https://images.unsplash.com/photo-1546833999-b9f581a1996d?w=400&h=300&fit=crop',
            },
            {
                'name': 'Mutton Rogan Josh',
                'description': 'Tender mutton in aromatic Kashmiri gravy',
                'price': 550.00,
                'category': categories['Main Course'],
                'food_type': 'Non-Veg',
                'image': 'https://images.unsplash.com/photo-1585937421612-70a008356fbe?w=400&h=300&fit=crop',
            },
            
            # Desserts
            {
                'name': 'Gulab Jamun',
                'description': 'Soft milk dumplings in sweet syrup',
                'price': 120.00,
                'category': categories['Desserts'],
                'food_type': 'Veg',
                'image': 'https://images.unsplash.com/photo-1589217157232-464b505b197f?w=400&h=300&fit=crop',
            },
            {
                'name': 'Chocolate Lava Cake',
                'description': 'Warm chocolate cake with molten center',
                'price': 180.00,
                'category': categories['Desserts'],
                'food_type': 'Veg',
                'image': 'https://images.unsplash.com/photo-1624353365286-3f8d62daad51?w=400&h=300&fit=crop',
            },
            {
                'name': 'Ice Cream Sundae',
                'description': 'Vanilla ice cream with chocolate sauce and nuts',
                'price': 150.00,
                'category': categories['Desserts'],
                'food_type': 'Veg',
                'image': 'https://images.unsplash.com/photo-1563805042-7684c019e1cb?w=400&h=300&fit=crop',
            },
            {
                'name': 'Tiramisu',
                'description': 'Classic Italian coffee-flavored dessert',
                'price': 220.00,
                'category': categories['Desserts'],
                'food_type': 'Veg',
                'image': 'https://images.unsplash.com/photo-1571877227200-a0d98ea607e9?w=400&h=300&fit=crop',
            },
            
            # Drinks
            {
                'name': 'Mango Lassi',
                'description': 'Refreshing yogurt drink with mango',
                'price': 100.00,
                'category': categories['Drinks'],
                'food_type': 'Veg',
                'image': 'https://images.unsplash.com/photo-1623065422902-30a2d299bbe4?w=400&h=300&fit=crop',
            },
            {
                'name': 'Cold Coffee',
                'description': 'Chilled coffee with ice cream',
                'price': 120.00,
                'category': categories['Drinks'],
                'food_type': 'Veg',
                'image': 'https://images.unsplash.com/photo-1517487881594-2787fef5ebf7?w=400&h=300&fit=crop',
            },
            {
                'name': 'Fresh Lime Soda',
                'description': 'Fizzy lime drink with mint',
                'price': 80.00,
                'category': categories['Drinks'],
                'food_type': 'Veg',
                'image': 'https://images.unsplash.com/photo-1556679343-c7306c1976bc?w=400&h=300&fit=crop',
            },
            {
                'name': 'Masala Chai',
                'description': 'Traditional Indian spiced tea',
                'price': 60.00,
                'category': categories['Drinks'],
                'food_type': 'Veg',
                'image': 'https://images.unsplash.com/photo-1597318112874-f1a5950c8c43?w=400&h=300&fit=crop',
            },
            
            # Specials
            {
                'name': "Chef's Special Thali",
                'description': 'Complete meal with variety of dishes',
                'price': 650.00,
                'category': categories['Specials'],
                'food_type': 'Veg',
                'image': 'https://images.unsplash.com/photo-1585937421612-70a008356fbe?w=400&h=300&fit=crop',
            },
        ]
        
        for item_data in menu_items:
            MenuItem.objects.create(**item_data)
        
        self.stdout.write(self.style.SUCCESS(f'✓ Created {len(menu_items)} menu items'))
        
        # Create Tables
        self.stdout.write(self.style.WARNING('\nCreating tables...'))
        
        table_capacities = [2, 4, 4, 6, 6, 8, 10, 12]
        
        for i, capacity in enumerate(table_capacities, start=1):
            Table.objects.create(
                table_number=i,
                capacity=capacity,
                is_occupied=False
            )
        
        self.stdout.write(self.style.SUCCESS(f'✓ Created {len(table_capacities)} tables'))
        
        # Summary
        self.stdout.write(self.style.SUCCESS('\n' + '='*50))
        self.stdout.write(self.style.SUCCESS('DATABASE SEEDED SUCCESSFULLY!'))
        self.stdout.write(self.style.SUCCESS('='*50))
        self.stdout.write(f'Categories: {Category.objects.count()}')
        self.stdout.write(f'Menu Items: {MenuItem.objects.count()}')
        self.stdout.write(f'Tables: {Table.objects.count()}')
        self.stdout.write(self.style.SUCCESS('='*50))
        self.stdout.write(self.style.WARNING('\nYou can now run: python manage.py runserver'))
