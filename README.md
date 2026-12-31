# EduCore IT Institute – Website & Institute Management System

Django full-stack institute portal with public website, student registration/login, admissions, courses, subjects, enrollments, lessons, learning progress, assignments/submissions, MCQ quizzes/results, attendance, fees, certificates, notices, notifications, reports and Django Admin. The existing `core` app and `educore` project structure are retained.

## Requirements
- Python 3.10 or newer
- pip

## Windows setup (fresh installation)
Open Command Prompt or PowerShell inside the folder containing `manage.py` and run:

```bat
python -m venv env
env\Scripts\activate
python -m pip install --upgrade pip
pip install -r requirements.txt
python manage.py migrate
python manage.py seed_demo
python manage.py createsuperuser
python manage.py runserver
```

Open http://127.0.0.1:8000/ . Admin panel: http://127.0.0.1:8000/admin/ . Teacher sign-in: http://127.0.0.1:8000/teacher-login/ .

## If you are updating your existing project
1. Make a backup copy of your current `db.sqlite3` first.
2. Copy/merge the updated project files into your existing project folder; keep your existing `db.sqlite3` and `media` folder.
3. Activate your virtual environment and install requirements: `pip install -r requirements.txt`.
4. Run `python manage.py migrate` (do not delete the existing database).
5. Run `python manage.py seed_demo` if you want sample courses, subjects, assignments and quizzes.
6. Run `python manage.py runserver`.

The included `db.sqlite3` is an empty SQLite starter file; Django creates the full schema when `migrate` runs. Your own existing database should be backed up and preserved.

## Demo accounts
The seed command creates these local testing accounts:
- Student: `demo_student` / `Student@123`
- Teacher portal: `demo_teacher` / `Teacher@123` (use the Teacher Portal link or `/teacher-login/`; this demo teacher also has limited core-model staff permissions in Django Admin).

Create the main administrator yourself with `python manage.py createsuperuser`. Admin login now uses the same case-insensitive username backend as the website login. If an existing superuser password is not accepted, reset it from the project folder with `python manage.py changepassword YOUR_USERNAME`. Change demo passwords before any public deployment. New students can register through the website; they do not need a demo account.

## Roles and management
- Teacher: signs in through the separate Teacher Portal. The seeded demo teacher can access the faculty dashboard and permitted institute records.
- Student: self-registers and sees only their own enrolled courses, subjects, progress, submissions, quiz attempts, attendance, fee records and certificates.
- Teacher: role is assigned by a trusted administrator. Set `is_staff` if the teacher should also use Django Admin.
- Administrator/superuser: manages users, roles and all institute records through Django Admin.

## Database
SQLite is configured by default for local development. For deployment, install PostgreSQL, set `DB_ENGINE=postgresql`, `DB_NAME`, `DB_USER`, `DB_PASSWORD`, `DB_HOST` and `DB_PORT`, then run migrations against that database. The PostgreSQL driver is included in `requirements.txt`. Do not upload a local database containing real student records to public hosting.

## Seeded learning content
The `seed_demo` command creates 10 published courses. Each course has a single knowledge-check quiz with 10 MCQ questions, each with four options. Run the command after migrations to create or update the demo content.

## Modules included
Public pages; contact inquiries; admissions; profiles and role-aware portals; courses and subjects; enrollments; lessons and progress; assignments and submissions; MCQ quizzes and automatic results; attendance; fee records and payments; PDF certificates; notices and notifications; reports; Django Admin.

## Testing checklist
1. Register a new student and log in.
2. Browse a course and enroll.
3. Open the classroom and mark a lesson complete.
4. Attempt a quiz and check the automatic score.
5. Submit an assignment.
6. Check fee, attendance and certificate pages.
7. Submit an admission and contact form.
8. Log in as the demo teacher and review the staff portal.
9. Create a superuser and manage records in `/admin/`.
10. Sign in through `/teacher-login/` using the demo teacher credentials and confirm the teacher dashboard opens.

Course content, subject records, assignments, quiz questions, fees, attendance and certificates are managed through Django Admin in this version.
