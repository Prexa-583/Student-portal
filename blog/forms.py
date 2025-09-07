from django import forms
from django.contrib.auth.models import User
from .models import Profile, Result, Department, Stream, Course, Student, Fee

# Profile Form
class ProfileForm(forms.ModelForm):
    username = forms.CharField()
    email = forms.EmailField()
    avatar = forms.ImageField(required=False)

    class Meta:
        model = Profile
        fields = ['phone', 'avatar']

# Result Form
class ResultForm(forms.ModelForm):
    english_marks = forms.FloatField(label='English Marks', widget=forms.NumberInput(attrs={'placeholder': 'e.g., 85', 'step': '0.01'}))
    mathematics_marks = forms.FloatField(label='Mathematics Marks', widget=forms.NumberInput(attrs={'placeholder': 'e.g., 90', 'step': '0.01'}))
    chemistry_marks = forms.FloatField(label='Chemistry Marks', widget=forms.NumberInput(attrs={'placeholder': 'e.g., 78', 'step': '0.01'}))

    class Meta:
        model = Result
        fields = ['student', 'total_marks', 'grade']

    def clean(self):
        cleaned_data = super().clean()
        marks = [
            cleaned_data.get('english_marks'),
            cleaned_data.get('mathematics_marks'),
            cleaned_data.get('chemistry_marks')
        ]
        if any(mark is None or mark < 0 for mark in marks):
            raise forms.ValidationError("All marks must be non-negative numbers.")
        cleaned_data['semester_marks'] = ','.join(str(mark) for mark in marks)
        cleaned_data['subjects'] = 'English,Mathematics,Chemistry'
        return cleaned_data

    def save(self, commit=True):
        instance = super().save(commit=False)
        instance.semester_marks = self.cleaned_data['semester_marks']
        instance.subjects = self.cleaned_data['subjects']
        if commit:
            instance.save()
        return instance

# Department Form
class DepartmentForm(forms.ModelForm):
    class Meta:
        model = Department
        fields = ['name', 'head', 'student_count']
        widgets = {
            'name': forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'e.g., Computer Science'}),
            'head': forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'e.g., Dr. John Smith'}),
            'student_count': forms.NumberInput(attrs={'class': 'form-control', 'placeholder': 'e.g., 100'}),
        }

    def clean_name(self):
        name = self.cleaned_data['name']
        if len(name) < 3:
            raise forms.ValidationError("Department name must be at least 3 characters long.")
        return name

    def clean_student_count(self):
        student_count = self.cleaned_data['student_count']
        if student_count < 0:
            raise forms.ValidationError("Student count cannot be negative.")
        return student_count

# Stream Form
class StreamForm(forms.ModelForm):
    class Meta:
        model = Stream
        fields = ['name', 'department']
        widgets = {
            'name': forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'Enter stream name'}),
            'department': forms.Select(attrs={'class': 'form-select'}),
        }
        
# Stream Selection Form
class StreamSelectForm(forms.Form):
    stream = forms.ModelChoiceField(
        queryset=Stream.objects.all(),
        label="Select Stream",
        empty_label="Choose a stream",
        widget=forms.Select(attrs={'class': 'form-select'})
    )

# Course Form
class CourseForm(forms.ModelForm):
    class Meta:
        model = Course
        fields = ['name']
        widgets = {
            'name': forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'Enter course name'}),
        }

# Fee Form
class FeeForm(forms.ModelForm):
    class Meta:
        model = Fee
        fields = '__all__'
        widgets = {
            'student': forms.Select(attrs={'class': 'form-control'}),
            'payment_type': forms.Select(attrs={'class': 'form-control'}),
            'amount': forms.NumberInput(attrs={'class': 'form-control'}),
            'is_paid': forms.CheckboxInput(attrs={'class': 'form-check-input'}),
            'payment_date': forms.DateInput(attrs={'class': 'form-control', 'type': 'date'}),
        }

class AttendanceForm(forms.Form):
    status = forms.ChoiceField(choices=[('present', 'Present'), ('absent', 'Absent')])