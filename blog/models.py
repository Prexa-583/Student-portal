from django.db import models
from django.contrib.auth.models import User

# Profile model for additional user info
class Profile(models.Model):
    user = models.OneToOneField(User, on_delete=models.CASCADE, related_name='profile')
    phone = models.CharField(max_length=20, blank=True)
    avatar = models.ImageField(upload_to='avatars/', default='avatars/default.png')
    
    def __str__(self):
        return self.user.username

# Department model
class Department(models.Model):
    name = models.CharField(max_length=100, unique=True)
    description = models.TextField(blank=True)
    head = models.CharField(max_length=100, blank=True)
    student_count = models.PositiveIntegerField(default=0)

    def __str__(self):
        return self.name

# Stream model linked to Department
class Stream(models.Model):
    name = models.CharField(max_length=100)
    department = models.ForeignKey(Department, on_delete=models.CASCADE)

    def __str__(self):
        return self.name

# Course model linked to Stream
class Course(models.Model):
    name = models.CharField(max_length=100)
    stream = models.ForeignKey(Stream, on_delete=models.CASCADE, related_name='courses')

    def __str__(self):
        return self.name

# Student model with basic info and attendance tracking
class Student(models.Model):
    user = models.ForeignKey(User, on_delete=models.CASCADE, related_name='student')
    srno = models.AutoField(primary_key=True)
    enrollmentno = models.CharField(max_length=20, unique=True)
    first_name = models.CharField(max_length=50, null=True, blank=True)
    last_name = models.CharField(max_length=50, null=True, blank=True)
    contact_number = models.CharField(max_length=15, blank=True)
    age = models.PositiveIntegerField(null=True, blank=True)
    address = models.TextField(blank=True)
    profile_photo = models.ImageField(upload_to='profiles/', null=True, blank=True)
    course1 = models.CharField(max_length=100, blank=True)
    course2 = models.CharField(max_length=100, blank=True)
    course3 = models.CharField(max_length=100, blank=True)
    present = models.IntegerField(default=0)
    absent = models.IntegerField(default=0)
    def __str__(self):
        return f"{self.first_name} {self.last_name} ({self.enrollmentno})"

# Result model linked to Student
class Result(models.Model):
    student = models.ForeignKey(Student, on_delete=models.CASCADE)
    semester_marks = models.CharField(max_length=255, blank=True)
    subjects = models.CharField(max_length=255, blank=True)
    total_marks = models.FloatField()
    grade = models.CharField(max_length=2)

    def __str__(self):
        return f"{self.student.enrollmentno} - {self.total_marks} - {self.grade}"

# Fee model
class Fee(models.Model):
    PAYMENT_TYPES = [
        ('CASH', 'Cash'),
        ('ONLINE', 'Online'),
        ('CARD', 'Card'),
    ]

    student = models.ForeignKey(Student, on_delete=models.CASCADE)
    payment_type = models.CharField(max_length=10, choices=PAYMENT_TYPES)
    amount = models.DecimalField(max_digits=10, decimal_places=2)
    is_paid = models.BooleanField(default=False)
    payment_date = models.DateField(null=True, blank=True)