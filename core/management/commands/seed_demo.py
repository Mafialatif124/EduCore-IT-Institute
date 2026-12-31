from django.core.management.base import BaseCommand
from django.contrib.auth.models import User, Permission
from django.utils.text import slugify
from django.utils import timezone
from datetime import timedelta
from core.models import (Profile, Course, Lesson, Subject, Quiz, Question, Assignment,
    Notice, Enrollment, FeeRecord, Attendance, Notification)

class Command(BaseCommand):
    help = 'Create repeatable demo users and learning content.'

    def handle(self, *args, **kwargs):
        teacher, _ = User.objects.get_or_create(username='demo_teacher', defaults={
            'email': 'teacher@example.com', 'first_name': 'Demo', 'last_name': 'Teacher', 'is_staff': True
        })
        teacher.is_staff = True
        teacher.set_password('Teacher@123')
        teacher.save()
        Profile.objects.update_or_create(user=teacher, defaults={'role': 'teacher', 'phone': '03000000000'})
        teacher.user_permissions.add(*Permission.objects.filter(content_type__app_label='core'))
        teacher.user_permissions.add(*Permission.objects.filter(content_type__app_label='auth', codename='view_user'))

        student, _ = User.objects.get_or_create(username='demo_student', defaults={
            'email': 'student@example.com', 'first_name': 'Demo', 'last_name': 'Student'
        })
        student.set_password('Student@123')
        student.save()
        Profile.objects.update_or_create(user=student, defaults={'role': 'student', 'phone': '03111111111'})

        data = [
            ('Web Development Fundamentals', 'Web Development', 'Learn HTML, CSS, JavaScript and responsive website development.', '10 weeks', 18000),
            ('Python Programming', 'Programming', 'Build problem-solving skills and practical Python applications.', '8 weeks', 15000),
            ('UI/UX Design Essentials', 'Design', 'Learn user research, wireframing and interface design principles.', '6 weeks', 12000),
            ('Database Management Systems', 'Computer Science', 'Understand relational databases, SQL queries and database design.', '8 weeks', 14000),
            ('Graphic Design with Canva & Photoshop', 'Creative Design', 'Create polished visual content, social media graphics and brand assets.', '6 weeks', 13000),
            ('Digital Marketing & SEO', 'Digital Marketing', 'Learn content strategy, search optimization, analytics and online campaigns.', '7 weeks', 13500),
            ('Mobile App Development', 'App Development', 'Explore mobile application concepts, interface design and app development workflows.', '10 weeks', 22000),
            ('Cybersecurity Fundamentals', 'Cybersecurity', 'Understand digital safety, network security principles and responsible security practices.', '8 weeks', 19000),
            ('Data Science & Analytics', 'Data Science', 'Work with datasets, Python analysis, visualization and introductory statistics.', '10 weeks', 21000),
            ('Computer Networking', 'Networking', 'Learn network fundamentals, protocols, addressing and practical troubleshooting.', '8 weeks', 16000),
        ]
        for title, category, description, duration, fee in data:
            course, _ = Course.objects.get_or_create(slug=slugify(title), defaults={
                'title': title, 'category': category, 'description': description,
                'duration': duration, 'fee': fee, 'instructor': teacher, 'published': True
            })
            course.instructor = teacher
            course.save(update_fields=['instructor'])
            for code, subject_title in [('BAS101', 'Foundations and Concepts'), ('PRC102', 'Practical Lab')]:
                Subject.objects.get_or_create(code=f'{slugify(course.title)[:12].upper()}-{code}', defaults={
                    'title': f'{subject_title} - {course.title}', 'description': f'Core theory and practice for {course.title}.',
                    'course': course, 'instructor': teacher
                })
            if not course.lessons.exists():
                for index, lesson_title in enumerate(['Introduction and learning goals', 'Core concepts and tools', 'Hands-on practical session'], 1):
                    Lesson.objects.create(course=course, title=lesson_title, description='Study the lesson material and complete the practical activity.', order=index)
            assignment, _ = Assignment.objects.get_or_create(course=course, title=f'{course.title} - Practical Task', defaults={
                'instructions': 'Create a small practical exercise based on the lessons and explain the main steps.',
                'due_date': timezone.localdate() + timedelta(days=14)
            })
            quiz, _ = Quiz.objects.get_or_create(course=course, title=f'{course.title} Knowledge Check', defaults={'description': 'A 10-question MCQ quiz to review the course basics.'})
            quiz.description = 'A 10-question MCQ quiz to review the course basics.'
            quiz.save(update_fields=['description'])

            # Deterministically replace ALL previous quiz questions on every seed run.
            # This prevents old rows from remaining alongside the required 10 MCQs.
            quiz.questions.all().delete()

            question_sets = {
                'Web Development Fundamentals': [
                    ('Which language gives a web page its basic structure?', 'HTML', 'CSS', 'JavaScript', 'SQL', 'A'),
                    ('Which technology is mainly used to style a web page?', 'Python', 'CSS', 'SQLite', 'Django', 'B'),
                    ('Which HTML element creates a hyperlink?', '<link>', '<a>', '<href>', '<url>', 'B'),
                    ('Which CSS property changes text colour?', 'font-style', 'background', 'color', 'text-size', 'C'),
                    ('Which symbol starts an ID selector in CSS?', '.', '#', '*', '@', 'B'),
                    ('Which language adds interactivity to web pages?', 'JavaScript', 'HTML', 'SQL', 'XML', 'A'),
                    ('Which HTML element is used for the largest heading?', '<h6>', '<head>', '<heading>', '<h1>', 'D'),
                    ('Which CSS layout system is designed for one-dimensional layouts?', 'Flexbox', 'SQL', 'DOM', 'JSON', 'A'),
                    ('What does responsive design help a website do?', 'Run without a browser', 'Adapt to different screen sizes', 'Remove all images', 'Replace HTML', 'B'),
                    ('Which attribute provides alternative text for an image?', 'src', 'href', 'alt', 'class', 'C'),
                ],
                'Python Programming': [
                    ('Which keyword is used to define a function in Python?', 'function', 'def', 'fun', 'define', 'B'),
                    ('Which data type stores True or False?', 'str', 'int', 'bool', 'list', 'C'),
                    ('Which symbol is used for a single-line comment?', '//', '#', '/*', '--', 'B'),
                    ('Which collection stores items in an ordered, changeable sequence?', 'tuple', 'set', 'list', 'frozenset', 'C'),
                    ('What is the result of 3 ** 2 in Python?', '5', '6', '8', '9', 'D'),
                    ('Which loop is commonly used to iterate over a sequence?', 'repeat', 'for', 'switch', 'case', 'B'),
                    ('Which method adds an item to the end of a list?', 'push()', 'insert_end()', 'append()', 'add_last()', 'C'),
                    ('Which built-in function displays output?', 'input()', 'print()', 'show()', 'writeout()', 'B'),
                    ('What does len([4, 7, 9]) return?', '2', '3', '4', '9', 'B'),
                    ('Which block handles an exception in Python?', 'catch', 'error', 'except', 'final', 'C'),
                ],
                'UI/UX Design Essentials': [
                    ('What does UX stand for?', 'User Experience', 'Universal XML', 'User Extension', 'Unique Example', 'A'),
                    ('What is a wireframe mainly used for?', 'Writing backend code', 'Planning a screen layout', 'Compressing images', 'Testing a server', 'B'),
                    ('Which principle helps make interface elements feel consistent?', 'Random spacing', 'Consistency', 'Hidden navigation', 'Unrelated colours', 'B'),
                    ('What is a prototype?', 'A testable model of a design', 'A database backup', 'A final invoice', 'A programming language', 'A'),
                    ('Which activity helps understand users’ needs?', 'User research', 'Guessing', 'Ignoring feedback', 'Removing navigation', 'A'),
                    ('What does accessibility aim to improve?', 'Use by people with different abilities', 'Animation speed only', 'File size only', 'Screen brightness', 'A'),
                    ('Which colour combination usually improves text readability?', 'Low contrast', 'Similar foreground and background', 'Strong sufficient contrast', 'Random colours', 'C'),
                    ('What is a call-to-action button intended to do?', 'Guide users toward an action', 'Decorate the footer only', 'Store passwords', 'Resize the browser', 'A'),
                    ('Which method gathers feedback from users interacting with a design?', 'Usability testing', 'Code minification', 'Data encryption', 'File conversion', 'A'),
                    ('What should navigation labels be?', 'Clear and understandable', 'Unrelated and vague', 'Hidden by default', 'Extremely long', 'A'),
                ],
                'Database Management Systems': [
                    ('What does DBMS stand for?', 'Data Backup Main Service', 'Database Management System', 'Digital Base Machine Setup', 'Database Memory Source', 'B'),
                    ('Which language is commonly used to query relational databases?', 'HTML', 'CSS', 'SQL', 'HTTP', 'C'),
                    ('What uniquely identifies each row in a table?', 'Foreign key', 'Primary key', 'Duplicate key', 'Null value', 'B'),
                    ('Which SQL command retrieves data?', 'SELECT', 'REMOVE', 'CHANGE', 'FETCHALL', 'A'),
                    ('Which clause filters rows in a query?', 'ORDER BY', 'GROUP BY', 'WHERE', 'JOIN', 'C'),
                    ('What is a foreign key used for?', 'To link related tables', 'To style a table', 'To encrypt a database', 'To sort a file', 'A'),
                    ('Which SQL command adds a new row?', 'UPDATE', 'INSERT', 'ALTER', 'DROP', 'B'),
                    ('What is database normalization intended to reduce?', 'Data redundancy', 'Data accuracy', 'Table relationships', 'Query language', 'A'),
                    ('Which command changes existing records?', 'CREATE', 'UPDATE', 'SELECT', 'GRANT', 'B'),
                    ('Which SQL clause sorts query results?', 'HAVING', 'WHERE', 'ORDER BY', 'VALUES', 'C'),
                ],
            }
            questions = question_sets.get(course.title, [
                ('Which activity is part of a structured technology project?', 'Planning requirements', 'Ignoring users', 'Removing documentation', 'Skipping testing', 'A'),
                ('Why is data validation useful?', 'It improves data quality', 'It deletes all records', 'It replaces backups', 'It disables security', 'A'),
                ('Which practice helps protect an online account?', 'Sharing passwords', 'Using a strong unique password', 'Reusing public passwords', 'Turning off updates', 'B'),
                ('What is the purpose of testing?', 'To find defects', 'To hide errors', 'To remove requirements', 'To avoid feedback', 'A'),
                ('Which file format is commonly used for structured tabular data?', 'CSV', 'MP3', 'PNG', 'MP4', 'A'),
                ('What does a backup provide?', 'A recoverable copy of data', 'A faster monitor', 'A new keyboard', 'A larger screen', 'A'),
                ('Which is a good teamwork practice?', 'Clear communication', 'Keeping all changes secret', 'Avoiding planning', 'Ignoring reviews', 'A'),
                ('What should documentation explain?', 'How a system is used', 'Only the screen colour', 'Unrelated topics', 'Personal passwords', 'A'),
                ('Which approach helps solve complex tasks?', 'Breaking them into smaller steps', 'Guessing without checking', 'Skipping analysis', 'Changing goals randomly', 'A'),
                ('What is the benefit of regular software updates?', 'Security and stability improvements', 'Guaranteed data loss', 'Removing all features', 'Disabling the network', 'A'),
            ])
            for q, a, b, c, d, correct in questions:
                Question.objects.create(quiz=quiz, text=q, option_a=a, option_b=b, option_c=c, option_d=d, correct=correct)
            Enrollment.objects.get_or_create(student=student, course=course)
            FeeRecord.objects.get_or_create(student=student, course=course, defaults={'amount': fee, 'paid': 0, 'due_date': timezone.localdate() + timedelta(days=30)})
            Attendance.objects.get_or_create(student=student, course=course, date=timezone.localdate(), defaults={'present': True, 'remarks': 'Demo attendance record'})

        for title, body in [
            ('Admissions are open', 'Applications are now being accepted for upcoming training batches.'),
            ('Welcome to EduCore', 'Explore practical courses and start building your skills.'),
        ]:
            Notice.objects.get_or_create(title=title, defaults={'body': body, 'published': True})
        Notification.objects.get_or_create(user=student, title='Welcome to EduCore', defaults={'message': 'Your demo student account is ready.'})

        self.stdout.write(self.style.SUCCESS('Demo data is ready.'))
        self.stdout.write('Demo student: demo_student / Student@123')
        self.stdout.write('Demo teacher (staff portal + Django admin): demo_teacher / Teacher@123')
        self.stdout.write('Create your own administrator with: python manage.py createsuperuser')
