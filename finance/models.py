from django.db import models
from users.models import User


class Transaction(models.Model):
    class TransactionType(models.TextChoices):
        INCOME = 'income', 'Income'
        EXPENSE = 'expense', 'Expense'

    class Category(models.TextChoices):
        SALARY = 'salary', 'Salary'
        INVESTMENT = 'investment', 'Investment'
        FOOD = 'food', 'Food'
        TRANSPORT = 'transport', 'Transport'
        UTILITIES = 'utilities', 'Utilities'
        ENTERTAINMENT = 'entertainment', 'Entertainment'
        HEALTHCARE = 'healthcare', 'Healthcare'
        RENT = 'rent', 'Rent'
        TAX = 'tax', 'Tax'
        OTHER = 'other', 'Other'

    amount = models.DecimalField(max_digits=12, decimal_places=2)
    type = models.CharField(max_length=10, choices=TransactionType.choices)
    category = models.CharField(max_length=20, choices=Category.choices, default=Category.OTHER)
    date = models.DateField()
    notes = models.TextField(blank=True, default='')
    created_by = models.ForeignKey(
        User,
        on_delete=models.SET_NULL,
        null=True,
        related_name='transactions'
    )
    is_deleted = models.BooleanField(default=False)  # soft delete
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ['-date', '-created_at']

    def __str__(self):
        return f'{self.type} | {self.category} | {self.amount} on {self.date}'
