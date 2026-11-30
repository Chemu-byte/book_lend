from django.shortcuts import render
from django.shortcuts import redirect,get_object_or_404
from . forms import SignUpForm, BookForm,PaymentForm
from django.contrib.auth.forms import AuthenticationForm
from django.contrib.auth import login,logout
from .models import User,Book, LENDING_FEE,Loan
from django.db.models import Count,Sum,Q
from django.db import models
from django .contrib import messages
from django .contrib.auth.decorators import login_required, user_passes_test
from django.views.decorators.http import require_POST
from django.http import Http404
from django.core.exceptions import PermissionDenied,ValidationError
from django.contrib import messages
from django.contrib.auth.decorators import login_required
from django.utils import timezone

# Create your views here.
def fetch_book_by_isbn(isbn):
    from .models import Book
    try:
        book = Book.objects.get(isbn=isbn)
        return book
    except Book.DoesNotExist:
        return None

    

# def book_detail(request, pk):
#     book = get_object_or_404(Book, pk=pk)
#     loan = Loan.objects.filter(book=book, return_date__isnull=True).first()
#     return render(request, 'book_detail.html', {
#         'book': book, 'loan': loan, 'on_loan': loan is not None, 'fee': LENDING_FEE,
#     })

@login_required
def return_book(request, pk):
    if request.method == "POST":
        loan = Loan.objects.filter(book_id=pk, user=request.user, return_date__isnull=True).first()
        if loan:
            loan.return_date = timezone.now().date()
            loan.save()
            messages.success(request, "Book returned. Thank you!")
    return redirect('my_shelf')

# @login_required
# def borrow_book(request, pk):
#     book = get_object_or_404(Book, pk=pk)
#     if request.method == "POST":
#         if Loan.objects.filter(book=book, return_date__isnull=True).exists():
#             messages.error(request, "Sorry, this book is already lent out.")
#         else:
#             Loan.objects.create(book=book, user=request.user, fees=LENDING_FEE)
#             messages.success(request, f"Loan recorded.")
#     return redirect('book_detail', pk=pk)
def home(request):
    return render(request,'home.html')


def book_list(request):
    q = request.GET.get("q", "").strip()
    course = request.GET.get("course", "")

    books = Book.objects.annotate(
        on_loan=Count("loan", filter=Q(loan__return_date__isnull=True))
    )
    if q:
        books = books.filter(
            Q(title__icontains=q) | Q(author__icontains=q) | Q(isbn__icontains=q)
        )
    if course:
        books = books.filter(course=course)

    return render(request, "book_list.html", {
        "books": books, "q": q, "course": course,
        "courses": User.Course.choices, "fee": LENDING_FEE,
    })
def sign_up(request):
    if request.method=="POST":
     form =SignUpForm(request.POST)
     if form.is_valid():
        form.save()
        return redirect('login')
    else:
        form =SignUpForm()
    return render(request,'sign_up.html',{'form':form})


def login_user(request):
      if request.method=="POST":
       form=AuthenticationForm(request,data=request.POST)
       if form.is_valid():
            user=form.get_user()
            login(request,user)
            if user.is_staff:
             return redirect("book_list")
            else:
             return redirect('book_list')
      else:
            form=AuthenticationForm
      return render(request,'login.html',{'form':form})


def logout_view(request):
    if request.method == "POST":
        logout(request)
    return redirect('login')


def admin_dashboard(request):
     stats = Loan.objects.aggregate(
        total=Count('id'),
        pending=Count('id', filter=models.Q(return_date__isnull=True)),
        active=Count('id', filter=models.Q(return_date__isnull=False)),
        fees=Sum('fees', filter=models.Q(return_date__isnull=False)),
 )
     return render(request, 'admin_dashboard.html', {
          'stats': stats,
         'students': User.objects.all(),
         'literature': User.objects.filter(course=User.Course.LITERATURE),
         'fasihi': User.objects.filter(course=User.Course.FASIHI),
         'book_count': Book.objects.count(),
         'recent': Loan.objects.select_related('book', 'user').order_by('-loan_date')[:10],
         })

@login_required
def book_form(request, pk=None):
    # Create (pk=None) and Update. Only the owner can edit: others get 404.
    book = get_object_or_404(Book, pk=pk, owner=request.user) if pk else None
    if request.method == "POST" and "lookup" in request.POST:
        data = fetch_book_by_isbn(request.POST.get("isbn", ""))
        if data:
            messages.success(request, "Details filled in from Open Library. Check them, then save.")
        else:
            messages.warning(request, "No book found for that ISBN. Please type the details.")
        form = BookForm(initial={**request.POST.dict(), **(data or {})}, instance=book)
    else:
        form = BookForm(request.POST or None, instance=book, initial={"course": request.user.course})
        if form.is_valid():
            book = form.save(commit=False)
            book.owner = request.user
            book.save()
            messages.success(request, "Book saved.")
            return redirect(book)
    return render(request, "form.html", {
        "form": form, "title": "Edit book" if pk else "Add a book", "isbn_lookup": True})


