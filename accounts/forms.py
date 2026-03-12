from django import forms
from django.contrib.auth import get_user_model


User = get_user_model()


class EmployeeCreateForm(forms.ModelForm):
    username = forms.CharField(required=False)

    class Meta:
        model = User
        fields = ["username", "email", "first_name", "last_name"]

    def clean(self):
        cleaned = super().clean()
        if not cleaned.get("username") and cleaned.get("email"):
            cleaned["username"] = cleaned["email"].split("@", 1)[0]
        return cleaned
