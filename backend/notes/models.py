
from django.db import models
from django.conf import settings


class Subject(models.Model):

    SYLLABUS_CHOICES = [
        ('VTU', 'VTU'),
        ('Autonomous', 'Autonomous'),
    ]

    TYPE_CHOICES = [
        ('theory', 'Theory'),
        ('lab', 'Lab'),
        ('practical', 'Practical'),
        ('elective', 'Elective'),
    ]

    CYCLE_CHOICES = [
        ('', 'Not Applicable'),
        ('PHYSICS', 'Physics Cycle'),
        ('CHEMISTRY', 'Chemistry Cycle'),
        ('BOTH', 'Both Cycles'),
    ]

    syllabus = models.CharField(
        max_length=20,
        choices=SYLLABUS_CHOICES
    )

    branch = models.CharField(max_length=100)

    year = models.PositiveSmallIntegerField()

    semester = models.PositiveSmallIntegerField()

    code = models.CharField(
        max_length=30,
        blank=True,
        default=''
    )

    name = models.CharField(max_length=200)

    subject_type = models.CharField(
        max_length=20,
        choices=TYPE_CHOICES,
        default='theory'
    )

    cycle = models.CharField(
        max_length=20,
        choices=CYCLE_CHOICES,
        blank=True,
        default=''
    )

    def __str__(self):
        return f"{self.code} - {self.name} - Sem {self.semester}"


class Module(models.Model):

    subject = models.ForeignKey(
        Subject,
        on_delete=models.CASCADE,
        related_name='modules'
    )

    number = models.PositiveSmallIntegerField()

    title = models.CharField(
        max_length=200,
        default='',
        blank=True
    )

    class Meta:
        ordering = ['number']
        unique_together = ('subject', 'number')

    def __str__(self):
        return f"{self.subject.name} - Module {self.number}"


class Note(models.Model):

    STATUS_CHOICES = [
        ('pending', 'Pending'),
        ('approved', 'Approved'),
        ('rejected', 'Rejected'),
    ]

    title = models.CharField(max_length=200)

    subject = models.CharField(max_length=100)

    subject_catalog = models.ForeignKey(
        Subject,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name='notes'
    )

    module = models.ForeignKey(
        Module,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name='notes'
    )

    semester = models.CharField(max_length=20)

    description = models.TextField(blank=True)

    file = models.FileField(upload_to='notes/')

    uploaded_by = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE
    )

    status = models.CharField(
        max_length=20,
        choices=STATUS_CHOICES,
        default='pending'
    )

    reviewed_by = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name='reviewed_notes'
    )

    reviewed_at = models.DateTimeField(null=True, blank=True)

    rejection_reason = models.TextField(blank=True)

    uploaded_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return self.title
