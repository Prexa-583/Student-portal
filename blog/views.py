from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth.models import User
from django.contrib import messages
from django.contrib.auth import authenticate, login, logout, update_session_auth_hash
from django.contrib.auth.decorators import login_required
from .forms import ProfileForm, ResultForm, DepartmentForm, StreamForm, CourseForm, StreamSelectForm, FeeForm
from .models import Profile, Student, Result, Department, Stream, Fee, Course
import logging

logger = logging.getLogger(__name__)
logging.basicConfig(level=logging.DEBUG)

def home(request):
    return render(request, "home.html")

def register(request):
    if request.method == 'POST':
        first_name = request.POST['first_name']
        last_name = request.POST['last_name']
        username = request.POST['username']
        email = request.POST['email']
        password = request.POST['password']
        confirm_password = request.POST['confirm_password']
        serial_number = request.POST['serial_number']
        enrollment_number = request.POST['enrollment_number']
        contact_number = request.POST['contact_number']
        age = request.POST['age']
        address = request.POST['address']
        profile_photo = request.FILES.get('profile_photo')
        role = request.POST.get('role', 'student')  # Default to student if not specified
        if password != confirm_password:
            messages.info(request, 'Passwords do not match')
            return redirect('register')
        if User.objects.filter(username=username).exists():
            messages.info(request, 'Username already exists')
            return redirect('register')
        elif User.objects.filter(email=email).exists():
            messages.info(request, 'Email already registered')
            return redirect('register')
        elif Student.objects.filter(enrollmentno=enrollment_number).exists():
            messages.info(request, 'Enrollment number already exists')
            return redirect('register')
        user = User.objects.create_user(
            username=username,
            password=password,
            email=email,
            first_name=first_name,
            last_name=last_name
        )
        user.is_superuser = (role == 'staff')  # Set is_superuser for staff
        user.save()
        Student.objects.create(
            user=user,
            srno=serial_number,
            enrollmentno=enrollment_number,
            first_name=first_name,
            last_name=last_name,
            contact_number=contact_number,
            age=age,
            address=address,
            profile_photo=profile_photo
        )
        login(request, user)
        messages.success(request, 'Registration successful!')
        return redirect('login_user')
    return render(request, "register.html")

def login_user(request):
    if request.method == 'POST':
        username = request.POST.get('username')
        password = request.POST.get('password')
        role = request.POST.get('role')  # Get the selected role
        user = authenticate(request, username=username, password=password)
        if user is not None:
            # Check if the role matches the user's is_superuser status
            if (role == 'staff' and user.is_superuser) or (role == 'student' and not user.is_superuser):
                login(request, user)
                request.session['user_role'] = role  # Store role in session
                next_url = request.GET.get('next', 'dashboard')
                return redirect(next_url)
            else:
                messages.error(request, 'Role does not match user permissions')
        else:
            messages.error(request, 'Invalid username or password')
        return redirect('login_user')
    return render(request, "login.html")

def logout_user(request):
    if request.method == "POST":
        logout(request)
        messages.success(request, "You have been logged out.")
    return redirect('home')

@login_required(login_url='login_user')
def dashboard(request):
    students = Student.objects.select_related('user').all()
    return render(request, 'dashboard.html', {'students': students})

@login_required(login_url='login_user')
def profile(request):
    user = request.user
    try:
        profile = user.profile
    except:
        profile = Profile.objects.create(user=user)
    if request.method == 'POST':
        form = ProfileForm(request.POST, request.FILES, instance=profile)
        if form.is_valid():
            user.username = form.cleaned_data['username']
            user.email = form.cleaned_data['email']
            user.save()
            form.save()
            messages.success(request, 'Profile updated successfully.')
            return redirect('profile')
    else:
        form = ProfileForm(instance=profile, initial={
            'username': user.username,
            'email': user.email,
        })
    return render(request, 'profile.html', {
        'form': form,
        'profile': profile,
        'user': user,
    })

@login_required(login_url='login_user')
def student_list(request):
    students = Student.objects.select_related('user').all()
    return render(request, 'student_list.html', {'students': students})

@login_required(login_url='login_user')
def student_detail(request, srno):
    student = get_object_or_404(Student, srno=srno)
    if request.method == 'POST':
        if not request.user.is_superuser:
            messages.error(request, 'Only super admins can update student details.')
            return redirect('student_detail', srno=srno)
        
        profile_photo = request.FILES.get('profile_photo')
        if profile_photo:
            student.profile_photo = profile_photo
            student.save()
            messages.success(request, 'Profile photo updated successfully!')
        return redirect('student_detail', srno=srno)
    return render(request, 'student_detail.html', {'student': student})

