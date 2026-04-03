from rest_framework import serializers
from .models import Transaction


class TransactionSerializer(serializers.ModelSerializer):
    created_by_email = serializers.SerializerMethodField()

    class Meta:
        model = Transaction
        fields = [
            'id', 'amount', 'type', 'category', 'date',
            'notes', 'created_by', 'created_by_email',
            'created_at', 'updated_at'
        ]
        read_only_fields = ['id', 'created_by', 'created_at', 'updated_at']

    def get_created_by_email(self, obj):
        return obj.created_by.email if obj.created_by else None


class CreateTransactionSerializer(serializers.ModelSerializer):
    class Meta:
        model = Transaction
        fields = ['amount', 'type', 'category', 'date', 'notes']

    def validate_amount(self, value):
        if value <= 0:
            raise serializers.ValidationError("Amount must be greater than zero.")
        return value

    def validate_type(self, value):
        valid = [t[0] for t in Transaction.TransactionType.choices]
        if value not in valid:
            raise serializers.ValidationError(f"Type must be one of: {valid}")
        return value

    def validate_category(self, value):
        valid = [c[0] for c in Transaction.Category.choices]
        if value not in valid:
            raise serializers.ValidationError(f"Category must be one of: {valid}")
        return value

    def create(self, validated_data):
        request = self.context.get('request')
        validated_data['created_by'] = request.user
        return Transaction.objects.create(**validated_data)
