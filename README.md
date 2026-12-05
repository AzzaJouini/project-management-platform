# Project Management Platform (Django)

A web platform for running team projects: create projects, add members, assign tasks, follow progress with a live progress bar, and keep a full **activity history** of who did what and when.

**Context:** Software Architecture course (Django framework), Semester 5 (2026–2027), Licence Business Computing (BI track), Esprit School of Business.

**My role:** planned as a team project, but I built all of it myself: data model, views, permissions, templates and testing.

**Stack:** Python · Django 6 · SQLite · Bootstrap 5 · Django authentication

![Project detail page](docs/screenshots/project_detail.png)

---

## Features

| Area | What it does |
|---|---|
| **Accounts** | Register, log in and log out (Django auth); all project pages require login |
| **Projects** | Create, view and delete projects; separate lists for *projects I own* and *projects I'm a member of*; summary cards (total projects, total tasks, completed tasks) |
| **Members** | The project owner adds and removes members; duplicates are blocked |
| **Tasks** | The owner creates tasks and assigns them to members; status moves through To Do → In Progress → Done |
| **Progress** | A progress bar per project (% of tasks done) |
| **History log** | Every action (project created, member added, task status changed, task deleted…) is recorded with its author and time |
| **Permissions** | Only the owner can add members, create or delete tasks, or delete the project; users get a clear message when an action isn't allowed |
| **Admin** | All models registered in the Django admin |

## Screenshots

| Home | My projects |
|---|---|
| ![](docs/screenshots/home.png) | ![](docs/screenshots/projects.png) |

*(Screenshots use demo data.)*

## Data model

- **Project:** name, description, owner, creation date
- **Membership:** links a user to a project (unique per user and project)
- **Task:** title, description, project, assignee, status
- **HistoryLog:** project, action, performed by, timestamp

## How to run

```bash
pip install -r requirements.txt
python manage.py migrate
python manage.py createsuperuser   # optional, for the admin site
python manage.py runserver
```

Then open http://127.0.0.1:8000. For a real deployment, set the `DJANGO_SECRET_KEY` environment variable and `DJANGO_DEBUG=False`.

## Project structure

```
pmp/                     Django settings and root URLs
projects/models.py       Project, Membership, Task, HistoryLog
projects/views.py        auth, projects, members, tasks, permissions, history logging
projects/forms.py        forms for projects, members and tasks
projects/templates/      Bootstrap 5 pages
```
