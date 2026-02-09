from django.urls import path
from .views import HealthCheck, UploadCSVView, TopStocksView

urlpatterns = [
    path('health/', HealthCheck.as_view(), name='health-check'),
    path('upload-csv/', UploadCSVView.as_view(), name='upload-csv'),
    path('top-stocks/', TopStocksView.as_view(), name='top-stocks'),
]
