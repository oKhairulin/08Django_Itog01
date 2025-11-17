from django.shortcuts import render, redirect
from django.contrib.auth import login, authenticate, logout
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from django.views.decorators.csrf import ensure_csrf_cookie
from users.models import User
from collects.models import Collect
from payments.models import Payment
from django.db.models import Sum


@ensure_csrf_cookie
def index(request):
    """Главная страница - авторизация"""
    if request.user.is_authenticated:
        return redirect('dashboard')
    
    if request.method == 'POST':
        email = request.POST.get('email')
        password = request.POST.get('password')
        user = authenticate(request, email=email, password=password)
        
        if user is not None:
            login(request, user)
            messages.success(request, f'Добро пожаловать, {user.first_name}!')
            return redirect('dashboard')
        else:
            messages.error(request, 'Неверный email или пароль')
    
    return render(request, 'auth/login.html', {'no_nav': True})

def login_page(request):
    """Страница авторизации"""
    if request.user.is_authenticated:
        return redirect('dashboard')
    
    if request.method == 'POST':
        email = request.POST.get('email')
        password = request.POST.get('password')
        user = authenticate(request, email=email, password=password)
        
        if user is not None:
            login(request, user)
            messages.success(request, f'Добро пожаловать, {user.first_name}!')
            return redirect('dashboard')
        else:
            messages.error(request, 'Неверный email или пароль')
    
    return render(request, 'auth/login.html', {'no_nav': True})

def register_page(request):
    """Страница регистрации"""
    if request.user.is_authenticated:
        return redirect('dashboard')
    
    if request.method == 'POST':
        email = request.POST.get('email')
        password = request.POST.get('password')
        first_name = request.POST.get('first_name')
        last_name = request.POST.get('last_name')
        phone_number = request.POST.get('phone_number')
        
        if User.objects.filter(email=email).exists():
            messages.error(request, 'Пользователь с таким email уже существует')
            return render(request, 'auth/register.html', {'no_nav': True})
        
        try:
            user = User.objects.create_user(
                email=email,
                password=password,
                first_name=first_name,
                last_name=last_name,
                phone_number=phone_number
            )
            login(request, user)
            messages.success(request, f'Регистрация успешна! Добро пожаловать, {first_name}!')
            return redirect('dashboard')
        except Exception as e:
            messages.error(request, f'Ошибка регистрации: {str(e)}')
    
    return render(request, 'auth/register.html', {'no_nav': True})

@login_required
def dashboard(request):
    """Личный кабинет пользователя"""
    if request.method == 'POST':
        # Обновление профиля
        user = request.user
        user.first_name = request.POST.get('first_name', user.first_name)
        user.last_name = request.POST.get('last_name', user.last_name)
        user.patronymic = request.POST.get('patronymic', user.patronymic)
        user.phone_number = request.POST.get('phone_number', user.phone_number)
        
        if 'avatar' in request.FILES:
            user.avatar = request.FILES['avatar']
        
        user.save()
        messages.success(request, 'Профиль успешно обновлен!')
        return redirect('dashboard')
    
    user_collects = Collect.objects.filter(author=request.user)[:5]
    user_payments = Payment.objects.filter(user=request.user).select_related('collect')[:5]
    
    from django.db.models import Sum
    total_donations = Payment.objects.filter(
        user=request.user, 
        is_successful=True
    ).aggregate(
        total=Sum('amount')
    )['total'] or 0
    
    total_payments_count = Payment.objects.filter(
        user=request.user, 
        is_successful=True
    ).count()
    
    context = {
        'user': request.user,
        'user_collects': user_collects,
        'user_payments': user_payments,
        'total_donations': total_donations,
        'total_payments_count': total_payments_count
    }
    return render(request, 'dashboard/dashboard.html', context)

@login_required
def collects_list(request):
    """Список актуальных сборов"""
    from django.core.paginator import Paginator
    from django.utils import timezone
    
    collects = Collect.objects.filter(
        is_active=True
    ).filter(
        end_date__isnull=True
    ) | Collect.objects.filter(
        is_active=True,
        end_date__gt=timezone.now()
    )
    
    collects = collects.order_by('-created_at')
    paginator = Paginator(collects, 9)
    
    page_number = request.GET.get('page')
    page_obj = paginator.get_page(page_number)
    
    context = {
        'page_obj': page_obj,
        'collects': page_obj
    }
    return render(request, 'collects/collects_list.html', context)

@login_required
def create_collect(request):
    """Создание нового сбора"""
    if request.method == 'POST':
        try:
            collect = Collect.objects.create(
                author=request.user,
                title=request.POST.get('title'),
                occasion=request.POST.get('occasion'),
                description=request.POST.get('description'),
                target_amount=request.POST.get('target_amount') or None,
                end_date=request.POST.get('end_date') or None,
            )
            
            if 'cover_image' in request.FILES:
                collect.cover_image = request.FILES['cover_image']
                collect.save()
            
            messages.success(request, 'Сбор успешно создан!')
            return redirect('collect-detail', collect_id=collect.id)
            
        except Exception as e:
            messages.error(request, f'Ошибка при создании сбора: {str(e)}')
    
    context = {
        'occasion_choices': Collect.OCCASION_CHOICES
    }
    return render(request, 'collects/create_collect.html', context)

@login_required
def collect_detail(request, collect_id):
    """Детальная страница сбора"""
    try:
        collect = Collect.objects.get(id=collect_id)
        payments = Payment.objects.filter(collect=collect, is_successful=True).select_related('user')[:20]
    except Collect.DoesNotExist:
        messages.error(request, 'Сбор не найден')
        return redirect('collects-list')
    
    context = {
        'collect': collect,
        'payments': payments
    }
    return render(request, 'collects/collect_detail.html', context)

@login_required
def create_payment_html(request):
    """HTML форма для создания платежа"""
    if request.method == 'POST':
        collect_id = request.POST.get('collect_id')
        amount = request.POST.get('amount')
        comment = request.POST.get('comment', '')
        
        try:
            collect = Collect.objects.get(id=collect_id)
            
            # Проверяем - сбор активен
            if not collect.is_active or collect.is_completed:
                messages.error(request, 'Сбор завершен или неактивен.')
                return redirect('collect-detail', collect_id=collect_id)
            
            # Создаем платеж
            payment = Payment.objects.create(
                user=request.user,
                collect=collect,
                amount=amount,
                comment=comment,
                is_successful=True
            )
            
            messages.success(request, f'Платеж на {amount} руб. успешно выполнен!')
            return redirect('collect-detail', collect_id=collect_id)
            
        except Collect.DoesNotExist:
            messages.error(request, 'Сбор не найден.')
            return redirect('collects-list')
        except Exception as e:
            messages.error(request, f'Ошибка при создании платежа: {str(e)}')
            return redirect('collect-detail', collect_id=collect_id)
    
    return redirect('collects-list')

@login_required
def payment_page(request, collect_id):
    """Страница для создания платежа"""
    try:
        collect = Collect.objects.get(id=collect_id)
    except Collect.DoesNotExist:
        messages.error(request, 'Сбор не найден')
        return redirect('collects-list')
    
    context = {
        'collect': collect
    }
    return render(request, 'payments/create_payment.html', context)

def logout_view(request):
    """Выход из системы"""
    if request.method == 'POST':
        logout(request)
        messages.success(request, 'Вы успешно вышли из системы')
        return redirect('index')
    else:
        logout(request)
        messages.success(request, 'Вы успешно вышли из системы')
        return redirect('index')
