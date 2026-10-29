from django.core.validators import MaxValueValidator, MinValueValidator
from django.db import models


class Book(models.Model):
    """도서 제목, 설명, 회원 리뷰 평점, 저자를 저장합니다."""

    title = models.CharField(max_length=200, verbose_name='도서 제목')
    description = models.TextField(verbose_name='설명')
    # 평점은 5점 만점으로 정하고, 소수점 한 자리까지 저장합니다.
    rating = models.DecimalField(
        max_digits=2,
        decimal_places=1,
        validators=[MinValueValidator(0), MaxValueValidator(5)],
        verbose_name='회원 리뷰 평점',
        help_text='0.0부터 5.0까지 입력하세요.',
    )
    author = models.CharField(max_length=100, verbose_name='저자')

    def __str__(self):
        return self.title
