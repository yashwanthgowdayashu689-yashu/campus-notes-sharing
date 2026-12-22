
import re
from django import forms
from .models import Student


class StudentRegistrationForm(forms.ModelForm):

    password = forms.CharField(
        widget=forms.PasswordInput(),
        min_length=8
    )

    confirm_password = forms.CharField(
        widget=forms.PasswordInput()
    )

    class Meta:
        model = Student
        fields = [
            'full_name',
            'usn',
            'email',
            'phone_number',
            'semester',
            'branch',
            'cycle',
        ]

        widgets = {
            'phone_number': forms.TextInput(attrs={
                'placeholder': 'Enter 10-digit mobile number',
                'maxlength': '10',
                'minlength': '10',
                'pattern': '[6-9][0-9]{9}',
                'inputmode': 'numeric',
                'oninput': "this.value=this.value.replace(/[^0-9]/g,'').slice(0,10)",
            }),
        }

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)

        # Branch is required for every semester
        self.fields['branch'].required = True

        # Get the selected semester
        semester = None

        if self.is_bound:
            semester = self.data.get('semester')
        elif self.instance and self.instance.pk:
            semester = self.instance.semester

        # Cycle is required only for semesters 1 and 2
        self.fields['cycle'].required = str(semester) in ['1', '2']

        # USN is optional only for semester 1
        self.fields['usn'].required = str(semester) in [
            '2', '3', '4', '5', '6', '7', '8'
        ]

    def clean_phone_number(self):
        phone = self.cleaned_data.get('phone_number', '')

        phone = str(phone).strip()

        if not re.fullmatch(r'[6-9][0-9]{9}', phone):
            raise forms.ValidationError(
                'Enter a valid 10-digit Indian mobile number starting with 6, 7, 8 or 9.'
            )

        return phone

    def clean_branch(self):
        branch = self.cleaned_data.get('branch')

        if not branch:
            raise forms.ValidationError(
                'Please select your branch.'
            )

        return branch

    def clean_usn(self):
        usn = self.cleaned_data.get('usn')

        if usn:
            usn = usn.strip().upper()

        return usn or None

    def clean(self):
        cleaned_data = super().clean()

        password = cleaned_data.get('password')
        confirm_password = cleaned_data.get('confirm_password')

        if password and confirm_password:
            if password != confirm_password:
                self.add_error(
                    'confirm_password',
                    'Passwords do not match.'
                )

        return cleaned_data

    def save(self, commit=True):
        student = super().save(commit=False)

        student.set_password(
            self.cleaned_data['password']
        )

        if commit:
            student.save()

        return student
