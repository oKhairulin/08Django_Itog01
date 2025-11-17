from django.urls import path
from . import views

urlpatterns = [
    path('', views.CollectListView.as_view(), name='collect-list'),
    path('create/', views.CollectCreateView.as_view(), name='collect-create-api'),
    path('my-collects/', views.user_collects_view, name='user-collects'),
    path('<int:pk>/', views.CollectDetailView.as_view(), name='collect-detail-api'),
]
