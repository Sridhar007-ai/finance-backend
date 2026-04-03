from django.urls import path
from .views import DashboardSummaryView, MonthlyTrendView, WeeklyTrendView, CategoryBreakdownView

urlpatterns = [
    path('summary/', DashboardSummaryView.as_view(), name='dashboard-summary'),
    path('trends/monthly/', MonthlyTrendView.as_view(), name='monthly-trends'),
    path('trends/weekly/', WeeklyTrendView.as_view(), name='weekly-trends'),
    path('categories/', CategoryBreakdownView.as_view(), name='category-breakdown'),
]
