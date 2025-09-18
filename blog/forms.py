from django import forms
from django.contrib.auth.models import User
from django.core.exceptions import ValidationError
from .models import Profile

class CustomUserCreationForm(forms.ModelForm):
    password1 = forms.CharField(
        widget=forms.PasswordInput, 
        label="Password"
    )
    password2 = forms.CharField(
        widget=forms.PasswordInput, 
        label="Confirm Password"
    )
    
    # Additional fields
    first_name = forms.CharField(max_length=30, required=True)
    last_name = forms.CharField(max_length=30, required=False)
    profile_pic = forms.ImageField(required=False)
    bio = forms.CharField(max_length=250, required=False, widget=forms.Textarea)

    class Meta:
        model = User
        fields = ["username", "first_name", "last_name", "email"]

    # Username unique check (add this new validation)
    def clean_username(self):
        username = self.cleaned_data.get("username")
        if User.objects.filter(username=username).exists():
            raise ValidationError("This username is already taken.")
        return username

    # Email unique check (existing)
    def clean_email(self):
        email = self.cleaned_data.get("email")
        if User.objects.filter(email=email).exists():
            raise ValidationError("This email is already registered.")
        return email

    # Password confirm check (existing)
    def clean(self):
        cleaned_data = super().clean()
        p1 = cleaned_data.get("password1")
        p2 = cleaned_data.get("password2")

        if p1 and p2 and p1 != p2:
            raise ValidationError("Passwords do not match.")

        return cleaned_data

    # Save override (updated)
    def save(self, commit=True):
        user = super().save(commit=False)
        user.set_password(self.cleaned_data["password1"])
        user.first_name = self.cleaned_data["first_name"]
        user.last_name = self.cleaned_data["last_name"]
        
        if commit:
            user.save()
            
            # Profile create/update
            profile, created = Profile.objects.get_or_create(user=user)
            if self.cleaned_data.get('profile_pic'):
                profile.profile = self.cleaned_data['profile_pic']
            if self.cleaned_data.get('bio'):
                profile.bio = self.cleaned_data['bio']
            profile.save()
        
        return user