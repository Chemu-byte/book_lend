from . import views
from django.urls import path
urlpatterns = [
    path('', views.book_list, name='book_list'),
    path('book_detail/<int:pk>/', views.book_detail, name='book_detail'),
    path('home/', views.home, name='home'),
    path('register/', views.sign_up, name='sign_up'),
    path('login/', views.login_user, name='login'),
    path('logout/', views.logout_view, name='logout'),
    path('admin_dashboard/', views.admin_dashboard, name='admin_dashboard'),
    path('book_detail/<int:pk>/borrow/', views.borrow_book,name='borrow_book'),
    path('book_detail/<int:pk>/return/', views.return_book,name='return_book'),
    path('my_shelf/', views.my_shelf,name='my_shelf'),
    path('lend/', views.lend_book, name='lend_book'),
    path('book_detail/<int:pk>/borrow/', views.borrow_book, name='borrow_book'),
    path('loan/<int:pk>/<str:action>/', views.loan_action, name='loan_action'),
]