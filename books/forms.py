from django import forms

from .models import Book


class BookForm(forms.ModelForm):
    """Book 모델의 규칙으로 입력값을 검사하고 도서를 저장하는 폼."""

    class Meta:
        model = Book
        fields = ['title', 'description', 'rating', 'author']
        # 입력 길이와 평점 검증 규칙은 Book 모델에서 가져옵니다.
        widgets = {
            'title': forms.TextInput(attrs={
                'class': 'form-control',
                'placeholder': '도서 제목을 입력하세요',
            }),
            'description': forms.Textarea(attrs={
                'class': 'form-control',
                'rows': 5,
                'placeholder': '도서 설명을 입력하세요',
            }),
            'rating': forms.NumberInput(attrs={
                'class': 'form-control',
                'min': 0,
                'max': 5,
                'step': '0.1',
            }),
            'author': forms.TextInput(attrs={
                'class': 'form-control',
                'placeholder': '저자 이름을 입력하세요',
            }),
        }
