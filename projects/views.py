from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth import login, logout
from django.contrib.auth.forms import UserCreationForm, AuthenticationForm
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from .models import Project, Membership, Task, HistoryLog
from .forms import ProjectForm, MemberForm, TaskForm


# ---------- AUTH VIEWS ----------

def register_view(request):
    if request.user.is_authenticated:
        return redirect('projects:project_list')
    if request.method == 'POST':
        form = UserCreationForm(request.POST)
        if form.is_valid():
            user = form.save()
            login(request, user)
            messages.success(request, f'Welcome {user.username}! Your account has been created.')
            return redirect('projects:project_list')
    else:
        form = UserCreationForm()
    return render(request, 'projects/register.html', {'form': form})


def login_view(request):
    if request.user.is_authenticated:
        return redirect('projects:project_list')
    if request.method == 'POST':
        form = AuthenticationForm(data=request.POST)
        if form.is_valid():
            user = form.get_user()
            login(request, user)
            messages.success(request, f'Welcome back, {user.username}!')
            return redirect('projects:project_list')
        else:
            messages.error(request, 'Invalid username or password.')
    else:
        form = AuthenticationForm()
    return render(request, 'projects/login.html', {'form': form})


def logout_view(request):
    logout(request)
    messages.success(request, 'You have been logged out.')
    return redirect('projects:login')


# ---------- LANDING PAGE ----------

def home(request):
    if request.user.is_authenticated:
        return redirect('projects:project_list')
    return render(request, 'projects/home.html')


# ---------- PROJECT VIEWS ----------

@login_required(login_url='/login/')
def project_list(request):
    owned = Project.objects.filter(created_by=request.user)
    member_of = Project.objects.filter(
        memberships__user=request.user
    ).exclude(created_by=request.user)
    total_projects = owned.count() + member_of.count()
    total_tasks = Task.objects.filter(project__in=owned).count()
    done_tasks = Task.objects.filter(project__in=owned, status='done').count()
    return render(request, 'projects/project_list.html', {
        'owned': owned,
        'member_of': member_of,
        'total_projects': total_projects,
        'total_tasks': total_tasks,
        'done_tasks': done_tasks,
    })


@login_required(login_url='/login/')
def project_create(request):
    if request.method == 'POST':
        form = ProjectForm(request.POST)
        if form.is_valid():
            project = form.save(commit=False)
            project.created_by = request.user
            project.save()
            HistoryLog.objects.create(
                project=project,
                action=f'Project "{project.name}" was created.',
                performed_by=request.user
            )
            messages.success(request, f'Project "{project.name}" created successfully!')
            return redirect('projects:project_detail', pk=project.pk)
    else:
        form = ProjectForm()
    return render(request, 'projects/project_form.html', {'form': form, 'title': 'Create Project'})


@login_required(login_url='/login/')
def project_detail(request, pk):
    project = get_object_or_404(Project, pk=pk)
    members = Membership.objects.filter(project=project)
    tasks = Task.objects.filter(project=project)
    history = HistoryLog.objects.filter(project=project)
    total_tasks = tasks.count()
    done_tasks = tasks.filter(status='done').count()
    progress = str(int((done_tasks / total_tasks) * 100)) + '%' if total_tasks > 0 else '0%'
    return render(request, 'projects/project_detail.html', {
        'project': project,
        'members': members,
        'tasks': tasks,
        'history': history,
        'progress': progress,
        'total_tasks': total_tasks,
        'done_tasks': done_tasks,
    })


@login_required(login_url='/login/')
def project_delete(request, pk):
    project = get_object_or_404(Project, pk=pk)
    if request.user != project.created_by:
        messages.error(request, 'You are not allowed to delete this project.')
        return redirect('projects:project_list')
    if request.method == 'POST':
        name = project.name
        project.delete()
        messages.success(request, f'Project "{name}" has been deleted.')
        return redirect('projects:project_list')
    return render(request, 'projects/project_confirm_delete.html', {'project': project})


# ---------- MEMBER VIEWS ----------

