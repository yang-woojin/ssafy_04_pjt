from django.contrib import messages
from django.contrib.auth import get_user_model
from django.contrib.auth import login as auth_login
from django.contrib.auth import logout as auth_logout
from django.contrib.auth import update_session_auth_hash
from django.contrib.auth.decorators import login_required
from django.shortcuts import redirect, render
from django.views.decorators.http import require_GET, require_POST, require_http_methods

from todos.models import Todo

from .forms import (
    CustomAuthenticationForm,
    CustomPasswordChangeForm,
    CustomUserChangeForm,
    CustomUserCreationForm,
)

@require_http_methods(['GET', 'POST'])
def login(request):
    """GET은 로그인 화면, POST는 입력 검증과 세션 생성을 처리합니다."""
    if request.user.is_authenticated:
        return redirect('books:index')

    if request.method == 'POST':
        # AuthenticationForm 은 첫 번째 인자로 request 를 받음 (다른 폼과 순서가 다름)
        form = CustomAuthenticationForm(request, request.POST)
        if form.is_valid():
            auth_login(request, form.get_user())
            # F406: 로그인에 성공하면 홈페이지(도서 목록)로 이동합니다.
            return redirect('books:index')
    else:
        form = CustomAuthenticationForm()
    context = {'form': form}
    return render(request, 'accounts/login.html', context)


@require_POST
@login_required
def logout(request):
    # 링크(GET)로 로그아웃되지 않도록 POST 요청만 허용
    auth_logout(request)
    return redirect('books:index')


@require_http_methods(['GET', 'POST'])
def signup(request):
    """비회원에게 가입 폼을 제공하고, 가입 성공 시 자동 로그인합니다."""
    if request.user.is_authenticated:
        return redirect('books:index')

    if request.method == 'POST':
        form = CustomUserCreationForm(request.POST)
        if form.is_valid():
            user = form.save()
            auth_login(request, user)  # 가입하자마자 로그인 상태로
            return redirect('books:index')
    else:
        form = CustomUserCreationForm()
    context = {'form': form} 
    return render(request, 'accounts/signup.html', context)


@require_http_methods(['GET', 'POST'])
@login_required
def update(request):
    """현재 로그인한 회원의 정보를 조회하고 수정합니다."""
    if request.method == 'POST':
        form = CustomUserChangeForm(request.POST, instance=request.user)
        if form.is_valid():
            form.save()
            messages.success(request, '회원정보를 수정했습니다.')
            return redirect('books:index')
    else:
        form = CustomUserChangeForm(instance=request.user)
    context = {'form': form}
    return render(request, 'accounts/update.html', context)


@require_http_methods(['GET', 'POST'])
@login_required
def change_password(request):
    """본인의 비밀번호를 변경하고 현재 로그인 상태를 유지합니다."""
    if request.method == 'POST':
        # PasswordChangeForm 은 첫 번째 인자로 "누구의" 비밀번호인지(user) 를 받음
        form = CustomPasswordChangeForm(request.user, request.POST)
        if form.is_valid():
            user = form.save()
            # 새 비밀번호를 기준으로 세션을 갱신해 로그인을 유지합니다.
            update_session_auth_hash(request, user)
            messages.success(request, '비밀번호를 변경했습니다.')
            return redirect('books:index')
    else:
        form = CustomPasswordChangeForm(request.user)
    context = {'form': form}
    return render(request, 'accounts/change_password.html', context)


@require_POST
@login_required
def delete(request):
    """로그인한 본인 계정을 삭제하고 세션을 정리합니다(F410)."""
    # 순서 주의 : 회원을 먼저 지운 뒤 세션을 정리(로그아웃)
    request.user.delete()
    auth_logout(request)
    return redirect('books:index')


@require_GET
@login_required
def profile(request, username):
    # get_user_model() : settings.AUTH_USER_MODEL 에 지정된 User 를 돌려줌 (User 를 직접 import 하지 않음)
    User = get_user_model()
    user = User.objects.get(username=username)
    # 할 일과 작성자는 아직 연결되어 있지 않으므로(모델 관계 학습 전) 모든 할 일을 표시
    todos = Todo.objects.all()
    # 템플릿의 {{ user }} 는 이미 로그인한 사람이므로 'user_profile' 로 넘김
    context = {'user_profile': user, 'todos': todos}
    return render(request, 'accounts/profile.html', context)
