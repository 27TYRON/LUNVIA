from django.shortcuts import render, redirect, get_object_or_404
from django.contrib import messages
from django.contrib.auth.decorators import login_required
from django.contrib.auth.forms import UserCreationForm
from django.contrib.auth import login
from django.http import JsonResponse

from .models import (
    Cycle, Symptom, Profile, FlowDay, Craving,
    DiaryEntry, SelfCareEntry, GoodbyeNote
)
from .forms import (
    CycleForm, FlowDayForm, SymptomForm, CravingForm,
    DiaryForm, SelfCareForm, ProfileForm
)

import random
from datetime import date
from tracker.utils import (
    get_avg_cycle_length,
    get_most_common_flow,
    get_irregular_count,
    get_cycle_trend,
    get_affirmation,
)

# --------------------------
# Public Pages
# --------------------------
def home(request):
    return render(request, "tracker/home.html")

def about(request):
    return render(request, "tracker/about.html")

def contact(request):
    return render(request, "tracker/contact.html")

@login_required
def welcome(request):
    return render(request, "tracker/welcome.html")

# --------------------------
# Signup / Registration
# --------------------------
def signup_view(request):
    if request.method == "POST":
        form = UserCreationForm(request.POST)
        if form.is_valid():
            user = form.save()
            login(request, user)
            messages.success(request, f"Welcome to Luniva, {user.username}!")
            return redirect("dashboard")
    else:
        form = UserCreationForm()
    return render(request, "tracker/signup.html", {"form": form})

# --------------------------
# Dashboard
# --------------------------
@login_required
def dashboard(request):
    profile, _ = Profile.objects.get_or_create(user=request.user)
    cycles_qs = Cycle.objects.filter(user=request.user).order_by("-start_date")

    context = {
        "profile": profile,
        "cycles": cycles_qs,
        "symptoms": Symptom.objects.filter(profile=profile).order_by("-date"),
        "cravings": Craving.objects.filter(profile=profile).order_by("-date"),
        "flow_days": FlowDay.objects.filter(cycle__user=request.user).order_by("-date"),
        "diary_entries": DiaryEntry.objects.filter(user=request.user).order_by("-date"),
        "latest_selfcare": SelfCareEntry.objects.filter(user=request.user).order_by("-date").first(),
        "avg_cycle_length": get_avg_cycle_length(request.user),
        "most_common_flow": get_most_common_flow(request.user),
        "irregular_count": get_irregular_count(request.user),
        "cycle_trend": get_cycle_trend(request.user),
        "daily_affirmation": get_affirmation() or random.choice([
            "You are strong, capable, and radiant.",
            "Your cycle is a part of your power.",
            "You deserve rest, love, and joy.",
            "Every phase of your flow is beautiful.",
            "You are blooming in your own time.",
        ]),
    }

    # Predicted next cycle (if available)
    if cycles_qs.exists():
        latest_cycle = cycles_qs.first()
        if hasattr(latest_cycle, "predicted_next_start"):
            try:
                context["predicted_next"] = latest_cycle.predicted_next_start()
            except Exception:
                context["predicted_next"] = None

    return render(request, "tracker/dashboard.html", context)

# --------------------------
# Profile
# --------------------------
@login_required
def profile_view(request):
    profile, _ = Profile.objects.get_or_create(user=request.user)
    if request.method == "POST":
        form = ProfileForm(request.POST, instance=profile)
        if form.is_valid():
            form.save()
            messages.success(request, "Your profile has been saved successfully!")
            return redirect("history")
    else:
        form = ProfileForm(instance=profile)
    return render(request, "tracker/profile.html", {"form": form})

