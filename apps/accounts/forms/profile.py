from typing import Any

from django import forms

from apps.accounts.models import UserProfile


class UserProfileForm(forms.ModelForm):
    def __init__(self, *args: Any, **kwargs: Any) -> None:
        super().__init__(*args, **kwargs)
        for field in self.fields.values():
            field.required = False

    class Meta:
        model = UserProfile
        fields = ("display_name", "bio", "timezone", "language")
        widgets = {
            "bio": forms.Textarea(attrs={"rows": 4, "placeholder": "Опишите опыт, компетенции и интересы"}),
            "timezone": forms.TextInput(attrs={"placeholder": "Europe/Moscow", "maxlength": 50}),
            "language": forms.TextInput(attrs={"placeholder": "ru", "maxlength": 10}),
        }
