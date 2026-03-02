from django.shortcuts import render, redirect
from django.contrib.auth import authenticate, login, logout
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from django.db.models import Sum
from itertools import groupby

from .models import Student, Grade, FeeTransaction, Unit


# ─────────────────────────────────────────────
# Login / Logout
# ─────────────────────────────────────────────
def login_view(request):
    if request.user.is_authenticated:
        return redirect('dashboard')


    if request.method == 'POST':
        reg_no = request.POST.get('reg_no', '').strip().upper()
        password = request.POST.get('password', '')
        user = authenticate(request, reg_no=reg_no, password=password)
        if user:
            login(request, user)
            return redirect('dashboard')
        else:
            messages.error(request, 'Invalid Registration Number or Password.')

    return render(request, 'portal/login.html')


def logout_view(request):
    logout(request)
    return redirect('login')


# ─────────────────────────────────────────────
# Dashboard
# ─────────────────────────────────────────────
@login_required
def dashboard_view(request):
    student = request.user
    # Fee summary
    fee_balance = FeeTransaction.objects.filter(student=student).order_by('-date').first()
    balance = fee_balance.balance if fee_balance else 0

    # Grade summary
    grades = Grade.objects.filter(student=student).select_related('unit')
    total_units = grades.count()
    passed_units = grades.filter(total_score__gte=40).count()

    # Recent transactions
    recent_txns = FeeTransaction.objects.filter(student=student).order_by('-date')[:5]

    # Recent grades
    recent_grades = grades.order_by('-academic_year', '-semester')[:5]

    context = {
        'student': student,
        'balance': balance,
        'total_units': total_units,
        'passed_units': passed_units,
        'recent_txns': recent_txns,
        'recent_grades': recent_grades,
    }
    return render(request, 'portal/dashboard.html', context)


# ─────────────────────────────────────────────
# Profile
# ─────────────────────────────────────────────
@login_required
def profile_view(request):
    student = request.user

    if request.method == 'POST':
        student.first_name = request.POST.get('first_name', student.first_name)
        student.last_name = request.POST.get('last_name', student.last_name)
        student.email = request.POST.get('email', student.email)
        student.phone = request.POST.get('phone', student.phone)
        if 'profile_photo' in request.FILES:
            student.profile_photo = request.FILES['profile_photo']
        student.save()
        messages.success(request, 'Profile updated successfully.')
        return redirect('profile')

    return render(request, 'portal/profile.html', {'student': student})


# ─────────────────────────────────────────────
# Grades / Results
# ─────────────────────────────────────────────
@login_required
def grades_view(request):
    student = request.user
    grades_qs = (
        Grade.objects
        .filter(student=student)
        .select_related('unit')
        .order_by('academic_year', 'semester', 'unit__code')
    )

    # Group by academic_year + semester
    grouped = {}
    for grade in grades_qs:
        key = (grade.academic_year, grade.semester)
        grouped.setdefault(key, []).append(grade)

    # Compute GPA per semester group
    semester_data = []
    for (year, sem), grade_list in grouped.items():
        scored = [g for g in grade_list if g.total_score is not None]
        avg = sum(float(g.total_score) for g in scored) / len(scored) if scored else 0
        semester_data.append({
            'label': f"SEMESTER {sem} {year}",
            'grades': grade_list,
            'average': round(avg, 2),
        })

    return render(request, 'portal/grades.html', {
        'student': student,
        'semester_data': semester_data,
    })


# ─────────────────────────────────────────────
# Fees / Financials
# ─────────────────────────────────────────────
@login_required
def fees_view(request):
    student = request.user
    transactions = (
        FeeTransaction.objects
        .filter(student=student)
        .order_by('academic_year', 'semester', 'date')
    )

    # Group by academic_year + semester
    grouped = {}
    for txn in transactions:
        key = (txn.academic_year, txn.semester)
        grouped.setdefault(key, []).append(txn)

    semester_txns = []
    for (year, sem), txn_list in grouped.items():
        semester_txns.append({
            'label': f"SEMESTER {sem} {year}",
            'transactions': txn_list,
        })

    # Totals
    totals = transactions.aggregate(
        total_debit=Sum('amount', filter=__import__('django.db.models', fromlist=['Q']).Q(transaction_type='DEBIT')),
        total_credit=Sum('amount', filter=__import__('django.db.models', fromlist=['Q']).Q(transaction_type='CREDIT')),
    )
    total_debit = totals['total_debit'] or 0
    total_credit = totals['total_credit'] or 0
    balance = total_debit - total_credit

    last_txn = transactions.order_by('-date').first()
    current_balance = last_txn.balance if last_txn else 0

    return render(request, 'portal/fees.html', {
        'student': student,
        'semester_txns': semester_txns,
        'total_debit': total_debit,
        'total_credit': total_credit,
        'current_balance': current_balance,
    })