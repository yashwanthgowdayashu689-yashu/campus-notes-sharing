
from django.db import models
from django.contrib.auth.models import AbstractUser, BaseUserManager
from django.core.exceptions import ValidationError


# Student account manager
class StudentManager(BaseUserManager):

    def create_user(self, email, full_name, password=None, **extra_fields):
        if not email:
            raise ValueError("Email address is required")

        email = self.normalize_email(email)

        student = self.model(
            email=email,
            full_name=full_name,
            **extra_fields
        )

        student.set_password(password)
        student.save(using=self._db)

        return student

    def create_superuser(self, email, full_name, password=None, **extra_fields):
        extra_fields.setdefault('is_staff', True)
        extra_fields.setdefault('is_superuser', True)
        extra_fields.setdefault('is_active', True)

        extra_fields.setdefault('phone_number', '0000000000')
        extra_fields.setdefault('semester', 1)
        extra_fields.setdefault('branch', 'CSE')
        extra_fields.setdefault('cycle', 'PHYSICS')

        if extra_fields.get('is_staff') is not True:
            raise ValueError("Superuser must have is_staff=True")

        if extra_fields.get('is_superuser') is not True:
            raise ValueError("Superuser must have is_superuser=True")

        return self.create_user(
            email=email,
            full_name=full_name,
            password=password,
            **extra_fields
        )


# Student model
class Student(AbstractUser):

    # Remove Django's default username field
    username = None

    # Student information
    full_name = models.CharField(max_length=150)

    email = models.EmailField(unique=True)

    phone_number = models.CharField(max_length=15)

    usn = models.CharField(
        max_length=20,
        unique=True,
        null=True,
        blank=True
    )

    # Semester choices
    SEMESTER_CHOICES = [
        (1, 'Semester 1'),
        (2, 'Semester 2'),
        (3, 'Semester 3'),
        (4, 'Semester 4'),
        (5, 'Semester 5'),
        (6, 'Semester 6'),
        (7, 'Semester 7'),
        (8, 'Semester 8'),
    ]

    semester = models.PositiveSmallIntegerField(
        choices=SEMESTER_CHOICES
    )

    # Branch choices
    BRANCH_CHOICES = [
        ('CSE', 'Computer Science and Engineering'),
        ('AIM', 'Artificial Intelligence and Machine Learning'),
        ('AIDS', 'Artificial Intelligence and Data Science'),
        ('ISE', 'Information Science and Engineering'),
        ('ECE', 'Electronics and Communication Engineering'),
        ('EEE', 'Electrical and Electronics Engineering'),
        ('MECH', 'Mechanical Engineering'),
        ('CIVIL', 'Civil Engineering'),
        ('VLSI', 'VLSI Design and Technology'),
    ]

    # Branch is compulsory for all semesters
    branch = models.CharField(
        max_length=10,
        choices=BRANCH_CHOICES
    )

    # First-year cycle choices
    CYCLE_CHOICES = [
        ('PHYSICS', 'Physics Cycle'),
        ('CHEMISTRY', 'Chemistry Cycle'),
    ]

    cycle = models.CharField(
        max_length=10,
        choices=CYCLE_CHOICES,
        blank=True
    )

    # Login configuration
    USERNAME_FIELD = 'email'
    REQUIRED_FIELDS = ['full_name']

    objects = StudentManager()

    # Validate student registration details
    def clean(self):
        super().clean()

        errors = {}

        # Branch is compulsory for every semester
        if not self.branch:
            errors['branch'] = "Please select your branch."

        # Semester 1 and 2 require cycle
        if self.semester in [1, 2]:

            if not self.cycle:
                errors['cycle'] = "Please select Physics or Chemistry Cycle."

        # Semester 2 to 8 require USN
        if self.semester in [2, 3, 4, 5, 6, 7, 8]:

            if not self.usn:
                errors['usn'] = "USN is required for this semester."

        # Semester 3 to 8 must not have cycle
        if self.semester in [3, 4, 5, 6, 7, 8]:

            if self.cycle:
                errors['cycle'] = "Cycle is only required for semesters 1 and 2."

        if errors:
            raise ValidationError(errors)

    def __str__(self):
        return self.full_name


# Student Login and Logout Activity
class LoginActivity(models.Model):

    student = models.ForeignKey(
        Student,
        on_delete=models.CASCADE,
        related_name='login_activities'
    )

    login_at = models.DateTimeField(auto_now_add=True)

    logout_at = models.DateTimeField(
        null=True,
        blank=True
    )

    last_activity_at = models.DateTimeField(
        auto_now=True
    )

    session_key = models.CharField(
        max_length=40,
        blank=True,
        null=True
    )

    class Meta:
        ordering = ['-login_at']

    def __str__(self):
        return f"{self.student.email} - {self.login_at}"
