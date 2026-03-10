from django.shortcuts import render, redirect
from django.contrib.auth import login, authenticate, logout
from django.contrib.auth.forms import UserCreationForm, AuthenticationForm
from django.contrib.auth.decorators import login_required
from .models import Partnership, Goal, Penalty, GoalUpdate
from .forms import GoalForm, PartnershipForm, GoalUpdateForm
from django.db.models import Q
from django.utils import timezone
from django.contrib.auth.models import User
from django.contrib import messages

def register_view(request):
    if request.method == 'POST':
        form = UserCreationForm(request.POST)
        if form.is_valid():
            user = form.save()
            login(request, user)
            return redirect('dashboard')
    else:
        form = UserCreationForm()
    return render(request, 'core/register.html', {'form': form})

def login_view(request):
    if request.method == 'POST':
        form = AuthenticationForm(data=request.POST)
        if form.is_valid():
            user = form.get_user()
            login(request, user)
            return redirect('dashboard')
    else:
        form = AuthenticationForm()
    return render(request, 'core/login.html', {'form': form})

def logout_view(request):
    logout(request)
    return redirect('login')

@login_required
def dashboard(request):
    goals = Goal.objects.filter(user=request.user).order_by('deadline')
    partnerships = Partnership.objects.filter(
        Q(sender=request.user) | Q(receiver=request.user),
        status='accepted'
    )
    
    # Simple logic to check for overdue goals and create penalties
    for goal in goals.filter(status='pending'):
        if goal.is_overdue():
            goal.status = 'failed'
            goal.save()
            # If partner exists, notify/penalty logic
            if goal.partner:
                Penalty.objects.create(goal=goal, paid_to=goal.partner)

    return render(request, 'core/dashboard.html', {
        'goals': goals,
        'partnerships': partnerships,
        'pending_requests': Partnership.objects.filter(receiver=request.user, status='pending'),
        'done_count': Goal.objects.filter(user=request.user, status='completed').count(),
        'penalty_count': Penalty.objects.filter(goal__user=request.user).count(),
        'penalty_total': Penalty.objects.filter(goal__user=request.user).count() * 20,
        'update_form': GoalUpdateForm()
    })

@login_required
def add_goal(request):
    if request.method == 'POST':
        form = GoalForm(request.POST, user=request.user)
        if form.is_valid():
            goal = form.save(commit=False)
            goal.user = request.user
            goal.save()
            messages.success(request, "Goal added successfully!")
            return redirect('dashboard')
    else:
        form = GoalForm(user=request.user)
    return render(request, 'core/add_goal.html', {'form': form})

@login_required
def invite_partner(request):
    if request.method == 'POST':
        form = PartnershipForm(request.POST)
        if form.is_valid():
            username = form.cleaned_data['username']
            try:
                receiver = User.objects.get(username=username)
                if receiver == request.user:
                    messages.error(request, "You cannot invite yourself!")
                else:
                    Partnership.objects.create(sender=request.user, receiver=receiver)
                    messages.success(request, f"Invitation sent to {username}!")
                    return redirect('dashboard')
            except User.DoesNotExist:
                messages.error(request, "User not found!")
    else:
        form = PartnershipForm()
    return render(request, 'core/invite_partner.html', {'form': form})

@login_required
def accept_request(request, request_id):
    partnership = Partnership.objects.get(id=request_id, receiver=request.user)
    partnership.status = 'accepted'
    partnership.save()
    messages.success(request, "Partner request accepted!")
    return redirect('dashboard')

@login_required
def reject_request(request, request_id):
    partnership = Partnership.objects.get(id=request_id, receiver=request.user)
    partnership.status = 'rejected'
    partnership.save()
    messages.warning(request, "Partner request rejected.")
    return redirect('dashboard')

@login_required
def complete_goal(request, goal_id):
    goal = Goal.objects.get(id=goal_id, user=request.user)
    goal.status = 'completed'
    goal.save()
    messages.success(request, f"Goal '{goal.title}' marked as completed!")
    return redirect('dashboard')

@login_required
def fail_goal(request, goal_id):
    goal = Goal.objects.get(id=goal_id, user=request.user)
    if goal.status == 'pending':
        goal.status = 'failed'
        goal.save()
        if goal.partner:
            Penalty.objects.create(goal=goal, paid_to=goal.partner)
            messages.warning(request, f"Goal '{goal.title}' failed. Penalty of 20 Rs logged for {goal.partner.username}.")
        else:
            messages.warning(request, f"Goal '{goal.title}' marked as failed.")
    return redirect('dashboard')

@login_required
def add_goal_update(request, goal_id):
    goal = Goal.objects.get(id=goal_id, user=request.user)
    if request.method == 'POST':
        form = GoalUpdateForm(request.POST)
        if form.is_valid():
            update = form.save(commit=False)
            update.goal = goal
            update.save()
            messages.success(request, f"Progress updated for '{goal.title}'!")
    return redirect('dashboard')
