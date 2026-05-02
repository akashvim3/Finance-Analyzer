"""
Management command to create admin user.
Run: python manage.py create_admin --email admin@example.com --password password
"""
from django.core.management.base import BaseCommand
from django.contrib.auth import get_user_model

User = get_user_model()


class Command(BaseCommand):
    """Create admin user."""
    
    help = 'Create admin user'

    def add_arguments(self, parser):
        """Add command arguments."""
        parser.add_argument('--email', type=str, required=True)
        parser.add_argument('--password', type=str, required=True)
        parser.add_argument('--username', type=str, default='admin')

    def handle(self, *args, **options):
        """Execute command."""
        email = options['email']
        password = options['password']
        username = options['username']
        
        if User.objects.filter(email=email).exists():
            self.stdout.write(
                self.style.ERROR(f'User {email} already exists')
            )
            return
        
        User.objects.create_superuser(
            email=email,
            username=username,
            password=password
        )
        
        self.stdout.write(
            self.style.SUCCESS(f'Admin user {email} created successfully!')
        )