# --------------------------
# History
# --------------------------
@login_required
def history(request):
    user = request.user

    # Ensure user is logged in
    if not user.is_authenticated:
        return redirect('login')

    # Check which sections are completed
    has_profile = Profile.objects.filter(user=user).exists()
    has_cycle = Cycle.objects.filter(user=user).exists()
    has_symptom = Symptom.objects.filter(profile__user=user).exists()
    has_craving = Craving.objects.filter(profile__user=user).exists()
    has_selfcare = SelfCareEntry.objects.filter(user=user).exists()
    has_diary = DiaryEntry.objects.filter(user=user).exists()

    # If any required section is missing, redirect and show message
    missing_sections = []
    if not has_profile:
        missing_sections.append("Profile")
    if not has_cycle:
        missing_sections.append("Cycle Info")
    if not has_symptom:
        missing_sections.append("Symptoms")
    if not has_craving:
        missing_sections.append("Cravings")
    if not has_selfcare:
        missing_sections.append("Self-Care")
    if not has_diary:
        missing_sections.append("Diary Entries")

    if missing_sections:
        message = "Please complete the following before viewing your full history: " + ", ".join(missing_sections)
        messages.warning(request, message)
        return redirect('dashboard')  # Redirect to main dashboard or setup page

    # Load all history data
    profiles = Profile.objects.filter(user=user)
    selfcare = SelfCareEntry.objects.filter(user=user)
    cravings = Craving.objects.filter(profile__user=user)
    cycles = Cycle.objects.filter(user=user)
    symptoms = Symptom.objects.filter(profile__user=user)
    diaries = DiaryEntry.objects.filter(user=user)
    goodbyes = GoodbyeNote.objects.filter(user=user)

    context = {
        'profiles': profiles,
        'selfcare': selfcare,
        'cravings': cravings,
        'cycles': cycles,
        'symptoms': symptoms,
        'diaries': diaries,
        'goodbyes': goodbyes,
    }

    return render(request, 'tracker/history.html', context)

# --------------------------
# Cycle & Flow
# --------------------------
@login_required
def add_cycle(request):
    if request.method == "POST":
        form = CycleForm(request.POST)
        if form.is_valid():
            cycle = form.save(commit=False)
            cycle.user = request.user
            try:
                cycle.length = (cycle.end_date - cycle.start_date).days
            except Exception:
                cycle.length = None
            cycle.save()
            messages.success(request, "Cycle added successfully!")
            return redirect("dashboard")
    else:
        form = CycleForm()
    return render(request, "tracker/add_cycle.html", {"form": form})

@login_required
def add_flow_day(request):
    if request.method == 'POST':
        form = FlowDayForm(request.POST, user=request.user)
        if form.is_valid():
            flow_day = form.save(commit=False)
            flow_day.user = request.user
            flow_day.save()
            messages.success(request, "Flow day logged successfully!")
            return redirect('dashboard')
        else:
            messages.error(request, "Please correct the errors below.")
    else:
        form = FlowDayForm(user=request.user)

    return render(request, 'tracker/add_flow_day.html', {'form': form})

@login_required
def flow_day_json(request):
    flow_days = FlowDay.objects.filter(user=request.user).order_by("date")
    labels = [fd.date.strftime("%Y-%m-%d") for fd in flow_days]
    intensity_map = {"light": 1, "medium": 2, "heavy": 3}
    color_map = {"light": "#F4E1D2", "medium": "#A18BD0", "heavy": "#ECA1A6"}

    values = [intensity_map.get(fd.intensity, 0) for fd in flow_days]
    colors = [color_map.get(fd.intensity, "#ccc") for fd in flow_days]
    return JsonResponse({"labels": labels, "values": values, "colors": colors})

@login_required
def cycles_json(request):
    cycles = Cycle.objects.filter(user=request.user).order_by("start_date")
    labels = [c.start_date.strftime("%Y-%m-%d") for c in cycles]
    durations = [
        (c.end_date - c.start_date).days if c.end_date and c.start_date else None
        for c in cycles
    ]
    return JsonResponse({"labels": labels, "durations": durations})

# --------------------------
# Diary
# --------------------------
@login_required
def add_diary(request):
    if request.method == "POST":
        form = DiaryForm(request.POST)
        if form.is_valid():
            entry = form.save(commit=False)
            entry.user = request.user
            entry.save()
            messages.success(request, "Diary entry added successfully.")
            return redirect("history")
    else:
        form = DiaryForm()
    return render(request, "tracker/add_diary.html", {"form": form})

@login_required
def edit_diary(request, entry_id):
    entry = get_object_or_404(DiaryEntry, id=entry_id, user=request.user)
    if request.method == "POST":
        form = DiaryForm(request.POST, instance=entry)
        if form.is_valid():
            form.save()
            messages.success(request, "Diary entry updated.")
            return redirect("history")
    else:
        form = DiaryForm(instance=entry)
    return render(request, "tracker/edit_diary.html", {"form": form, "entry": entry})

@login_required
def delete_diary(request, entry_id):
    entry = get_object_or_404(DiaryEntry, id=entry_id, user=request.user)
    entry.delete()
    messages.success(request, "Diary entry deleted.")
    return redirect("history")

