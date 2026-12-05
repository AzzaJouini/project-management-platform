from django.urls import path
from . import views

app_name = 'projects'

urlpatterns = [
    # Landing
    path('', views.home, name='home'),
    # Auth
    path('login/', views.login_view, name='login'),
    path('logout/', views.logout_view, name='logout'),
    path('register/', views.register_view, name='register'),
    # Projects
    path('projects/', views.project_list, name='project_list'),
    path('projects/create/', views.project_create, name='project_create'),
    path('projects/<int:pk>/', views.project_detail, name='project_detail'),
    path('projects/<int:pk>/delete/', views.project_delete, name='project_delete'),
    # Members
    path('projects/<int:pk>/add-member/', views.add_member, name='add_member'),
    path('projects/<int:pk>/remove-member/<int:user_id>/', views.remove_member, name='remove_member'),
    # Tasks
    path('projects/<int:pk>/tasks/create/', views.task_create, name='task_create'),
    path('projects/<int:pk>/tasks/<int:task_id>/status/', views.task_update_status, name='task_update_status'),
    path('projects/<int:pk>/tasks/<int:task_id>/delete/', views.task_delete, name='task_delete'),
]