from django.urls import path
from . import views

urlpatterns = [
    path('', views.dashboard, name='dashboard'),
    path('register/', views.register_view, name='register'),
    path('login/', views.login_view, name='login'),
    path('logout/', views.logout_view, name='logout'),
    path('goal/add/', views.add_goal, name='add_goal'),
    path('partner/invite/', views.invite_partner, name='invite_partner'),
    path('partner/accept/<int:request_id>/', views.accept_request, name='accept_request'),
    path('partner/reject/<int:request_id>/', views.reject_request, name='reject_request'),
    path('goal/complete/<int:goal_id>/', views.complete_goal, name='complete_goal'),
    path('goal/fail/<int:goal_id>/', views.fail_goal, name='fail_goal'),
    path('goal/update/<int:goal_id>/', views.add_goal_update, name='add_goal_update'),
]
