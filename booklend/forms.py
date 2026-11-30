from django import forms
from django.contrib.auth.forms import AuthenticationForm,UserCreationForm
from .models import Book, User
from django.core.validators import RegexValidator


#sign up form
class SignUpForm(UserCreationForm):
    class Meta:
        model = User
        fields=('username','name','email','reg_number','course','phone')

class LoginForm(AuthenticationForm):
    pass

#book details and listform
class BookForm(forms.ModelForm):
    class Meta:
         model=Book
         exclude=['owner']
         fields='__all__'
         widgets={'description':forms.Textarea(attrs={'rows':3})}

#payment form
class PaymentForm(forms.Form):
    mpesa_code = forms.CharField(
        label='Mpesa confirmation code', max_length=10,
        validators=[RegexValidator(r"^[A-Za-z0-9{10}$", "M-Pesa codes are 10 letters/numbers.")])
    def clean_mpesa_code(self):
        return self .cleaned_data["mpesa_code"].upper()
    
