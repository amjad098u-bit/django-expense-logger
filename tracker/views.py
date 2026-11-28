from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth.decorators import login_required
from django.contrib.auth.forms import UserCreationForm
from django.contrib.auth import login
from django.db.models import Sum
from .models import Expense
from .forms import ExpenseForm


def signup_view(request):
    if request.user.is_authenticated:
        return redirect('dashboard')
    if request.method == 'POST':
        form = UserCreationForm(request.POST)
        if form.is_valid():
            user = form.save()
            login(request, user)
            return redirect('dashboard')
    else:
        form = UserCreationForm()
    return render(request, 'registration/signup.html', {'form': form})


@login_required
def dashboard(request):
    expenses = Expense.objects.filter(user=request.user)
    selected_category = request.GET.get('category', '')

    if selected_category:
        filtered_expenses = expenses.filter(category=selected_category)
    else:
        filtered_expenses = expenses

    total_spent = expenses.aggregate(total=Sum('amount'))['total'] or 0

    category_map = dict(Expense.CATEGORY_CHOICES)
    raw_totals = (
        expenses.values('category')
        .annotate(total=Sum('amount'))
        .order_by('-total')
    )
    category_totals = [
        {
            'code': item['category'],
            'label': category_map.get(item['category'], item['category']),
            'total': item['total'],
        }
        for item in raw_totals
    ]

    context = {
        'expenses': filtered_expenses,
        'total_spent': total_spent,
        'category_totals': category_totals,
        'categories': Expense.CATEGORY_CHOICES,
        'selected_category': selected_category,
    }
    return render(request, 'tracker/dashboard.html', context)


@login_required
def expense_create(request):
    if request.method == 'POST':
        form = ExpenseForm(request.POST)
        if form.is_valid():
            expense = form.save(commit=False)
            expense.user = request.user
            expense.save()
            return redirect('dashboard')
    else:
        form = ExpenseForm()
    return render(request, 'tracker/expense_form.html', {'form': form, 'action': 'Add'})


@login_required
def expense_edit(request, pk):
    expense = get_object_or_404(Expense, pk=pk, user=request.user)
    if request.method == 'POST':
        form = ExpenseForm(request.POST, instance=expense)
        if form.is_valid():
            form.save()
            return redirect('dashboard')
    else:
        form = ExpenseForm(instance=expense)
    return render(request, 'tracker/expense_form.html', {'form': form, 'action': 'Edit'})


@login_required
def expense_delete(request, pk):
    expense = get_object_or_404(Expense, pk=pk, user=request.user)
    if request.method == 'POST':
        expense.delete()
        return redirect('dashboard')
    return render(request, 'tracker/expense_confirm_delete.html', {'expense': expense})