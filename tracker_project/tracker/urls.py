from django.urls import path
from django.contrib.auth import views as auth_views
from . import views

urlpatterns = [
    # ------------------------
    # Public Pages
    # ------------------------
    path('', views.home, name='home'),
    path('home/', views.home, name='home'),
    path('about/', views.about, name='about'),
    path('contact/', views.contact, name='contact'),

    # ------------------------
    # Authentication
    # ------------------------
    path('login/', auth_views.LoginView.as_view(template_name='login.html'), name='login'),
    path('signup/', views.signup_view, name='signup'),
    path('logout/', auth_views.LogoutView.as_view(next_page='goodbye'), name='logout'),

    # ------------------------
    # Dashboard & Profile
    # ------------------------
    path('welcome/', views.welcome, name='welcome'),
    path('dashboard/', views.dashboard, name='dashboard'),
    path('profile/', views.profile_view, name='profile'),

    # ------------------------
    # History
    # ------------------------
    path('history/', views.history, name='history'),

    # Updated to use the existing history view (or remove if unnecessary)
    path('diary/history/', views.history, name='diary_history'),

    # ------------------------
    # Cycle Tracking
    # ------------------------
    path('add_cycle/', views.add_cycle, name='add_cycle'),
    path('add_flow_day/', views.add_flow_day, name='add_flow_day'),
    path('flow_day_json/', views.flow_day_json, name='flow_day_json'),
    path('cycles_json/', views.cycles_json, name='cycles_json'),

    # ------------------------
    # Symptoms
    # ------------------------
    path('add_symptom/', views.add_symptom, name='add_symptom'),
    path('symptom_json/', views.symptom_json, name='symptom_json'),

    # ------------------------
    # Cravings
    # ------------------------
    path('add_craving/', views.add_craving, name='add_craving'),

    # ------------------------
    # Diary
    # ------------------------
    path('diary/add/', views.add_diary, name='add_diary'),
    path('diary/edit/<int:entry_id>/', views.edit_diary, name='edit_diary'),
    path('diary/delete/<int:entry_id>/', views.delete_diary, name='delete_diary'),
    path('diary_entries_json/', views.diary_entries_json, name='diary_entries_json'),

    # ------------------------
    # Self-Care
    # ------------------------
    path('selfcare/', views.selfcare, name='selfcare'),
    path('selfcare/history/', views.selfcare_tracker, name='selfcare_tracker'),
    path('selfcare/edit/<int:entry_id>/', views.edit_selfcare, name='edit_selfcare'),
    path('selfcare/delete/<int:entry_id>/', views.delete_selfcare, name='delete_selfcare'),

    # ------------------------
    # Extras
    # ------------------------
    path('cycle-phases/', views.cycle_phases, name='cycle_phases'),
    path('wellness-update/', views.wellness_update, name='wellness_update'),
    path('goodbye/', views.goodbye, name='goodbye'),
]
