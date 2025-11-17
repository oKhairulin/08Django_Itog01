from django.urls import path
from . import views

urlpatterns = [
    path('create/', views.PaymentCreateView.as_view(), name='create-payment'),
    path('my-payments/', views.user_payments_view, name='user-payments'),
]
