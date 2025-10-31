from django.urls import path
from . import views
from django.contrib.auth import views as auth_views
from .views import LogoutViewPostOnly, LogoutViewAllowGet

app_name = 'tasks'

urlpatterns = [
    path('', views.TaskListView.as_view(), name='task-list'),
    path('task/add/', views.TaskCreateView.as_view(), name='task-add'),
    path('task/<int:pk>/edit/', views.TaskUpdateView.as_view(), name='task-edit'),
    path('task/<int:pk>/delete/', views.TaskDeleteView.as_view(), name='task-delete'),
    path('task/<int:pk>/toggle/', views.ToggleCompleteView.as_view(), name='task-toggle'),
    # auth: login/logout
    path('signup/', views.SignUpView.as_view(), name='signup'),
    path('login/', auth_views.LoginView.as_view(template_name='tasks/login.html'), name='login'),

    # tasks/urls.py

# For POST-only logout:
    path('logout/', LogoutViewPostOnly.as_view(), name='logout'),

# OR, for allow-GET logout (dev/test only):
# path('logout/', LogoutViewAllowGet.as_view(), name='logout'),
    path('profile/', views.ProfileView.as_view(), name='profile'),

]
