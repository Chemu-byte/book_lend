from django.db import models
from django.contrib.auth.models import AbstractUser
LENDING_FEE = 50
#user model
class User(AbstractUser):
    class Course(models.TextChoices):
        LITERATURE='LIT','Literature'
        FASIHI='FAS','Fasihi'
    name=models.CharField(max_length=30)
    email =models.EmailField()
    reg_number=models.CharField('KU reg. number',max_length=30)
    course=models.CharField(max_length=3, choices=Course.choices)
    phone=models.CharField('Mpesa number', max_length=13)

#book details and list model
class Book(models.Model):
    owner = models.ForeignKey(User, on_delete=models.CASCADE, related_name='books_lent')
    title=models.CharField(max_length=100)
    author=models.CharField(max_length=50)
    isbn=models.CharField(max_length=13)
    course =models.CharField(max_length=50,choices=User.Course.choices)
    condition=models.TextField()
    image=models.ImageField(upload_to='book_images/')
    copies_available=models.PositiveIntegerField()
    created_at=models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return self.title

#  #loan model
# class Loan(models.Model):
#      book=models.ForeignKey(Book,on_delete=models.CASCADE)
#      user=models.ForeignKey(User,on_delete=models.CASCADE)
#      loan_date=models.DateField(auto_now_add=True)
#      return_date=models.DateField(null=True,blank=True)
#      fees=models.DecimalField(max_digits=6,decimal_places=2,default=0.00)

#      def __str__(self):
#          return f"{self.book.title} - {self.user.name}"


class Loan(models.Model):
    class Status(models.TextChoices):
        REQUESTED = 'requested', 'Awaiting payment'
        PAID = 'paid', 'Paid - awaiting handover'
        WITH_BORROWER = 'with_borrower', 'With borrower'
        RETURNED = 'returned', 'Returned'

    book = models.ForeignKey(Book, on_delete=models.CASCADE)
    user = models.ForeignKey(User, on_delete=models.CASCADE)   # borrower
    status = models.CharField(max_length=20, choices=Status.choices, default=Status.REQUESTED)
    mpesa_receipt = models.CharField(max_length=20, blank=True)
    paid_out = models.BooleanField(default=False)               # has the lender been paid?
    loan_date = models.DateField(auto_now_add=True)
    return_date = models.DateField(null=True, blank=True)
    fees = models.DecimalField(max_digits=8, decimal_places=2, default=0)