@login_required(login_url='login_user')
def result(request):
    if request.method == 'POST':
        if not request.user.is_superuser:
            messages.error(request, 'Only super admins can upload results.')
            return redirect('result')
        
        form = ResultForm(request.POST)
        if form.is_valid():
            form.save()
            messages.success(request, 'Result uploaded successfully!')
            return redirect('result')
        else:
            messages.error(request, 'Error uploading result. Please check the form.')
    else:
        form = ResultForm()
    results = Result.objects.all()
    context = {
        'form': form,
        'results': results,
        'title': 'Student Results'
    }
    return render(request, 'result.html', context)

@login_required
def delete_result(request, result_id):
    try:
        result = Result.objects.get(id=result_id)
    except Result.DoesNotExist:
        messages.error(request, f"Result with ID {result_id} does not exist.")
        return redirect("results")
    if request.method == "POST":
        result.delete()
        messages.success(request, "Result deleted successfully.")
        return redirect("results")
    return render(request, "confirm_delete_result.html", {"result": result})

@login_required(login_url='login_url')
def manage_department(request):
    departments = Department.objects.all()
    total_students = sum(dept.student_count for dept in departments)
    form = DepartmentForm(request.POST or None)
    if request.method == 'POST':
        if not request.user.is_superuser:
            messages.error(request, 'Only super admins can manage departments.')
            return redirect('manage_department')
        
        if form.is_valid():
            department = form.save()
            logger.info(f"Department saved: {department.name}")
            messages.success(request, f'Department "{department.name}" created successfully!')
            return redirect('manage_department')
    return render(request, 'manage_department.html', {
        'departments': departments,
        'form': form,
        'total_students': total_students,
    })

@login_required(login_url='login_user')
def department_detail(request, pk):
    department = get_object_or_404(Department, pk=pk)
    return render(request, 'department_detail.html', {'department': department})

@login_required(login_url='login_user')
def manage_stream(request):
    stream = None
    department = None
    courses = []
    success_message = None
    error_message = None
    show_stream_select_errors = False
    course_form = CourseForm()
    stream_select_form = StreamSelectForm(request.POST or None)
    stream_form = StreamForm(request.POST or None)
    departments = Department.objects.all()
    streams = Stream.objects.all()
    stream_id = request.session.get('stream_id')
    if request.method == 'POST':
        if not request.user.is_superuser:
            messages.error(request, 'Only super admins can manage streams.')
            return redirect('manage_stream')
        
        if request.POST.get('form_type') == 'course':
            try:
                stream = Stream.objects.get(id=request.POST.get('stream_id'))
                course_form = CourseForm(request.POST)
                if course_form.is_valid():
                    course = course_form.save(commit=False)
                    course.stream = stream
                    course.save()
                    success_message = f'Course "{course.name}" added successfully!'
                    course_form = CourseForm()
                    courses = stream.courses.all()
                    return redirect('manage_stream')
                else:
                    error_message = "Failed to add course. Please check the form."
            except Stream.DoesNotExist:
                error_message = "Stream not found."
        elif request.POST.get('form_type') == 'stream_select':
            if stream_select_form.is_valid():
                selected_stream = stream_select_form.cleaned_data.get('stream')
                if selected_stream:
                    stream = selected_stream
                    request.session['stream_id'] = stream.id
                    courses = stream.courses.all()
                    return redirect('manage_stream')
                else:
                    error_message = "Please select a stream to load."
                    show_stream_select_errors = True
            else:
                error_message = "Invalid stream selection."
                show_stream_select_errors = True
        elif request.POST.get('form_type') == 'stream_add':
            if stream_form.is_valid():
                stream = stream_form.save(commit=False)
                stream.department_id = request.POST.get('department')
                stream.save()
                request.session['stream_id'] = stream.id
                success_message = f'Stream "{stream.name}" added successfully!'
                return redirect('manage_stream')
            else:
                error_message = "Failed to add stream. Please check the form."
    if stream_id:
        try:
            stream = Stream.objects.get(id=stream_id)
            courses = stream.courses.all()
        except Stream.DoesNotExist:
            error_message = "Stream not found."
    return render(request, 'manage_stream.html', {
        'course_form': course_form,
        'stream_select_form': stream_select_form,
        'stream_form': stream_form,
        'stream': stream,
        'department': department,
        'courses': courses,
        'departments': departments,
        'streams': streams,
        'success_message': success_message,
        'error_message': error_message,
        'show_stream_select_errors': show_stream_select_errors,
    })

