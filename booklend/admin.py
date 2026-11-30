from django.contrib import admin
from .models import User, Book, Loan
from django.contrib.auth.admin import UserAdmin

# Register your models here.
@admin.register(User)
class StudentAdmin(UserAdmin):
    list_display=('name','email','reg_number','course','phone')
    list_filter=('course',)
    search_fields=('name','email','reg_number','course','phone')

class LoanAdmin(admin.ModelAdmin):
    list_display=('book','user','loan_date','return_date')
    list_filter=('loan_date','return_date')
    search_fields=('book__title','user__name')

@admin.register(Book)
class BookAdmin(admin.ModelAdmin):
    list_display=('title','author','isbn','copies_available')
    list_filter=('author',)
    search_fields=('title','author','isbn')

@admin.register(Loan)
class LoanAdmin(admin.ModelAdmin):
    list_display=('book','user','loan_date','return_date')
    list_filter=('loan_date','return_date')
    search_fields=('book__title','user__name')