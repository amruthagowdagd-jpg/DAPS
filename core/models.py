from django.db import models
from django.contrib.auth.models import User
from django.utils import timezone

class Partnership(models.Model):
    STATUS_CHOICES = [
        ('pending', 'Pending'),
        ('accepted', 'Accepted'),
        ('rejected', 'Rejected'),
    ]
    sender = models.ForeignKey(User, related_name='sent_requests', on_delete=models.CASCADE)
    receiver = models.ForeignKey(User, related_name='received_requests', on_delete=models.CASCADE)
    status = models.CharField(max_length=10, choices=STATUS_CHOICES, default='pending')
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        unique_together = ('sender', 'receiver')

    def __str__(self):
        return f"{self.sender} -> {self.receiver} ({self.status})"

class Goal(models.Model):
    STATUS_CHOICES = [
        ('pending', 'Pending'),
        ('completed', 'Completed'),
        ('failed', 'Failed'),
    ]
    user = models.ForeignKey(User, related_name='goals', on_delete=models.CASCADE)
    partner = models.ForeignKey(User, related_name='partner_goals', on_delete=models.SET_NULL, null=True, blank=True)
    title = models.CharField(max_length=200)
    description = models.TextField(blank=True)
    deadline = models.DateTimeField()
    is_partner_goal = models.BooleanField(default=False)
    status = models.CharField(max_length=10, choices=STATUS_CHOICES, default='pending')
    penalty_paid = models.BooleanField(default=False)
    created_at = models.DateTimeField(auto_now_add=True)

    def is_overdue(self):
        return self.status == 'pending' and timezone.now() > self.deadline

    def __str__(self):
        return f"{self.title} ({self.user.username})"

class Penalty(models.Model):
    goal = models.OneToOneField(Goal, on_delete=models.CASCADE)
    amount = models.DecimalField(max_digits=10, decimal_places=2, default=20.00)
    paid_to = models.ForeignKey(User, on_delete=models.CASCADE)
    timestamp = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"Penalty for {self.goal.title} - {self.amount} to {self.paid_to.username}"

class GoalUpdate(models.Model):
    goal = models.ForeignKey(Goal, related_name='updates', on_delete=models.CASCADE)
    content = models.TextField()
    timestamp = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ['-timestamp']

    def __str__(self):
        return f"Update for {self.goal.title} at {self.timestamp}"
