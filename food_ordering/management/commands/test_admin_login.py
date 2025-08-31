from django.core.management.base import BaseCommand
from food_ordering.models import User

class Command(BaseCommand):
    help = 'Test admin login functionality'

    def handle(self, *args, **options):
        try:
            # Check if admin user exists
            try:
                admin_user = User.objects.get(email='admin@foodordering.com')
                self.stdout.write(
                    self.style.SUCCESS(f'Admin user found: {admin_user.email}')
                )
                self.stdout.write(f'Username: {admin_user.username}')
                self.stdout.write(f'Password: adminpass123')
                self.stdout.write(f'Is Admin: {admin_user.is_admin}')
                self.stdout.write(f'Is Active: {admin_user.is_active}')
                self.stdout.write(f'User ID: {admin_user.id}')
            except User.DoesNotExist:
                self.stdout.write(
                    self.style.ERROR('Admin user not found')
                )
                return

            # Check if test user exists
            try:
                test_user = User.objects.get(email='test@example.com')
                self.stdout.write(
                    self.style.SUCCESS(f'Test user found: {test_user.email}')
                )
                self.stdout.write(f'Username: {test_user.username}')
                self.stdout.write(f'Password: testpass123')
                self.stdout.write(f'Is Admin: {test_user.is_admin}')
                self.stdout.write(f'Is Active: {test_user.is_active}')
                self.stdout.write(f'User ID: {test_user.id}')
            except User.DoesNotExist:
                self.stdout.write(
                    self.style.WARNING('Test user not found')
                )

            # Count total users
            total_users = User.objects.count()
            admin_users = User.objects.filter(is_admin=True).count()
            regular_users = User.objects.filter(is_admin=False).count()
            
            self.stdout.write(
                self.style.SUCCESS(f'\nUser Statistics:')
            )
            self.stdout.write(f'Total Users: {total_users}')
            self.stdout.write(f'Admin Users: {admin_users}')
            self.stdout.write(f'Regular Users: {regular_users}')

        except Exception as e:
            self.stdout.write(
                self.style.ERROR(f'Error: {str(e)}')
            ) 