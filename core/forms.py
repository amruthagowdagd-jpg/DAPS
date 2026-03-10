from django import forms
from .models import Goal, Partnership, GoalUpdate
from django.contrib.auth.models import User
from django.db.models import Q

class GoalForm(forms.ModelForm):
    class Meta:
        model = Goal
        fields = ['title', 'description', 'deadline', 'partner', 'is_partner_goal']
        widgets = {
            'deadline': forms.DateTimeInput(attrs={'type': 'datetime-local'}),
        }

    def __init__(self, *args, **kwargs):
        user = kwargs.pop('user', None)
        super().__init__(*args, **kwargs)
        if user:
            # Only show accepted partners in the dropdown
            partners = User.objects.filter(
                (Q(received_requests__sender=user) | Q(sent_requests__receiver=user)),
                (Q(received_requests__status='accepted') | Q(sent_requests__status='accepted'))
            ).distinct().exclude(id=user.id)
            self.fields['partner'].queryset = partners

class PartnershipForm(forms.Form):
    username = forms.CharField(label="Partner's Username")

class GoalUpdateForm(forms.ModelForm):
    class Meta:
        model = GoalUpdate
        fields = ['content']
        widgets = {
            'content': forms.Textarea(attrs={'rows': 2, 'placeholder': 'What have you done so far?'}),
        }
        labels = {
            'content': 'Update your progress'
        }
