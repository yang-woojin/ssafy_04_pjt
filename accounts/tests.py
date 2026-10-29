from types import ModuleType, SimpleNamespace

from django.contrib.auth.models import AnonymousUser
from django.test import RequestFactory, SimpleTestCase, override_settings
from django.urls import include, path, resolve, reverse

from . import views


class UrlAndMethodRequirementsTests(SimpleTestCase):
    # 현재 연결된 각 화면에서 허용하지 않은 요청을 거부하는지 확인합니다.
    routes = [
        ('accounts:login', [], {'GET', 'POST'}),
        ('accounts:signup', [], {'GET', 'POST'}),
        ('accounts:update', [], {'GET', 'POST'}),
        ('accounts:change_password', [], {'GET', 'POST'}),
        ('accounts:logout', [], {'POST'}),
        ('accounts:delete', [], {'POST'}),
        ('accounts:profile', ['reader'], {'GET'}),
        ('books:index', [], {'GET'}),
        ('books:detail', [1], {'GET'}),
        ('books:create', [], {'GET', 'POST'}),
        ('books:update', [1], {'GET', 'POST'}),
        ('books:delete', [1], {'POST'}),
        ('todos:index', [], {'GET'}),
        ('todos:detail', [1], {'GET'}),
        ('todos:create', [], {'GET', 'POST'}),
        ('todos:update', [1], {'GET', 'POST'}),
        ('todos:delete', [1], {'POST'}),
    ]

    def test_named_urls_resolve_to_the_same_names(self):
        for name, args, _ in self.routes:
            with self.subTest(route=name):
                self.assertEqual(resolve(reverse(name, args=args)).view_name, name)

    def test_login_redirect_follows_a_changed_named_url(self):
        # 로그인 경로를 바꿔도 LOGIN_URL의 이름으로 새 주소를 찾습니다.
        urlconf = ModuleType('changed_login_urls')
        urlconf.urlpatterns = [
            path('members/', include(([
                path('sign-in/', views.login, name='login'),
            ], 'accounts'), namespace='accounts')),
            path('edit/', views.update),
        ]
        with override_settings(ROOT_URLCONF=urlconf, ALLOWED_HOSTS=['testserver']):
            self.assertEqual(reverse('accounts:login'), '/members/sign-in/')
            response = self.client.get('/edit/')
            self.assertEqual(response.status_code, 302)
            self.assertEqual(response.url, '/members/sign-in/?next=/edit/')

    def test_disallowed_methods_are_rejected_before_any_data_access(self):
        factory = RequestFactory()
        for name, args, allowed in self.routes:
            url = reverse(name, args=args)
            match = resolve(url)
            for method in {'GET', 'HEAD', 'POST', 'PUT', 'PATCH', 'DELETE', 'OPTIONS'} - allowed:
                for user in [AnonymousUser(), SimpleNamespace(is_authenticated=True)]:
                    with self.subTest(route=name, method=method, authenticated=user.is_authenticated):
                        request = factory.generic(method, url)
                        request.user = user
                        response = match.func(request, *match.args, **match.kwargs)
                        self.assertEqual(response.status_code, 405)
                        self.assertEqual(set(response['Allow'].split(', ')), allowed)
