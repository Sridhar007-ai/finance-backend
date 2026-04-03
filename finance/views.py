from rest_framework import generics, status
from rest_framework.response import Response
from rest_framework.permissions import IsAuthenticated
from django_filters.rest_framework import DjangoFilterBackend
from rest_framework.filters import OrderingFilter

from .models import Transaction
from .serializers import TransactionSerializer, CreateTransactionSerializer
from .filters import TransactionFilter
from users.permissions import CanManageRecords, IsAdmin, IsActiveUser


class TransactionListCreateView(generics.ListCreateAPIView):
    """
    GET  - All authenticated active users can list transactions.
    POST - Analysts and Admins can create transactions.
    """
    permission_classes = [IsAuthenticated, IsActiveUser, CanManageRecords]
    filter_backends = [DjangoFilterBackend, OrderingFilter]
    filterset_class = TransactionFilter
    ordering_fields = ['date', 'amount', 'created_at']
    ordering = ['-date']

    def get_queryset(self):
        # Exclude soft-deleted records
        return Transaction.objects.filter(is_deleted=False)

    def get_serializer_class(self):
        if self.request.method == 'POST':
            return CreateTransactionSerializer
        return TransactionSerializer

    def create(self, request, *args, **kwargs):
        # Viewers cannot create — enforced by CanManageRecords, but extra clarity:
        if request.user.role == 'viewer':
            return Response(
                {'error': 'Viewers are not allowed to create records.'},
                status=status.HTTP_403_FORBIDDEN
            )
        serializer = CreateTransactionSerializer(
            data=request.data,
            context={'request': request}
        )
        if not serializer.is_valid():
            return Response({'error': serializer.errors}, status=status.HTTP_400_BAD_REQUEST)
        transaction = serializer.save()
        return Response(TransactionSerializer(transaction).data, status=status.HTTP_201_CREATED)


class TransactionDetailView(generics.RetrieveUpdateDestroyAPIView):
    """
    GET    - Viewers, Analysts, Admins can read.
    PUT/PATCH - Admin only.
    DELETE - Admin only (soft delete).
    """
    permission_classes = [IsAuthenticated, IsActiveUser]

    def get_queryset(self):
        return Transaction.objects.filter(is_deleted=False)

    def get_serializer_class(self):
        if self.request.method in ['PUT', 'PATCH']:
            return CreateTransactionSerializer
        return TransactionSerializer

    def update(self, request, *args, **kwargs):
        if request.user.role != 'admin':
            return Response(
                {'error': 'Only admins can update records.'},
                status=status.HTTP_403_FORBIDDEN
            )
        partial = kwargs.pop('partial', False)
        instance = self.get_object()
        serializer = CreateTransactionSerializer(
            instance, data=request.data, partial=partial,
            context={'request': request}
        )
        if not serializer.is_valid():
            return Response({'error': serializer.errors}, status=status.HTTP_400_BAD_REQUEST)
        serializer.save()
        return Response(TransactionSerializer(instance).data)

    def destroy(self, request, *args, **kwargs):
        if request.user.role != 'admin':
            return Response(
                {'error': 'Only admins can delete records.'},
                status=status.HTTP_403_FORBIDDEN
            )
        transaction = self.get_object()
        transaction.is_deleted = True  # Soft delete
        transaction.save()
        return Response({'message': 'Transaction deleted successfully.'}, status=status.HTTP_200_OK)
