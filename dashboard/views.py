from rest_framework.views import APIView
from rest_framework.response import Response
from rest_framework.permissions import IsAuthenticated
from django.db.models import Sum, Count, Q
from django.db.models.functions import TruncMonth, TruncWeek
from django.utils import timezone
from datetime import timedelta

from finance.models import Transaction
from users.permissions import IsActiveUser, IsAnalystOrAdmin


class DashboardSummaryView(APIView):
    """
    Returns overall financial summary.
    Accessible by Analysts and Admins.
    Viewers only see total income and expenses (no analytics).
    """
    permission_classes = [IsAuthenticated, IsActiveUser]

    def get(self, request):
        qs = Transaction.objects.filter(is_deleted=False)

        total_income = qs.filter(type='income').aggregate(
            total=Sum('amount')
        )['total'] or 0

        total_expense = qs.filter(type='expense').aggregate(
            total=Sum('amount')
        )['total'] or 0

        net_balance = total_income - total_expense

        summary = {
            'total_income': float(total_income),
            'total_expense': float(total_expense),
            'net_balance': float(net_balance),
        }

        # Analysts and Admins get extra analytics
        if request.user.role in ['analyst', 'admin']:
            # Category-wise totals
            category_totals = []
            for ttype in ['income', 'expense']:
                cats = (
                    qs.filter(type=ttype)
                    .values('category')
                    .annotate(total=Sum('amount'))
                    .order_by('-total')
                )
                for item in cats:
                    category_totals.append({
                        'type': ttype,
                        'category': item['category'],
                        'total': float(item['total'])
                    })

            # Recent activity (last 5 transactions)
            recent = Transaction.objects.filter(is_deleted=False).order_by('-date', '-created_at')[:5]
            recent_data = [
                {
                    'id': t.id,
                    'type': t.type,
                    'category': t.category,
                    'amount': float(t.amount),
                    'date': str(t.date),
                    'notes': t.notes,
                }
                for t in recent
            ]

            summary['category_totals'] = category_totals
            summary['recent_activity'] = recent_data

        return Response(summary)


class MonthlyTrendView(APIView):
    """
    Returns monthly income vs expense trend.
    Analysts and Admins only.
    """
    permission_classes = [IsAuthenticated, IsActiveUser, IsAnalystOrAdmin]

    def get(self, request):
        qs = Transaction.objects.filter(is_deleted=False)

        monthly_data = (
            qs
            .annotate(month=TruncMonth('date'))
            .values('month', 'type')
            .annotate(total=Sum('amount'))
            .order_by('month')
        )

        # Organize into structured format
        trends = {}
        for entry in monthly_data:
            month_str = entry['month'].strftime('%Y-%m') if entry['month'] else 'unknown'
            if month_str not in trends:
                trends[month_str] = {'month': month_str, 'income': 0, 'expense': 0}
            trends[month_str][entry['type']] = float(entry['total'])

        result = sorted(trends.values(), key=lambda x: x['month'])
        return Response({'monthly_trends': result})


class WeeklyTrendView(APIView):
    """
    Returns weekly income vs expense for the last 8 weeks.
    Analysts and Admins only.
    """
    permission_classes = [IsAuthenticated, IsActiveUser, IsAnalystOrAdmin]

    def get(self, request):
        eight_weeks_ago = timezone.now().date() - timedelta(weeks=8)
        qs = Transaction.objects.filter(is_deleted=False, date__gte=eight_weeks_ago)

        weekly_data = (
            qs
            .annotate(week=TruncWeek('date'))
            .values('week', 'type')
            .annotate(total=Sum('amount'))
            .order_by('week')
        )

        trends = {}
        for entry in weekly_data:
            week_str = entry['week'].strftime('%Y-%m-%d') if entry['week'] else 'unknown'
            if week_str not in trends:
                trends[week_str] = {'week_start': week_str, 'income': 0, 'expense': 0}
            trends[week_str][entry['type']] = float(entry['total'])

        result = sorted(trends.values(), key=lambda x: x['week_start'])
        return Response({'weekly_trends': result})


class CategoryBreakdownView(APIView):
    """
    Returns detailed category-wise breakdown with counts.
    Analysts and Admins only.
    """
    permission_classes = [IsAuthenticated, IsActiveUser, IsAnalystOrAdmin]

    def get(self, request):
        transaction_type = request.query_params.get('type', None)
        qs = Transaction.objects.filter(is_deleted=False)

        if transaction_type in ['income', 'expense']:
            qs = qs.filter(type=transaction_type)

        breakdown = (
            qs
            .values('category', 'type')
            .annotate(total=Sum('amount'), count=Count('id'))
            .order_by('-total')
        )

        result = [
            {
                'category': item['category'],
                'type': item['type'],
                'total': float(item['total']),
                'count': item['count'],
            }
            for item in breakdown
        ]

        return Response({'category_breakdown': result})
