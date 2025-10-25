from django import forms
from .models import Cycle, SelfCareEntry, Profile, Symptom, Craving, FlowDay, DiaryEntry


# ------------------------
# CYCLE FORM
# ------------------------
class CycleForm(forms.ModelForm):
    class Meta:
        model = Cycle
        fields = ['user', 'start_date', 'end_date']  # 'length' and 'created_at' are auto-managed
        widgets = {
            'start_date': forms.DateInput(attrs={'type': 'date', 'class': 'form-control'}),
            'end_date': forms.DateInput(attrs={'type': 'date', 'class': 'form-control'}),
            'user': forms.Select(attrs={'class': 'form-control'}),
        }


# ------------------------
# DIARY FORM
# ------------------------
class DiaryForm(forms.ModelForm):
    class Meta:
        model = DiaryEntry
        fields = ['title', 'content', 'mood']
        widgets = {
            'title': forms.TextInput(attrs={'class': 'form-control'}),
            'content': forms.Textarea(attrs={'class': 'form-control', 'rows': 4}),
            'mood': forms.TextInput(attrs={'class': 'form-control'}),
        }


# ------------------------
# SELF-CARE FORM
# ------------------------
class SelfCareForm(forms.ModelForm):
    class Meta:
        model = SelfCareEntry
        fields = ['date', 'sleep_hours', 'water_litres', 'steps', 'notes']
        widgets = {
            'date': forms.DateInput(attrs={'type': 'date', 'class': 'form-control'}),
            'sleep_hours': forms.NumberInput(attrs={'class': 'form-control'}),
            'water_litres': forms.NumberInput(attrs={'class': 'form-control'}),
            'steps': forms.NumberInput(attrs={'class': 'form-control'}),
            'notes': forms.Textarea(attrs={'class': 'form-control', 'rows': 3}),
        }


# ------------------------
# PROFILE FORM
# ------------------------
class ProfileForm(forms.ModelForm):
    class Meta:
        model = Profile
        fields = [
            'name', 'age', 'cycle_length', 'last_period_start',
            'regularity', 'average_flow', 'birth_control', 'goals',
            'notes', 'pill_reminder_time', 'period_reminder_days_before'
        ]
        widgets = {
            'last_period_start': forms.DateInput(attrs={'type': 'date', 'class': 'form-control'}),
            'pill_reminder_time': forms.TimeInput(attrs={'type': 'time', 'class': 'form-control'}),
            'notes': forms.Textarea(attrs={'class': 'form-control', 'rows': 3}),
            'goals': forms.Textarea(attrs={'class': 'form-control', 'rows': 2}),
        }


# ------------------------
# SYMPTOM FORM
# ------------------------
class SymptomForm(forms.ModelForm):
    class Meta:
        model = Symptom
        fields = ['date', 'mood',  'cramps',  'notes']
        widgets = {
            'date': forms.DateInput(attrs={'type': 'date', 'class': 'form-control'}),
            'mood': forms.Select(attrs={'class': 'form-control'}),
            'custom_mood': forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'Enter custom mood'}),
            'cramps': forms.CheckboxInput(attrs={'class': 'form-check-input'}),
            'flow_intensity': forms.Select(attrs={'class': 'form-control'}),
            'notes': forms.Textarea(attrs={'class': 'form-control', 'rows': 3}),
        }

# ------------------------
# CRAVING FORM
# ------------------------
class CravingForm(forms.ModelForm):
    class Meta:
        model = Craving
        fields = ['date', 'craving_type', 'notes']
        widgets = {
            'date': forms.DateInput(attrs={'type': 'date', 'class': 'form-control'}),
            'craving_type': forms.TextInput(attrs={'class': 'form-control'}),
            'notes': forms.Textarea(attrs={'class': 'form-control', 'rows': 3}),
        }


# ------------------------
# FLOW DAY FORM
# ------------------------
class FlowDayForm(forms.ModelForm):
    class Meta:
        model = FlowDay
        fields = ['cycle', 'date', 'intensity']

    def __init__(self, *args, **kwargs):
        user = kwargs.pop('user', None)
        super().__init__(*args, **kwargs)
        # Only show cycles for the logged-in user
        if user:
            self.fields['cycle'].queryset = Cycle.objects.filter(user=user)
        self.fields['intensity'].widget = forms.Select(choices=[
            ('light', 'Light'),
            ('medium', 'Medium'),
            ('heavy', 'Heavy'),
        ])
        self.fields['date'].widget = forms.DateInput(attrs={'type': 'date'})

# ------------------------
# Helper Widgets
# ------------------------
class DateInput(forms.DateInput):
    input_type = 'date'


class TimeInput(forms.TimeInput):
    input_type = 'time'