@login_required
@require_POST
def book_delete(request, pk):
    book = get_object_or_404(Book, pk=pk, owner=request.user)
    if book.current_loan:
        messages.error(request, "You can't delete a book that is lent out.")
        return redirect(book)
    book.delete()
    messages.success(request, "Book deleted.")
    return redirect("my_shelf")


@login_required
@require_POST
def request_loan(request, pk):
    book = get_object_or_404(Book, pk=pk)
    if book.owner == request.user:
        raise PermissionDenied
    if not book.can_be_requested:
        messages.error(request, "This book is not available right now.")
    elif book.loans.filter(borrower=request.user, status="requested").exists():
        messages.info(request, "You have already requested this book.")
    else:
        Loan.objects.create(book=book, borrower=request.user)
        messages.success(request, f"Request sent to {book.owner.first_name}.")
    return redirect(book)


# @login_required
# @require_POST
# def loan_action(request, pk, action):
#     if action not in Loan.TRANSITIONS:
#         raise Http404
#     loan = get_object_or_404(Loan.objects.select_related("book__owner"), pk=pk)
#     try:
#         loan.apply(action, request.user)
#         messages.success(request, f"Loan updated: {loan.get_status_display()}.")
#     except ValidationError as e:
#         messages.error(request, e.message)
#     return redirect("my_shelf")


@login_required
def pay_loan(request, pk):
    loan = get_object_or_404(Loan, pk=pk, borrower=request.user, status="approved")
    form = PaymentForm(request.POST or None)
    if form.is_valid():
        loan.mpesa_code = form.cleaned_data["mpesa_code"]
        loan.status = "paid"
        loan.save()
        messages.success(request, "Payment recorded. The owner will confirm and hand over the book.")
        return redirect("my_shelf")
    owner = loan.book.owner
    return render(request, "form.html", {
        "form": form, "title": f"Pay KES {loan.fee} for “{loan.book}”",
        "intro": f"Send KES {loan.fee} by M-Pesa to {owner.get_full_name()} ({owner.phone}), "
                 f"then enter the confirmation code from the SMS."})


# @login_required
# def my_shelf(request):
#     current = Loan.objects.filter(user=request.user, return_date__isnull=True).select_related('book')
#     past = Loan.objects.filter(user=request.user, return_date__isnull=False).select_related('book')
#     return render(request, 'my_shelf.html', {'current': current, 'past': past})

OPEN = [Loan.Status.REQUESTED, Loan.Status.PAID, Loan.Status.WITH_BORROWER]

@login_required
def lend_book(request):
    if request.method == "POST":
        form = BookForm(request.POST, request.FILES)
        if form.is_valid():
            book = form.save(commit=False)
            book.owner = request.user
            book.save()
            messages.success(request, "Your book is now listed.")
            return redirect('my_shelf')
    else:
        form = BookForm()
    return render(request, 'book_form.html', {'form': form})


def book_detail(request, pk):
    book = get_object_or_404(Book, pk=pk)
    loan = Loan.objects.filter(book=book, status__in=OPEN).first()
    return render(request, 'book_detail.html', {
        'book': book, 'loan': loan, 'on_loan': loan is not None, 'fee': LENDING_FEE,
    })


@login_required
def borrow_book(request, pk):
    book = get_object_or_404(Book, pk=pk)
    if request.method == "POST":
        if book.owner == request.user:
            messages.error(request, "You can't borrow your own book.")
        elif Loan.objects.filter(book=book, status__in=OPEN).exists():
            messages.error(request, "Sorry, this book is already taken.")
        else:
            Loan.objects.create(book=book, user=request.user, fees=LENDING_FEE)
            messages.success(request, f"Request sent. Pay KES {LENDING_FEE} to the lender, then collect the book.")
    return redirect('my_shelf')


@login_required
def loan_action(request, pk, action):
    loan = get_object_or_404(Loan, pk=pk)
    is_lender = loan.book.owner == request.user
    is_borrower = loan.user == request.user

    if request.method == "POST":
        if action == 'paid' and is_lender and loan.status == Loan.Status.REQUESTED:
            loan.status = Loan.Status.PAID
        elif action == 'received' and is_borrower and loan.status == Loan.Status.PAID:
            loan.status = Loan.Status.WITH_BORROWER
        elif action == 'returned' and is_lender and loan.status == Loan.Status.WITH_BORROWER:
            loan.status = Loan.Status.RETURNED
            loan.return_date = timezone.now().date()
        elif action == 'cancel' and is_borrower and loan.status == Loan.Status.REQUESTED:
            loan.delete()
            messages.info(request, "Request cancelled.")
            return redirect('my_shelf')
        else:
            messages.error(request, "That action isn't allowed.")
            return redirect('my_shelf')
        loan.save()
        messages.success(request, "Updated.")
    return redirect('my_shelf')


@login_required
def my_shelf(request):
    return render(request, 'my_shelf.html', {
        'borrowing': Loan.objects.filter(user=request.user).select_related('book', 'book__owner').order_by('-loan_date'),
        'lending': Loan.objects.filter(book__owner=request.user).select_related('book', 'user').order_by('-loan_date'),
        'my_books': Book.objects.filter(owner=request.user),
    })