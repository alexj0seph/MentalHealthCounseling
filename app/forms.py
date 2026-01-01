from django import forms
from django.utils import timezone
from django.core.validators import RegexValidator

user_regex = RegexValidator(
    regex=r"^[a-zA-Z_\-]+$",
    message="Username may only contain letters, underscore, and hyphen",
    code="invalid_username",
)

name_regex = RegexValidator(
    regex=r"^[A-Za-z\s\.\-]+$",
    message="First name may contain only letters, spaces, and hyphens",
    code="invalid_first_name",
)

phone_regex = RegexValidator(
    regex=r"^\d{1,3} \d{10}$",
    message="Phone number must be entered in the format: '1[00] 1111111111'",
    code="invalid phone number",
)


class RegisterForm(forms.Form):
    username = forms.CharField(
        max_length=30,
        widget=forms.TextInput(
            attrs={"class": "form-control", "placeholder": "Username"}
        ),
        validators=[user_regex],
    )
    first_name = forms.CharField(
        max_length=80,
        widget=forms.TextInput(
            attrs={"class": "form-control", "placeholder": "First Name"}
        ),
        validators=[name_regex],
    )
    last_name = forms.CharField(
        max_length=80,
        widget=forms.TextInput(
            attrs={"class": "form-control", "placeholder": "Last Name"}
        ),
        validators=[name_regex],
    )
    email = forms.EmailField(
        max_length=254,
        widget=forms.EmailInput(
            attrs={"class": "form-control", "placeholder": "Email address"}
        ),
    )
    phone = forms.CharField(
        min_length=12,
        max_length=14,
        widget=forms.TextInput(
            attrs={
                "class": "form-control",
                "placeholder": "Phone Number (100 1111111111)",
            }
        ),
        validators=[phone_regex],
    )
    password = forms.CharField(
        widget=forms.PasswordInput(
            attrs={"class": "form-control", "placeholder": "Password"}
        )
    )


class LoginForm(forms.Form):
    email = forms.EmailField(
        max_length=254,
        widget=forms.EmailInput(
            attrs={"class": "form-control", "placeholder": "Email address"}
        ),
    )
    password = forms.CharField(
        widget=forms.PasswordInput(
            attrs={"class": "form-control", "placeholder": "Password"}
        )
    )


class SettingsForm(forms.Form):
    pic = forms.FileField(
        widget=forms.ClearableFileInput(
            attrs={"class": "form-control", "accept": "image/*"}
        ),
        label="Profile picture",
        required=False,
    )
    username = forms.CharField(
        max_length=150,
        widget=forms.TextInput(
            attrs={"class": "form-control", "placeholder": "Username"}
        ),
    )
    first_name = forms.CharField(
        max_length=150,
        widget=forms.TextInput(
            attrs={"class": "form-control", "placeholder": "First Name"}
        ),
    )
    last_name = forms.CharField(
        max_length=150,
        widget=forms.TextInput(
            attrs={"class": "form-control", "placeholder": "Last Name"}
        ),
    )


class AppointmentForm(forms.Form):
    date = forms.DateTimeField(
        widget=forms.DateTimeInput(
            attrs={"type": "datetime-local", "class": "form-control"}
        )
    )
    title = forms.CharField(
        max_length=120,
        widget=forms.TextInput(
            attrs={
                "class": "form-control",
                "placeholder": "Title",
            }
        ),
    )
    reason = forms.CharField(
        max_length=500,
        widget=forms.Textarea(
            attrs={
                "class": "form-control",
                "placeholder": "Reason for appointment",
            }
        ),
    )

    def clean_date(self):
        date = self.cleaned_data["date"]
        now = timezone.now()
        if date < now:
            raise forms.ValidationError("The date cannot be in the past!")
        return date


class AppointmentFinishForm(forms.Form):
    result = forms.CharField(
        max_length=500,
        widget=forms.Textarea(
            attrs={
                "class": "form-control",
                "placeholder": "Session summary and results",
            }
        ),
    )
    file = forms.FileField(
        widget=forms.ClearableFileInput(
            attrs={"class": "form-control", "accept": "image/*,.pdf"}
        ),
        label="Mental Health Resource",
        required=False,
    )


class TaskAddForm(forms.Form):
    title = forms.CharField(
        max_length=120,
        widget=forms.TextInput(
            attrs={
                "class": "form-control",
                "placeholder": "Title",
            }
        ),
    )
    text = forms.CharField(
        max_length=500,
        widget=forms.Textarea(
            attrs={
                "class": "form-control",
                "placeholder": "Details",
            }
        ),
    )
