from django.contrib import admin
from django.contrib.auth.admin import UserAdmin
from .models import Student, School, Department, Programme, Unit, Grade, FeeTransaction


class StudentAdmin(UserAdmin):
    model = Student
    list_display = ['reg_no', 'first_name', 'last_name', 'email', 'programme', 'year_of_study']
    list_filter = ['year_of_study', 'student_type', 'admission_year']
    search_fields = ['reg_no', 'first_name', 'last_name', 'email']
    ordering = ['reg_no']
    fieldsets = (
        (None, {'fields': ('reg_no', 'password')}),
        ('Personal Info', {'fields': ('first_name', 'last_name', 'email', 'phone', 'profile_photo')}),
        ('Academic', {'fields': ('programme', 'admission_year', 'year_of_study', 'semester', 'student_type')}),
        ('Permissions', {'fields': ('is_active', 'is_staff', 'is_superuser', 'groups', 'user_permissions')}),
    )
    add_fieldsets = (
        (None, {
            'classes': ('wide',),
            'fields': ('reg_no', 'first_name', 'last_name', 'email', 'password1', 'password2'),
        }),
    )


admin.site.register(Student, StudentAdmin)
admin.site.register(School)
admin.site.register(Department)
admin.site.register(Programme)
admin.site.register(Unit)
admin.site.register(Grade)
admin.site.register(FeeTransaction)