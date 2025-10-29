from django import forms
from .models import AEAppetiteGuide


class ApplicationUploadForm(forms.Form):
    """Form for uploading completed application PDFs"""
    pdf_file = forms.FileField(
        label='Upload Completed Application Form',
        help_text='Select a PDF file to upload',
        widget=forms.FileInput(attrs={'class': 'form-control', 'accept': 'application/pdf'})
    )

    def clean_pdf_file(self):
        """Validate that the uploaded file is a PDF"""
        pdf_file = self.cleaned_data.get('pdf_file')
        if pdf_file:
            if not pdf_file.name.endswith('.pdf'):
                raise forms.ValidationError('File must be a PDF')
            if pdf_file.size > 10 * 1024 * 1024:  # 10MB limit
                raise forms.ValidationError('File size must be under 10MB')
        return pdf_file


class AEAppetiteGuideForm(forms.ModelForm):
    """Simple form for A&E Appetite Guide - Only 4 fields!"""

    class Meta:
        model = AEAppetiteGuide
        fields = ['firm_name', 'annual_revenue', 'project_type', 'num_professionals']
        widgets = {
            'firm_name': forms.TextInput(attrs={
                'class': 'form-control',
                'placeholder': 'e.g., Smith Architecture Group'
            }),
            'annual_revenue': forms.NumberInput(attrs={
                'class': 'form-control',
                'step': '0.01',
                'placeholder': 'e.g., 5000000'
            }),
            'project_type': forms.Select(attrs={
                'class': 'form-control'
            }),
            'num_professionals': forms.NumberInput(attrs={
                'class': 'form-control',
                'min': '1',
                'placeholder': 'e.g., 15'
            }),
        }
