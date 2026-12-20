
from django import forms
from .models import Note, Subject, Module


BRANCH_CHOICES = [
    ('Computer Science and Engineering', 'Computer Science and Engineering'),
    ('Artificial Intelligence and Machine Learning', 'Artificial Intelligence and Machine Learning'),
    ('Artificial Intelligence and Data Science', 'Artificial Intelligence and Data Science'),
    ('Information Science and Engineering', 'Information Science and Engineering'),
    ('Electronics and Communication Engineering', 'Electronics and Communication Engineering'),
    ('Electrical and Electronics Engineering', 'Electrical and Electronics Engineering'),
    ('Mechanical Engineering', 'Mechanical Engineering'),
    ('Civil Engineering', 'Civil Engineering'),
    ('VLSI Design and Technology', 'VLSI Design and Technology'),
]


class NoteUploadForm(forms.Form):

    title = forms.CharField(
        max_length=200,
        widget=forms.TextInput(attrs={
            'placeholder': 'Enter note title'
        })
    )

    branch = forms.ChoiceField(
        choices=[('', 'Select Branch')] + BRANCH_CHOICES
    )

    semester = forms.ChoiceField(
        choices=[
            ('', 'Select Semester'),
            ('1', 'Semester 1'),
            ('2', 'Semester 2'),
            ('3', 'Semester 3'),
            ('4', 'Semester 4'),
            ('5', 'Semester 5'),
            ('6', 'Semester 6'),
            ('7', 'Semester 7'),
            ('8', 'Semester 8'),
        ]
    )

    subject_catalog = forms.ModelChoiceField(
        queryset=Subject.objects.none(),
        empty_label='Select Subject'
    )

    module = forms.ModelChoiceField(
        queryset=Module.objects.none(),
        empty_label='Select Module'
    )

    description = forms.CharField(
        required=False,
        widget=forms.Textarea(attrs={
            'placeholder': 'Enter a short description',
            'rows': 4
        })
    )

    file = forms.FileField(
        help_text='Maximum file size: 10 MB'
    )

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)

        branch = self.data.get('branch') or self.initial.get('branch', '')
        semester = self.data.get('semester') or self.initial.get('semester', '')
        subject_id = self.data.get('subject_catalog') or self.initial.get('subject_catalog', '')

        if branch and semester:
            self.fields['subject_catalog'].queryset = Subject.objects.filter(
                syllabus='VTU',
                branch=branch,
                semester=semester
            ).order_by('code', 'name')

        if subject_id:
            self.fields['module'].queryset = Module.objects.filter(
                subject_id=subject_id
            ).order_by('number')

    def clean_file(self):

        uploaded_file = self.cleaned_data['file']

        max_size = 10 * 1024 * 1024

        if uploaded_file.size > max_size:
            raise forms.ValidationError(
                'File size must not exceed 10 MB.'
            )

        return uploaded_file

    def save(self, commit=True):

        note = Note(
            title=self.cleaned_data['title'],
            subject=self.cleaned_data['subject_catalog'].name,
            subject_catalog=self.cleaned_data['subject_catalog'],
            module=self.cleaned_data['module'],
            semester=self.cleaned_data['semester'],
            description=self.cleaned_data['description'],
            file=self.cleaned_data['file']
        )

        if commit:
            note.save()

        return note
