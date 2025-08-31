from django.core.management.base import BaseCommand
from food_ordering.models import User

class Command(BaseCommand):
    help = 'List all users in the database'

    def handle(self, *args, **options):
        try:
            users = User.objects.all()
            
            if users.count() == 0:
                self.stdout.write(
                    self.style.WARNING('No users found in database')
                )
                return
            
            self.stdout.write(
                self.style.SUCCESS(f'Found {users.count()} users:')
            )
            
            for user in users:
                self.stdout.write(
                    f'ID: {user.id} | Email: {user.email} | Username: {user.username} | Admin: {user.is_admin} | Active: {user.is_active}'
                )
                
        except Exception as e:
            self.stdout.write(
                self.style.ERROR(f'Error: {str(e)}')
            ) 