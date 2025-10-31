from django.shortcuts import render

# Create your views here.
from django.shortcuts import redirect
from django.urls import reverse_lazy
from django.views.generic import ListView, CreateView, UpdateView, DeleteView, DetailView
from .models import Task
from .forms import TaskForm, SignUpForm
from django.contrib.auth.mixins import LoginRequiredMixin, UserPassesTestMixin
from django.contrib.auth import login
from django.views import View

class SignUpView(CreateView):
    form_class = SignUpForm
    template_name = 'tasks/signup.html'
    success_url = reverse_lazy('tasks:task-list')

    def form_valid(self, form):
        response = super().form_valid(form)
        # auto-login after signup
        login(self.request, self.object)
        return response

class TaskListView(LoginRequiredMixin, ListView):
    model = Task
    template_name = 'tasks/task_list.html'
    context_object_name = 'tasks'

    def get_queryset(self):
        return Task.objects.filter(user=self.request.user).order_by('completed', '-priority', 'due_date')

class TaskCreateView(LoginRequiredMixin, CreateView):
    model = Task
    form_class = TaskForm
    template_name = 'tasks/task_form.html'
    success_url = reverse_lazy('tasks:task-list')

    def form_valid(self, form):
        form.instance.user = self.request.user
        return super().form_valid(form)

class OwnerTestMixin(UserPassesTestMixin):
    def test_func(self):
        obj = self.get_object()
        return obj.user == self.request.user

class TaskUpdateView(LoginRequiredMixin, OwnerTestMixin, UpdateView):
    model = Task
    form_class = TaskForm
    template_name = 'tasks/task_form.html'
    success_url = reverse_lazy('tasks:task-list')

class TaskDeleteView(LoginRequiredMixin, OwnerTestMixin, DeleteView):
    model = Task
    template_name = 'tasks/task_confirm_delete.html'
    success_url = reverse_lazy('tasks:task-list')

# Optional quick toggle completion view (POST)
from django.views.decorators.http import require_POST
from django.utils.decorators import method_decorator
from django.http import HttpResponseRedirect

class ToggleCompleteView(LoginRequiredMixin, View):
    def post(self, request, pk):
        task = Task.objects.get(pk=pk, user=request.user)
        task.completed = not task.completed
        task.save()
        return HttpResponseRedirect(request.META.get('HTTP_REFERER', '/'))


# tasks/views.py
from django.contrib.auth import logout
from django.shortcuts import redirect
from django.views.decorators.http import require_POST
from django.utils.decorators import method_decorator
from django.views import View

# Option A: require POST (recommended)
@method_decorator(require_POST, name='dispatch')
class LogoutViewPostOnly(View):
    def post(self, request):
        logout(request)
        return redirect('tasks:login')

# Option B: allow GET and POST (convenient for testing)
class LogoutViewAllowGet(View):
    def post(self, request):
        logout(request)
        return redirect('tasks:login')
    def get(self, request):
        # optional: log out on GET too
        logout(request)
        return redirect('tasks:login')

from django.contrib.auth.decorators import login_required
from django.utils.decorators import method_decorator
from django.utils import timezone
from django.views.generic import TemplateView
from .models import Task

@method_decorator(login_required, name='dispatch')
class ProfileView(TemplateView):
    template_name = 'tasks/profile.html'

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        user = self.request.user
        tasks = Task.objects.filter(user=user)

        total = tasks.count()
        completed = tasks.filter(completed=True).count()
        pending = tasks.filter(completed=False).count()
        overdue = tasks.filter(due_date__lt=timezone.now().date(), completed=False).count()

        context.update({
            'total_tasks': total,
            'completed_tasks': completed,
            'pending_tasks': pending,
            'overdue_tasks': overdue,
            'completion_rate': round((completed / total) * 100, 2) if total > 0 else 0,
        })
        return context
