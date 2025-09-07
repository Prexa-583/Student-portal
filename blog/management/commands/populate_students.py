from django.core.management.base import BaseCommand
from django.contrib.auth.models import User
from blog.models import Student

class Command(BaseCommand):
    help = 'Populate students with user and student records'

    def handle(self, *args, **kwargs):
        student_data_list = [
            {
                'username': 'nitu',
                'email': 'nitu@example.com',
                'password': 'password123',
                'first_name': 'Nitu',
                'last_name': 'Patel',
                'enrollmentno': '23C46020',
                'course1': 'Python',
                'course2': 'c++',
                'course3': 'java',
                'present': 20,
                'absent': 15
            },
            {
                'username': 'parth',
                'email': 'parth@example.com',
                'password': '12345',
                'first_name': 'Parth',
                'last_name': 'Kodwani',
                'enrollmentno': '23C46008',
                'course1': 'Python',
                'course2': 'c++',
                'course3': 'java',
                'present': 49,
                'absent': 45
            },
        ]

        for data in student_data_list:
            # Create or get user
            user, created = User.objects.get_or_create(
                username=data['username'],
                defaults={
                    'email': data['email'],
                    'first_name': data['first_name'],
                    'last_name': data['last_name'],
                }
            )
            if created:
                user.set_password(data['password'])
                user.save()
                self.stdout.write(f"✅ User '{data['username']}' created.")
            else:
                self.stdout.write(f"ℹ️ User '{data['username']}' already exists. Skipping.")

            # Create student only if not already existing
            if not Student.objects.filter(user=user).exists():
                Student.objects.create(
                    user=user,
                    first_name=data['first_name'],
                    last_name=data['last_name'],
                    enrollmentno=data['enrollmentno'],
                    course1=data['course1'],
                    course2=data['course2'],
                    course3=data['course3'],
                    present=data['present'],
                    absent=data['absent'],
                )
                self.stdout.write(f"✅ Student record for '{data['username']}' created.")
            else:
                self.stdout.write(f"ℹ️ Student record for '{data['username']}' already exists. Skipping.")

        self.stdout.write(self.style.SUCCESS('🎉 Successfully populated student data.'))
