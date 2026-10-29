from django.contrib.auth.decorators import login_required
from django.shortcuts import get_object_or_404, redirect, render
from django.views.decorators.http import require_GET, require_http_methods, require_POST

from .forms import BookForm
from .models import Book


@require_GET
def index(request):
    books = Book.objects.all().order_by('-pk')
    context = {'books': books}
    return render(request, 'books/index.html', context)


@require_http_methods(['GET', 'POST'])
@login_required
def create(request):
    if request.method == 'POST':
        form = BookForm(request.POST)
        if form.is_valid():
            book = form.save()
            return redirect('books:detail', pk=book.pk)
    else:
        form = BookForm()
    context = {'form': form}
    return render(request, 'books/create.html', context)


@require_GET
def detail(request, pk):
    """선택한 도서 한 권의 정보를 조회합니다(F414)."""
    book = get_object_or_404(Book, pk=pk)
    context = {'book': book}
    return render(request, 'books/detail.html', context)


@require_http_methods(['GET', 'POST'])
@login_required
def update(request, pk):
    book = get_object_or_404(Book, pk=pk)
    if request.method == 'POST':
        form = BookForm(request.POST, instance=book)
        if form.is_valid():
            form.save()
            return redirect('books:detail', pk=book.pk)
    else:
        form = BookForm(instance=book)
    context = {'form': form, 'book': book}
    return render(request, 'books/update.html', context)


@require_POST
@login_required
def delete(request, pk):
    book = get_object_or_404(Book, pk=pk)
    book.delete()
    return redirect('books:index')