@login_required
def diary_entries_json(request):
    entries = DiaryEntry.objects.filter(user=request.user).order_by("date")
    data = {
        "labels": [entry.date.strftime("%Y-%m-%d") for entry in entries],
        "titles": [entry.title for entry in entries],
        "contents": [entry.content for entry in entries],
    }
    return JsonResponse(data)

# --------------------------
# Self-care
# --------------------------
@login_required
def selfcare_tracker(request):
    entries = SelfCareEntry.objects.filter(user=request.user).order_by("-date")
    return render(request, "tracker/selfcare_tracker.html", {"entries": entries})

@login_required
def selfcare(request):
    today_entry = SelfCareEntry.objects.filter(user=request.user, date=date.today()).first()
    if request.method == "POST":
        form = SelfCareForm(request.POST, instance=today_entry)
        if form.is_valid():
            entry = form.save(commit=False)
            entry.user = request.user
            entry.save()
            messages.success(request, "Self-care entry saved.")
            return redirect("dashboard")
    else:
        form = SelfCareForm(instance=today_entry)
    return render(request, "tracker/selfcare.html", {"form": form})

@login_required
def edit_selfcare(request, entry_id):
    entry = get_object_or_404(SelfCareEntry, id=entry_id, user=request.user)
    if request.method == "POST":
        form = SelfCareForm(request.POST, instance=entry)
        if form.is_valid():
            form.save()
            messages.success(request, "Self-care entry updated.")
            return redirect("selfcare_tracker")
    else:
        form = SelfCareForm(instance=entry)
    return render(request, "tracker/selfcare.html", {"form": form, "entry": entry})

@login_required
def delete_selfcare(request, entry_id):
    entry = get_object_or_404(SelfCareEntry, id=entry_id, user=request.user)
    entry.delete()
    messages.success(request, "Self-care entry deleted.")
    return redirect("selfcare_tracker")

# --------------------------
# Symptoms
# --------------------------
@login_required
def add_symptom(request):
    profile, _ = Profile.objects.get_or_create(user=request.user)
    
    if request.method == "POST":
        form = SymptomForm(request.POST)
        if form.is_valid():
            symptom = form.save(commit=False)
            symptom.profile = profile  # associate with logged-in user's profile
            symptom.save()
            messages.success(request, "Symptom logged successfully!")
            return redirect('history')  # redirect to history page
    else:
        form = SymptomForm()
    
    return render(request, 'tracker/add_symptom.html', {'form': form})

@login_required
def symptom_json(request):
    symptoms = Symptom.objects.filter(profile__user=request.user).order_by("date")
    labels = [s.date.strftime("%Y-%m-%d") for s in symptoms]
    values = [1 if s.cramps else 0 for s in symptoms]
    colors = ["#ECA1A6" if s.cramps else "#A18BD0" for s in symptoms]
    return JsonResponse({"labels": labels, "values": values, "colors": colors})

# --------------------------
# Cravings
# --------------------------
@login_required
def add_craving(request):
    if request.method == "POST":
        form = CravingForm(request.POST)
        if form.is_valid():
            craving = form.save(commit=False)
            craving.profile = Profile.objects.get(user=request.user)
            craving.save()
            messages.success(request, "Craving added successfully!")
            return redirect("history")
    else:
        form = CravingForm()
    return render(request, "tracker/add_craving.html", {"form": form})

# --------------------------
# Wellness Update
# --------------------------
@login_required
def wellness_update(request):
    user = request.user
    profile = Profile.objects.get(user=user)
    context = {
        "selfcare": SelfCareEntry.objects.filter(user=user).order_by("-date"),
        "symptoms": Symptom.objects.filter(profile=profile).order_by("-date"),
        "cravings": Craving.objects.filter(profile=profile).order_by("-date"),
        "flow_days": FlowDay.objects.filter(cycle__user=user).order_by("-date"),
    }
    return render(request, "tracker/wellness_update.html", context)

# --------------------------
# Misc Pages
# --------------------------
def cycle_phases(request):
    return render(request, "tracker/cycle_phases.html")

def goodbye(request):
    affirmations = [
        "You are strong, capable, and radiant.",
        "Your cycle is a part of your power.",
        "You deserve rest, love, and joy.",
        "Every phase of your flow is beautiful.",
        "You are in tune with your body and emotions.",
    ]
    return render(request, "tracker/goodbye.html", {
        "farewell_affirmation": random.choice(affirmations)
    })
