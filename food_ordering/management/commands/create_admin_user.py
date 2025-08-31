from django.core.management.base import BaseCommand
from food_ordering.models import User

class Command(BaseCommand):
    help = 'Create an admin user for testing'

    def handle(self, *args, **options):
        try:
            # Check if admin user already exists
            try:
                admin_user = User.objects.get(email='admin@example.com')
                self.stdout.write(
                    self.style.WARNING('Admin user already exists')
                )
                return
            except User.DoesNotExist:
                pass

            # Create admin user
            admin_user = User(
                username='admin',
                email='admin@example.com',
                password='adminpass123',
                first_name='Admin',
                last_name='User',
                phone='9876543210',
                address='Admin Address, Admin City',
                is_admin=True,
                is_active=True
            )
            admin_user.save()

            self.stdout.write(
                self.style.SUCCESS(
                    f'Successfully created admin user: {admin_user.email}'
                )
            )
            self.stdout.write('Login credentials:')
            self.stdout.write(f'Email: {admin_user.email}')
            self.stdout.write(f'Password: adminpass123')

        except Exception as e:
            self.stdout.write(
                self.style.ERROR(f'Error creating admin user: {str(e)}')
            ) 