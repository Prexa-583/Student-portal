from django.urls import path
from . import views
from django.conf.urls.static import static
from django.conf import settings
from django.contrib.auth import views as auth_views

blog = 'blog'

urlpatterns = [
    path('student-results/', views.student_results, name='student_results'),
    path('dashboard/', views.dashboard, name='dashboard'),
    path('attendance/', views.attendance, name='attendance'),
    
    path('update-attendance/<int:srno>/', views.update_attendance, name='update_attendance'),
    path('delete-attendance/<int:srno>/', views.delete_attendance, name='delete_attendance'),
    path('add-attendance/', views.add_attendance, name='add_attendance'),
    path('results/', views.results_view, name='results'),
    path('delete_result/<int:result_id>/', views.delete_result, name='delete_result'),
    path('profile/', views.profile, name='profile'),
    path('student-list/', views.student_list, name='student_list'),
    path('student/<int:srno>/', views.student_detail, name='student_detail'),
    path('accounts/login/', auth_views.LoginView.as_view(), name='login1'),
    path('logout/', views.logout_user, name='logout_user'),
    path('login_user/', views.login_user, name='login_user'),
    path('register/', views.register, name='register'),
    path('department/', views.department, name='department'),
    path('department/<int:id>/', views.department_detail, name='department_detail'),
    path('manage/department/', views.manage_department, name='manage_department'),
    path("delete-department/<int:dept_id>/", views.delete_department, name="delete_department"),
    path('manage_stream/', views.manage_stream, name='manage_stream'),
    path("delete-stream/<int:stream_id>/", views.delete_stream, name="delete_stream"),
    path("delete-course/<int:course_id>/", views.delete_course, name="delete_course"),
    path("fees/", views.fees_records, name="fees_records"),
    path("fees/edit/<int:fee_id>/", views.edit_fee, name="edit_fee"),
    path("fees/delete/<int:fee_id>/", views.delete_fee, name="delete_fee"),
    path('courses/', views.courses_view, name='courses'),

    
    path('', views.home, name='home'),
] + static(settings.MEDIA_URL, document_root=settings.MEDIA_ROOT) + static(settings.STATIC_URL, document_root=settings.STATIC_ROOT)