@login_required(login_url='login_user')
def fees_view(request):
    fees = Fee.objects.select_related('student').all()
    form = FeeForm()
    return render(request, 'fees.html', {'fees': fees, 'form': form})

@login_required(login_url='login_user')
def student_results(request):
    results = Result.objects.all()
    form = ResultForm()
    return render(request, 'results.html', {'results': results, 'form': form})

def department():
    pass

@login_required(login_url='login_user')
def results_view(request):
    if request.method == 'POST':
        if not request.user.is_superuser:
            messages.error(request, 'Only super admins can upload results.')
            return redirect('results')
        
        form = ResultForm(request.POST)
        if form.is_valid():
            form.save()
            messages.success(request, 'Result uploaded successfully!')
            return redirect('results')
        else:
            messages.error(request, 'Error uploading result. Please check the form.')
    else:
        form = ResultForm()
    results = Result.objects.all()
    return render(request, 'results.html', {'form': form, 'result': results})

def attendance(request):
    students = Student.objects.filter(srno__isnull=False).all()
    all_users = User.objects.all()
    logger.debug(f"Rendering attendance with {len(all_users)} users")
    return render(request, 'attendance.html', {'students': students, 'all_users': all_users})

def update_attendance(request, srno):
    if request.method == 'POST':
        try:
            student = Student.objects.get(srno=srno)
            student.present = int(request.POST.get('present', 0))
            student.absent = int(request.POST.get('absent', 0))
            if student.present < 0 or student.absent < 0:
                messages.error(request, 'Present and Absent values cannot be negative.')
            else:
                student.save()
                messages.success(request, 'Attendance updated successfully.')
        except Student.DoesNotExist:
            messages.error(request, 'Student not found.')
        except ValueError:
            messages.error(request, 'Invalid data provided.')
    return redirect('attendance')

def delete_attendance(request, srno):
    if request.method == 'POST' and request.user.is_superuser:
        try:
            student = Student.objects.get(srno=srno)
            student.delete()
            messages.success(request, 'Attendance record deleted successfully.')
        except Student.DoesNotExist:
            messages.error(request, 'Student record not found.')
    return redirect('attendance')

def add_attendance(request):
    if request.method == 'POST' and request.user.is_superuser:
        logger.debug(f"POST data: {request.POST}")
        user_id = request.POST.get('user_id')
        enrollmentno = request.POST.get('enrollmentno')
        first_name = request.POST.get('first_name')
        last_name = request.POST.get('last_name')
        course1 = request.POST.get('course1', '')
        course2 = request.POST.get('course2', '')
        course3 = request.POST.get('course3', '')
        present = int(request.POST.get('present', 0))
        absent = int(request.POST.get('absent', 0))
        logger.debug(f"Parsed data: user_id={user_id}, enrollmentno={enrollmentno}, first_name={first_name}, last_name={last_name}")
        if present < 0 or absent < 0:
            messages.error(request, 'Present and Absent values cannot be negative.')
        elif not user_id or not enrollmentno or not first_name or not last_name:
            messages.error(request, 'User, Enrollment No, First Name, and Last Name are required.')
        else:
            try:
                user = User.objects.get(id=user_id)
                logger.debug(f"Found user: {user.username}")
                Student.objects.create(
                    user=user,
                    enrollmentno=enrollmentno,
                    first_name=first_name,
                    last_name=last_name,
                    course1=course1,
                    course2=course2,
                    course3=course3,
                    present=present,
                    absent=absent
                )
                messages.success(request, 'Student added successfully.')
            except User.DoesNotExist:
                logger.error(f"User with id {user_id} not found")
                messages.error(request, 'Selected user does not exist.')
            except Exception as e:
                logger.error(f"Error adding student: {str(e)}")
                messages.error(request, f'Error adding student: {str(e)}')
    return redirect('attendance')

def is_authenticated(user):
    return user.is_authenticated

