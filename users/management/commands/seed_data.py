"""
Management command to seed the database with sample data.
Run: python manage.py seed_data
"""
import random
from datetime import date, timedelta
from django.core.management.base import BaseCommand
from users.models import User
from finance.models import Transaction


class Command(BaseCommand):
    help = 'Seed the database with sample users and financial records'

    def handle(self, *args, **kwargs):
        self.stdout.write('Seeding database...')

        # ── Create Users ──────────────────────────────────────────
        users_data = [
            {
                'email': 'admin@finance.com',
                'full_name': 'Admin User',
                'password': 'admin123',
                'role': 'admin',
            },
            {
                'email': 'analyst@finance.com',
                'full_name': 'Analyst User',
                'password': 'analyst123',
                'role': 'analyst',
            },
            {
                'email': 'viewer@finance.com',
                'full_name': 'Viewer User',
                'password': 'viewer123',
                'role': 'viewer',
            },
        ]

        created_users = []
        for data in users_data:
            user, created = User.objects.get_or_create(email=data['email'])
            if created:
                user.full_name = data['full_name']
                user.role = data['role']
                user.set_password(data['password'])
                user.save()
                self.stdout.write(f'  Created user: {data["email"]} (role: {data["role"]})')
            else:
                self.stdout.write(f'  User already exists: {data["email"]}')
            created_users.append(user)

        # ── Create Transactions ────────────────────────────────────
        admin_user = User.objects.get(email='admin@finance.com')

        income_entries = [
            ('salary',      4500.00),
            ('salary',      4500.00),
            ('investment',  1200.00),
            ('investment',   800.00),
            ('other',        300.00),
        ]

        expense_entries = [
            ('rent',        1200.00),
            ('food',         320.00),
            ('transport',    150.00),
            ('utilities',    200.00),
            ('entertainment', 90.00),
            ('healthcare',   450.00),
            ('food',         280.00),
            ('transport',    130.00),
            ('tax',          600.00),
            ('other',        175.00),
        ]

        today = date.today()

        # Spread over last 6 months
        for i, (category, amount) in enumerate(income_entries):
            entry_date = today - timedelta(days=random.randint(0, 180))
            Transaction.objects.get_or_create(
                type='income',
                category=category,
                amount=amount,
                date=entry_date,
                defaults={
                    'notes': f'Sample income: {category}',
                    'created_by': admin_user,
                }
            )

        for i, (category, amount) in enumerate(expense_entries):
            entry_date = today - timedelta(days=random.randint(0, 180))
            Transaction.objects.get_or_create(
                type='expense',
                category=category,
                amount=amount,
                date=entry_date,
                defaults={
                    'notes': f'Sample expense: {category}',
                    'created_by': admin_user,
                }
            )

        self.stdout.write(self.style.SUCCESS('\n✅ Seed complete!'))
        self.stdout.write('\nTest credentials:')
        self.stdout.write('  Admin    → admin@finance.com    / admin123')
        self.stdout.write('  Analyst  → analyst@finance.com  / analyst123')
        self.stdout.write('  Viewer   → viewer@finance.com   / viewer123')
