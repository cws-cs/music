from django.urls import path
from .views import HistoryListView, HistoryDetailView, HistoryClearView

urlpatterns = [
    path('', HistoryListView.as_view(), name='history-list'),
    path('<int:history_id>/', HistoryDetailView.as_view(), name='history-detail'),
    path('clear/', HistoryClearView.as_view(), name='history-clear'),
]
