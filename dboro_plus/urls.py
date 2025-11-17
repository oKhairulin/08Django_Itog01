from django.contrib import admin
from django.urls import path, include
from django.conf import settings
from django.conf.urls.static import static
from rest_framework import permissions
from drf_yasg.views import get_schema_view
from drf_yasg import openapi
from . import views


schema_view = get_schema_view(
    openapi.Info(
        title="ДоброПлюс API",
        default_version='v1',
        description="API для системы групповых денежных сборов",
        contact=openapi.Contact(email="kshamil055@gmail.com"),
    ),
    public=True,
    permission_classes=(permissions.AllowAny,),
)

urlpatterns = [
    # Основные страницы
    path('', views.index, name='index'),
    path('login/', views.login_page, name='login'),
    path('register/', views.register_page, name='register'),
    path('logout/', views.logout_view, name='logout'),
    path('dashboard/', views.dashboard, name='dashboard'),
    path('collects/', views.collects_list, name='collects-list'),
    path('collects/create/', views.create_collect, name='create-collect'),
    path('collects/<int:collect_id>/', views.collect_detail, name='collect-detail'),
    
    # Платежи (HTML)
    path('payments/create/', views.create_payment_html, name='create-payment-html'),
    path('payments/<int:collect_id>/', views.payment_page, name='payment-page'),
    
    # API endpoints
    path('api/auth/', include('users.urls')),
    path('api/collects/', include('collects.urls')),
    path('api/payments/', include('payments.urls')),
    
    # Админка
    path('admin/', admin.site.urls),
    
    # Документация
    path('swagger/', schema_view.with_ui('swagger', cache_timeout=0), name='schema-swagger-ui'),
    path('redoc/', schema_view.with_ui('redoc', cache_timeout=0), name='schema-redoc'),
]

if settings.DEBUG:
    urlpatterns += static(settings.MEDIA_URL, document_root=settings.MEDIA_ROOT)
    urlpatterns += static(settings.STATIC_URL, document_root=settings.STATIC_ROOT)
    