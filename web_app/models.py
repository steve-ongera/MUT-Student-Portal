from django.db import models
from django.contrib.auth.models import AbstractBaseUser, BaseUserManager, PermissionsMixin


# ─────────────────────────────────────────────
# Custom User Manager
# ─────────────────────────────────────────────
class StudentManager(BaseUserManager):
    def create_user(self, reg_no, password=None, **extra_fields):
        if not reg_no:
            raise ValueError('Registration number is required')
        user = self.model(reg_no=reg_no, **extra_fields)
        user.set_password(password)
        user.save(using=self._db)
        return user

    def create_superuser(self, reg_no, password=None, **extra_fields):
        extra_fields.setdefault('is_staff', True)
        extra_fields.setdefault('is_superuser', True)
        return self.create_user(reg_no, password, **extra_fields)


# ─────────────────────────────────────────────
# Lookup Tables
# ─────────────────────────────────────────────
class School(models.Model):
    name = models.CharField(max_length=200)

    def __str__(self):
        return self.name


class Department(models.Model):
    name = models.CharField(max_length=200)
    school = models.ForeignKey(School, on_delete=models.CASCADE, related_name='departments')

    def __str__(self):
        return self.name


class Programme(models.Model):
    name = models.CharField(max_length=200)
    department = models.ForeignKey(Department, on_delete=models.CASCADE, related_name='programmes')
    duration_years = models.PositiveSmallIntegerField(default=4)

    def __str__(self):
        return self.name


# ─────────────────────────────────────────────
# Student (Custom User)
# ─────────────────────────────────────────────
class Student(AbstractBaseUser, PermissionsMixin):
    STUDENT_TYPE_CHOICES = [
        ('GSSP', 'GSSP'),
        ('SELF', 'Self-Sponsored'),
        ('GOV', 'Government Sponsored'),
    ]
    YEAR_CHOICES = [(i, f'Year {i}') for i in range(1, 5)]
    SEMESTER_CHOICES = [(1, 'Semester 1'), (2, 'Semester 2'), (3, 'Semester 3')]

    reg_no = models.CharField(max_length=30, unique=True)
    first_name = models.CharField(max_length=100)
    last_name = models.CharField(max_length=100)
    email = models.EmailField(unique=True)
    phone = models.CharField(max_length=20, blank=True)
    admission_year = models.PositiveSmallIntegerField(default=2022)
    year_of_study = models.PositiveSmallIntegerField(choices=YEAR_CHOICES, default=1)
    semester = models.PositiveSmallIntegerField(choices=SEMESTER_CHOICES, default=1)
    student_type = models.CharField(max_length=10, choices=STUDENT_TYPE_CHOICES, default='GSSP')
    programme = models.ForeignKey(Programme, on_delete=models.SET_NULL, null=True, blank=True)
    profile_photo = models.ImageField(upload_to='profiles/', blank=True, null=True)

    is_active = models.BooleanField(default=True)
    is_staff = models.BooleanField(default=False)

    objects = StudentManager()

    USERNAME_FIELD = 'reg_no'
    REQUIRED_FIELDS = ['first_name', 'last_name', 'email']

    def __str__(self):
        return f"{self.reg_no} - {self.get_full_name()}"

    def get_full_name(self):
        return f"{self.first_name} {self.last_name}"

    @property
    def department(self):
        return self.programme.department if self.programme else None

    @property
    def school(self):
        return self.programme.department.school if self.programme else None


# ─────────────────────────────────────────────
# Unit / Course
# ─────────────────────────────────────────────
class Unit(models.Model):
    code = models.CharField(max_length=20)
    name = models.CharField(max_length=200)
    credit_hours = models.PositiveSmallIntegerField(default=3)
    programme = models.ForeignKey(Programme, on_delete=models.CASCADE, related_name='units')
    year = models.PositiveSmallIntegerField(choices=[(i, f'Year {i}') for i in range(1, 5)])
    semester = models.PositiveSmallIntegerField(choices=[(1, 'Semester 1'), (2, 'Semester 2'), (3, 'Semester 3')])

    def __str__(self):
        return f"{self.code} - {self.name}"


# ─────────────────────────────────────────────
# Grade
# ─────────────────────────────────────────────
class Grade(models.Model):
    GRADE_CHOICES = [
        ('A', 'A'), ('A-', 'A-'), ('B+', 'B+'), ('B', 'B'), ('B-', 'B-'),
        ('C+', 'C+'), ('C', 'C'), ('C-', 'C-'), ('D+', 'D+'), ('D', 'D'),
        ('E', 'E'), ('F', 'F'),
    ]
    student = models.ForeignKey(Student, on_delete=models.CASCADE, related_name='grades')
    unit = models.ForeignKey(Unit, on_delete=models.CASCADE, related_name='grades')
    cat_score = models.DecimalField(max_digits=5, decimal_places=2, null=True, blank=True)
    exam_score = models.DecimalField(max_digits=5, decimal_places=2, null=True, blank=True)
    total_score = models.DecimalField(max_digits=5, decimal_places=2, null=True, blank=True)
    grade = models.CharField(max_length=3, choices=GRADE_CHOICES, blank=True)
    academic_year = models.CharField(max_length=20)  # e.g. "2023/2024"
    semester = models.PositiveSmallIntegerField()

    class Meta:
        unique_together = ('student', 'unit', 'academic_year', 'semester')

    def save(self, *args, **kwargs):
        if self.cat_score is not None and self.exam_score is not None:
            self.total_score = self.cat_score + self.exam_score
            self.grade = self._compute_grade(float(self.total_score))
        super().save(*args, **kwargs)

    @staticmethod
    def _compute_grade(score):
        if score >= 70: return 'A'
        elif score >= 65: return 'A-'
        elif score >= 60: return 'B+'
        elif score >= 55: return 'B'
        elif score >= 50: return 'B-'
        elif score >= 45: return 'C+'
        elif score >= 40: return 'C'
        elif score >= 35: return 'C-'
        elif score >= 30: return 'D+'
        elif score >= 25: return 'D'
        else: return 'E'

    def __str__(self):
        return f"{self.student.reg_no} | {self.unit.code} | {self.grade}"


# ─────────────────────────────────────────────
# Fee Models
# ─────────────────────────────────────────────
class FeeTransaction(models.Model):
    TRANSACTION_TYPE = [
        ('DEBIT', 'Debit (Invoice)'),
        ('CREDIT', 'Credit (Payment)'),
    ]
    student = models.ForeignKey(Student, on_delete=models.CASCADE, related_name='transactions')
    date = models.DateField()
    reference = models.CharField(max_length=50)
    description = models.CharField(max_length=200)
    note = models.CharField(max_length=200, blank=True)
    transaction_type = models.CharField(max_length=10, choices=TRANSACTION_TYPE)
    amount = models.DecimalField(max_digits=12, decimal_places=2)
    balance = models.DecimalField(max_digits=12, decimal_places=2)
    academic_year = models.CharField(max_length=20)
    semester = models.PositiveSmallIntegerField()

    class Meta:
        ordering = ['academic_year', 'semester', 'date']

    def __str__(self):
        return f"{self.reference} | {self.student.reg_no} | {self.amount}"