@login_required(login_url='/login/')
def add_member(request, pk):
    project = get_object_or_404(Project, pk=pk)
    if request.user != project.created_by:
        messages.error(request, 'Only the project owner can add members.')
        return redirect('projects:project_detail', pk=pk)
    if request.method == 'POST':
        form = MemberForm(request.POST)
        if form.is_valid():
            user = form.cleaned_data['user']
            if Membership.objects.filter(user=user, project=project).exists():
                messages.error(request, f'{user.username} is already a member.')
            elif user == project.created_by:
                messages.error(request, 'The project owner is already the creator.')
            else:
                Membership.objects.create(user=user, project=project)
                HistoryLog.objects.create(
                    project=project,
                    action=f'{user.username} was added as a member.',
                    performed_by=request.user
                )
                messages.success(request, f'{user.username} added successfully!')
            return redirect('projects:project_detail', pk=pk)
    else:
        form = MemberForm()
    return render(request, 'projects/member_form.html', {
        'form': form,
        'project': project
    })


@login_required(login_url='/login/')
def remove_member(request, pk, user_id):
    project = get_object_or_404(Project, pk=pk)
    if request.user != project.created_by:
        messages.error(request, 'Only the project owner can remove members.')
        return redirect('projects:project_detail', pk=pk)
    membership = get_object_or_404(Membership, project=project, user__id=user_id)
    username = membership.user.username
    membership.delete()
    HistoryLog.objects.create(
        project=project,
        action=f'{username} was removed from the project.',
        performed_by=request.user
    )
    messages.success(request, f'{username} removed successfully.')
    return redirect('projects:project_detail', pk=pk)


# ---------- TASK VIEWS ----------

@login_required(login_url='/login/')
def task_create(request, pk):
    project = get_object_or_404(Project, pk=pk)
    if request.user != project.created_by:
        messages.error(request, 'Only the project owner can add tasks.')
        return redirect('projects:project_detail', pk=pk)
    if request.method == 'POST':
        form = TaskForm(project, request.POST)
        if form.is_valid():
            task = form.save(commit=False)
            task.project = project
            task.save()
            HistoryLog.objects.create(
                project=project,
                action=f'Task "{task.title}" was created.',
                performed_by=request.user
            )
            messages.success(request, f'Task "{task.title}" created successfully!')
            return redirect('projects:project_detail', pk=pk)
    else:
        form = TaskForm(project)
    return render(request, 'projects/task_form.html', {
        'form': form,
        'project': project
    })


@login_required(login_url='/login/')
def task_update_status(request, pk, task_id):
    project = get_object_or_404(Project, pk=pk)
    task = get_object_or_404(Task, pk=task_id, project=project)
    if request.user != project.created_by and request.user != task.assigned_to:
        messages.error(request, 'You are not allowed to update this task.')
        return redirect('projects:project_detail', pk=pk)
    if request.method == 'POST':
        new_status = request.POST.get('status')
        if new_status in ['todo', 'in_progress', 'done']:
            old_status = task.get_status_display()
            task.status = new_status
            task.save()
            HistoryLog.objects.create(
                project=project,
                action=f'Task "{task.title}" status changed from "{old_status}" to "{task.get_status_display()}".',
                performed_by=request.user
            )
            messages.success(request, f'Task status updated to "{task.get_status_display()}".')
    return redirect('projects:project_detail', pk=pk)


@login_required(login_url='/login/')
def task_delete(request, pk, task_id):
    project = get_object_or_404(Project, pk=pk)
    task = get_object_or_404(Task, pk=task_id, project=project)
    if request.user != project.created_by:
        messages.error(request, 'Only the project owner can delete tasks.')
        return redirect('projects:project_detail', pk=pk)
    title = task.title
    task.delete()
    HistoryLog.objects.create(
        project=project,
        action=f'Task "{title}" was deleted.',
        performed_by=request.user
    )
    messages.success(request, f'Task "{title}" deleted.')
    return redirect('projects:project_detail', pk=pk)