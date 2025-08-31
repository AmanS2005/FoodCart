from django.core.management.base import BaseCommand
from food_ordering.models import Order, User

class Command(BaseCommand):
    help = 'Clean up orders that reference non-existent users'

    def handle(self, *args, **options):
        try:
            self.stdout.write('Starting cleanup of orphaned orders...')
            
            # Get all orders
            all_orders = Order.objects.all()
            total_orders = all_orders.count()
            self.stdout.write(f'Total orders found: {total_orders}')
            
            orphaned_orders = []
            valid_orders = []
            
            for order in all_orders:
                try:
                    # Test if user reference is valid
                    if order.user:
                        valid_orders.append(order)
                    else:
                        orphaned_orders.append(order)
                except Exception as e:
                    self.stdout.write(
                        self.style.WARNING(f'Order {order.id} has invalid user reference: {str(e)}')
                    )
                    orphaned_orders.append(order)
            
            self.stdout.write(f'Valid orders: {len(valid_orders)}')
            self.stdout.write(f'Orphaned orders: {len(orphaned_orders)}')
            
            if orphaned_orders:
                self.stdout.write(
                    self.style.WARNING('Found orphaned orders. These will be deleted.')
                )
                
                for order in orphaned_orders:
                    self.stdout.write(f'Deleting order {order.id} (Order #{order.order_number})')
                    order.delete()
                
                self.stdout.write(
                    self.style.SUCCESS(f'Successfully deleted {len(orphaned_orders)} orphaned orders')
                )
            else:
                self.stdout.write(
                    self.style.SUCCESS('No orphaned orders found. Database is clean.')
                )
                
        except Exception as e:
            self.stdout.write(
                self.style.ERROR(f'Error during cleanup: {str(e)}')
            ) 