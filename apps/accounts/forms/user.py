from django import forms
from django.contrib.auth.forms import AuthenticationForm, UserCreationForm

from apps.accounts.models import User, UserRole


class UserRegistrationForm(UserCreationForm):
    role = forms.ChoiceField(choices=UserRole.choices, initial=UserRole.STUDENT)

    class Meta:
        model = User
        fields = ("username", "email", "role", "first_name", "last_name", "password1", "password2")


class UserLoginForm(AuthenticationForm):
    def confirm_login_allowed(self, user: User) -> None:
        super().confirm_login_allowed(user)
        if not user.is_active:
            raise forms.ValidationError("Учётная запись отключена. Обратитесь к администратору.", code="inactive")