@login_required(login_url='login_user')
def attendance_view(request):
    if request.user.is_superuser:
        students = Student.objects.all()
        user_attendance = None
    else:
        user = request.user
        logger.debug(f"Checking attendance for user: {user.username}, ID: {user.id}")
        user_attendance = Student.objects.filter(user=user).first()
        if not user_attendance:
            logger.debug("No match with 'user' field, trying 'user_id'")
            user_attendance = Student.objects.filter(user_id=user.id).first()
        if not user_attendance:
            logger.debug(f"No attendance record found for user_id {user.id}")
            all_students = Student.objects.all()
            for s in all_students:
                logger.debug(f"Existing student: SRNO {s.srno}, user_id {s.user_id}")
        else:
            logger.debug(f"Found attendance: {user_attendance}")
        students = []
    context = {
        'students': students,
        'user_attendance': user_attendance,
        'all_users': User.objects.all() if request.user.is_superuser else [],
    }
    return render(request, 'student_attendance.html', context)

def delete_department(request, dept_id):
    if request.user.is_superuser:
        department = get_object_or_404(Department, id=dept_id)
        department.delete()
        messages.success(request, "Department deleted successfully!")
    else:
        messages.error(request, "You are not authorized to delete departments.")
    return redirect("manage_department")

def delete_stream(request, stream_id):
    if request.user.is_superuser:
        stream = get_object_or_404(Stream, id=stream_id)
        stream.delete()
        messages.success(request, "Stream deleted successfully.")
    else:
        messages.error(request, "Not authorized to delete streams.")
    return redirect("manage_stream")

def delete_course(request, course_id):
    if request.user.is_superuser:
        course = get_object_or_404(Course, id=course_id)
        course.delete()
        messages.success(request, "Course deleted successfully.")
    else:
        messages.error(request, "Not authorized to delete courses.")
    return redirect("manage_stream")

@login_required(login_url='login_user')
def fees_records(request):
    fees = Fee.objects.select_related('student').all()
    if request.method == 'POST':
        if not request.user.is_superuser:
            messages.error(request, 'Only super admins can add fee records.')
            return redirect('fees_records')
        form = FeeForm(request.POST)
        if form.is_valid():
            form.save()
            messages.success(request, 'Fee record added successfully!')
            return redirect('fees_records')
        else:
            messages.error(request, 'Please correct the errors below.')
    else:
        form = FeeForm()
    return render(request, 'fees.html', {'fees': fees, 'form': form})

@login_required
def edit_fee(request, fee_id):
    fee = get_object_or_404(Fee, id=fee_id)
    if not request.user.is_superuser:
        messages.error(request, "Only admins can edit fee records.")
        return redirect("fees_records")
    form = FeeForm(request.POST or None, instance=fee)
    if request.method == "POST":
        if form.is_valid():
            form.save()
            messages.success(request, "Fee record updated successfully.")
            return redirect("fees_records")
        else:
            messages.error(request, "Error updating fee record.")
    return render(request, "edit_fee.html", {"form": form, "fee": fee})

@login_required
def delete_fee(request, fee_id):
    fee = get_object_or_404(Fee, id=fee_id)
    if not request.user.is_superuser:
        messages.error(request, "Only admins can delete fee records.")
        return redirect("fees_records")
    if request.method == "POST":
        fee.delete()
        messages.success(request, "Fee record deleted successfully.")
        return redirect("fees_records")
    return render(request, "confirm_delete.html", {"fee": fee})

@login_required
def courses_view(request):
    if request.method == 'POST':
        if not request.user.is_superuser:
            messages.error(request, 'Only super admins can add courses.')
            return redirect('courses')
        form_type = request.POST.get('form_type')
        if form_type == 'course':
            stream_id = request.POST.get('stream_id')
            stream = get_object_or_404(Stream, id=stream_id)
            form = CourseForm(request.POST)
            if form.is_valid():
                course = form.save(commit=False)
                course.stream = stream
                course.save()
                messages.success(request, 'Course added successfully.')
                return redirect('courses', stream_id=stream_id)
            else:
                messages.error(request, 'Error adding course. Please check the form.')
    else:
        stream_id = request.GET.get('stream_id')
        stream = get_object_or_404(Stream, id=stream_id) if stream_id else None
        department = stream.department if stream else None
        courses = Course.objects.filter(stream=stream) if stream else []
        form = CourseForm()
    context = {
        'stream': stream,
        'department': department,
        'courses': courses,
        'course_form': form,
    }
    return render(request, 'courses.html', context)

