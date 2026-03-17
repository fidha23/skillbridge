from django import forms
from .models import Skill, Experience, Education, Certificate, Achievement, Resume

class SkillForm(forms.ModelForm):
    class Meta:
        model = Skill
        fields = ['name', 'level']

class ExperienceForm(forms.ModelForm):
    class Meta:
        model = Experience
        fields = ['company','position','location','start_date','end_date','is_current','description']
        widgets = {
            'start_date': forms.DateInput(attrs={'type': 'date'}),
            'end_date': forms.DateInput(attrs={'type': 'date'}),
        }

class EducationForm(forms.ModelForm):
    class Meta:
        model = Education
        fields = ['institution','degree','field_of_study','start_year','end_year','grade']

class CertificateForm(forms.ModelForm):
    class Meta:
        model = Certificate
        fields = ['name','issuer','issue_date','expiry_date','credential_id','credential_url','certificate_file']
        widgets = {
            'issue_date': forms.DateInput(attrs={'type': 'date'}),
            'expiry_date': forms.DateInput(attrs={'type': 'date'}),
        }

class AchievementForm(forms.ModelForm):
    class Meta:
        model = Achievement
        fields = ['title','description','date','url']
        widgets = {'date': forms.DateInput(attrs={'type': 'date'})}

class ResumeForm(forms.ModelForm):
    class Meta:
        model = Resume
        fields = ['file']