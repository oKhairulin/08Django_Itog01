from django.contrib import admin
from django.contrib.auth.admin import UserAdmin
from .models import User, AdminProfile


@admin.register(User)
class CustomUserAdmin(UserAdmin):
    """Административная панель для модели пользователя."""
    model = User
    list_display = ('email', 'get_full_name', 'phone_number', 'registration_date', 'is_active')
    list_filter = ('is_active', 'is_staff', 'registration_date')
    search_fields = ('email', 'first_name', 'last_name', 'patronymic', 'phone_number')
    ordering = ('-registration_date',)
    
    fieldsets = (
        (None, {'fields': ('email', 'password')}),
        ('Персональная информация', {
            'fields': ('last_name', 'first_name', 'patronymic', 'phone_number', 'avatar')
        }),
        ('Разрешения', {
            'fields': ('is_active', 'is_staff', 'is_superuser', 'groups', 'user_permissions')
        }),
        ('Важные даты', {'fields': ('last_login', 'registration_date')}),
    )
    
    add_fieldsets = (
        (None, {
            'classes': ('wide',),
            'fields': (
                'email', 'password1', 'password2',
                'last_name', 'first_name', 'patronymic', 'phone_number',
                'is_active', 'is_staff'
            )}
        ),
    )
    
    def get_full_name(self, obj):
        return obj.get_full_name()
    get_full_name.short_description = 'Полное имя'


@admin.register(AdminProfile)
class AdminProfileAdmin(admin.ModelAdmin):
    """Административная панель для профилей администраторов."""
    list_display = ('user', 'created_at', 'updated_at')
    search_fields = ('user__email', 'user__first_name', 'user__last_name')
    readonly_fields = ('created_at', 'updated_at')
    