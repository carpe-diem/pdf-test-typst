from django.shortcuts import render, redirect, get_object_or_404
from django.views import View
from django.views.generic import ListView, TemplateView
from django.http import HttpResponse, FileResponse
from django.contrib import messages
from django.core.files.base import ContentFile
from reportlab.lib.pagesizes import letter
from reportlab.pdfgen import canvas
from reportlab.pdfbase import pdfform
from reportlab.lib.colors import HexColor
from PyPDF2 import PdfReader
import io
from .models import AEAppetiteGuide
from .forms import ApplicationUploadForm, AEAppetiteGuideForm
from .utils.typst_renderer import TypstRenderer, TypstCompilationError


class HomeView(TemplateView):
    """Home page with A&E Appetite Guide features"""
    template_name = 'quotes/home.html'


# ============================================================================
# A&E APPETITE GUIDE VIEWS (Only 4 Fields!)
# ============================================================================

class AEGuideListView(ListView):
    """List all A&E Appetite Guides"""
    model = AEAppetiteGuide
    template_name = 'quotes/ae_guide_list.html'
    context_object_name = 'guides'
    paginate_by = 20


class CreateAEGuideView(View):
    """Create a new A&E Appetite Guide - Simple 4 field form!"""
    template_name = 'quotes/ae_guide_form.html'

    def get(self, request):
        form = AEAppetiteGuideForm()
        return render(request, self.template_name, {'form': form})

    def post(self, request):
        form = AEAppetiteGuideForm(request.POST)
        if form.is_valid():
            guide = form.save()

            # Generate PDF immediately
            try:
                pdf_content = self._generate_ae_guide_pdf(guide)
                filename = f'ae_guide_{guide.firm_name.replace(" ", "_")}_{guide.id}.pdf'
                guide.generated_pdf.save(filename, ContentFile(pdf_content), save=True)
                messages.success(request, f'A&E Appetite Guide created for {guide.firm_name}!')
            except TypstCompilationError as e:
                messages.warning(request, f'Guide created but PDF generation failed: {str(e)}')

            return redirect('ae_guide_pdf', guide_id=guide.id)

        return render(request, self.template_name, {'form': form})

    def _generate_ae_guide_pdf(self, guide):
        """Generate simple A&E Appetite Guide PDF using Typst"""
        context = {
            'firm_name': guide.firm_name,
            'annual_revenue': float(guide.annual_revenue),
            'project_type': guide.get_project_type_display(),
            'num_professionals': guide.num_professionals,
            'created_date': guide.created_at.strftime('%m/%d/%Y')
        }

        # Use simple single-page Typst template
        pdf = TypstRenderer.render_template('ae_guide.typ', context)
        return pdf


class GenerateAEGuidePDFView(View):
    """Generate/Download A&E Appetite Guide PDF"""

    def get(self, request, guide_id):
        guide = get_object_or_404(AEAppetiteGuide, id=guide_id)

        # If PDF already exists, return it
        if guide.generated_pdf:
            return FileResponse(
                guide.generated_pdf.open('rb'),
                content_type='application/pdf',
                as_attachment=True,
                filename=f'AE_Appetite_Guide_{guide.firm_name.replace(" ", "_")}.pdf'
            )

        # Generate new PDF
        try:
            context = {
                'firm_name': guide.firm_name,
                'annual_revenue': float(guide.annual_revenue),
                'project_type': guide.get_project_type_display(),
                'num_professionals': guide.num_professionals,
                'created_date': guide.created_at.strftime('%m/%d/%Y')
            }

            pdf_content = TypstRenderer.render_template('ae_guide.typ', context)

            # Save to model
            filename = f'ae_guide_{guide.firm_name.replace(" ", "_")}_{guide.id}.pdf'
            guide.generated_pdf.save(filename, ContentFile(pdf_content), save=True)

            # Return as download
            response = HttpResponse(pdf_content, content_type='application/pdf')
            response['Content-Disposition'] = f'attachment; filename="AE_Appetite_Guide_{guide.firm_name.replace(" ", "_")}.pdf"'
            return response

        except TypstCompilationError as e:
            messages.error(request, f'Error generating PDF: {str(e)}')
            return redirect('ae_guide_list')


# ============================================================================
# A&E APPETITE GUIDE - EDITABLE FORM & UPLOAD (ReportLab + PyPDF2)
# ============================================================================

class GenerateAEBlankFormView(View):
    """Generate blank editable A&E Appetite Guide form PDF using ReportLab"""

    def get(self, request):
        pdf_content = self._create_ae_form()

        # Return PDF as download
        response = HttpResponse(pdf_content, content_type='application/pdf')
        response['Content-Disposition'] = 'attachment; filename="AE_Appetite_Guide_Form.pdf"'
        return response

    def _create_ae_form(self):
        """Create editable PDF form with only 4 fields using ReportLab"""
        buffer = io.BytesIO()
        p = canvas.Canvas(buffer, pagesize=letter)
        width, height = letter

        # Colors
        navy = HexColor('#1e3a5f')
        teal = HexColor('#4a9fb8')
        light_bg = HexColor('#e8f4f8')

        # Header
        p.setFillColor(navy)
        p.rect(0, height - 100, width, 100, fill=True, stroke=False)
        p.setFillColorRGB(1, 1, 1)
        p.setFont("Helvetica-Bold", 28)
        p.drawString(50, height - 50, "A&E Appetite Guide")
        p.setFont("Helvetica", 14)
        p.drawString(50, height - 75, "Architecture & Engineering Professional Liability")

        # Instructions
        y = height - 140
        p.setFillColorRGB(0, 0, 0)
        p.setFont("Helvetica", 11)
        p.drawString(50, y, "Please complete all 4 required fields below:")

        # Form fields start
        y -= 60
        form = p.acroForm

        # Field 1: Firm Name
        p.setFillColor(light_bg)
        p.rect(40, y-30, width-80, 50, fill=True, stroke=False)
        p.setFillColorRGB(0, 0, 0)
        p.setFont("Helvetica-Bold", 12)
        p.drawString(50, y, "1. Firm Name")
        p.setFont("Helvetica", 10)
        p.drawString(50, y-15, "Legal name of the architecture or engineering firm:")
        form.textfield(name='firm_name', x=50, y=y-40, width=width-100, height=25,
                      borderWidth=2, borderColor=navy, fillColor=HexColor('#ffffff'))

        # Field 2: Annual Revenue
        y -= 90
        p.setFillColor(light_bg)
        p.rect(40, y-30, width-80, 50, fill=True, stroke=False)
        p.setFillColorRGB(0, 0, 0)
        p.setFont("Helvetica-Bold", 12)
        p.drawString(50, y, "2. Annual Revenue (USD)")
        p.setFont("Helvetica", 10)
        p.drawString(50, y-15, "Total annual revenue in dollars (numbers only, e.g., 1000000):")
        form.textfield(name='annual_revenue', x=50, y=y-40, width=250, height=25,
                      borderWidth=2, borderColor=navy, fillColor=HexColor('#ffffff'))

        # Field 3: Project Type
        y -= 90
        p.setFillColor(light_bg)
        p.rect(40, y-75, width-80, 95, fill=True, stroke=False)
        p.setFillColorRGB(0, 0, 0)
        p.setFont("Helvetica-Bold", 12)
        p.drawString(50, y, "3. Primary Project Type")
        p.setFont("Helvetica", 10)
        p.drawString(50, y-15, "Select the primary type of projects your firm handles:")

        # Radio buttons for project type
        y -= 35
        form.radio(name='project_type', value='residential', x=50, y=y-5, size=15,
                  borderColor=navy, fillColor=teal)
        p.drawString(75, y, "Residential")

        form.radio(name='project_type', value='commercial', x=200, y=y-5, size=15,
                  borderColor=navy, fillColor=teal)
        p.drawString(225, y, "Commercial")

        y -= 25
        form.radio(name='project_type', value='infrastructure', x=50, y=y-5, size=15,
                  borderColor=navy, fillColor=teal)
        p.drawString(75, y, "Infrastructure")

        form.radio(name='project_type', value='industrial', x=200, y=y-5, size=15,
                  borderColor=navy, fillColor=teal)
        p.drawString(225, y, "Industrial")

        # Field 4: Number of Professionals
        y -= 60
        p.setFillColor(light_bg)
        p.rect(40, y-30, width-80, 50, fill=True, stroke=False)
        p.setFillColorRGB(0, 0, 0)
        p.setFont("Helvetica-Bold", 12)
        p.drawString(50, y, "4. Number of Licensed Professionals")
        p.setFont("Helvetica", 10)
        p.drawString(50, y-15, "Total number of licensed architects and engineers (numbers only):")
        form.textfield(name='num_professionals', x=50, y=y-40, width=150, height=25,
                      borderWidth=2, borderColor=navy, fillColor=HexColor('#ffffff'))

        # Footer
        p.setFillColor(navy)
        p.setFont("Helvetica", 8)
        p.drawString(50, 40, "A&E Appetite Guide Form - Save and upload this form after completion")
        p.drawString(width - 150, 40, "© 2025 Professional Liability")

        p.save()
        buffer.seek(0)
        return buffer.getvalue()

    def _create_ae_filled_pdf(self, guide):
        """Create filled PDF with data using ReportLab (no form fields)"""
        buffer = io.BytesIO()
        p = canvas.Canvas(buffer, pagesize=letter)
        width, height = letter

        # Colors
        navy = HexColor('#1e3a5f')
        teal = HexColor('#4a9fb8')
        light_bg = HexColor('#e8f4f8')

        # Header
        p.setFillColor(navy)
        p.rect(0, height - 100, width, 100, fill=True, stroke=False)
        p.setFillColorRGB(1, 1, 1)
        p.setFont("Helvetica-Bold", 28)
        p.drawString(50, height - 50, "A&E Appetite Guide")
        p.setFont("Helvetica", 14)
        p.drawString(50, height - 75, "Architecture & Engineering Professional Liability")

        # Subtitle
        y = height - 140
        p.setFillColorRGB(0, 0, 0)
        p.setFont("Helvetica", 11)
        p.drawString(50, y, "Completed Guide - Generated with ReportLab")

        # Fields with data start
        y -= 60

        # Field 1: Firm Name
        p.setFillColor(light_bg)
        p.rect(40, y-30, width-80, 50, fill=True, stroke=False)
        p.setFillColorRGB(0, 0, 0)
        p.setFont("Helvetica-Bold", 12)
        p.drawString(50, y, "1. Firm Name")
        p.setFont("Helvetica", 10)
        p.drawString(50, y-15, "Legal name of the architecture or engineering firm:")
        # Draw filled data
        p.setFillColor(HexColor('#ffffff'))
        p.rect(50, y-40, width-100, 25, fill=True, stroke=True)
        p.setStrokeColor(navy)
        p.setLineWidth(2)
        p.rect(50, y-40, width-100, 25, fill=False, stroke=True)
        p.setFillColor(navy)
        p.setFont("Helvetica-Bold", 11)
        p.drawString(58, y-30, str(guide.firm_name))

        # Field 2: Annual Revenue
        y -= 90
        p.setFillColor(light_bg)
        p.rect(40, y-30, width-80, 50, fill=True, stroke=False)
        p.setFillColorRGB(0, 0, 0)
        p.setFont("Helvetica-Bold", 12)
        p.drawString(50, y, "2. Annual Revenue (USD)")
        p.setFont("Helvetica", 10)
        p.drawString(50, y-15, "Total annual revenue in dollars:")
        # Draw filled data
        p.setFillColor(HexColor('#ffffff'))
        p.rect(50, y-40, 250, 25, fill=True, stroke=True)
        p.setStrokeColor(navy)
        p.setLineWidth(2)
        p.rect(50, y-40, 250, 25, fill=False, stroke=True)
        p.setFillColor(navy)
        p.setFont("Helvetica-Bold", 11)
        p.drawString(58, y-30, f"${guide.annual_revenue:,.2f}")

        # Field 3: Project Type
        y -= 90
        p.setFillColor(light_bg)
        p.rect(40, y-75, width-80, 95, fill=True, stroke=False)
        p.setFillColorRGB(0, 0, 0)
        p.setFont("Helvetica-Bold", 12)
        p.drawString(50, y, "3. Primary Project Type")
        p.setFont("Helvetica", 10)
        p.drawString(50, y-15, "Selected project type:")

        # Draw radio buttons with selection
        y -= 35
        project_types = [
            ('residential', 'Residential', 50, y),
            ('commercial', 'Commercial', 200, y),
            ('infrastructure', 'Infrastructure', 50, y-25),
            ('industrial', 'Industrial', 200, y-25)
        ]

        for value, label, x, radio_y in project_types:
            # Draw circle
            if guide.project_type == value:
                # Selected - filled circle
                p.setFillColor(teal)
                p.circle(x + 7.5, radio_y + 2, 7.5, fill=True, stroke=True)
                p.setStrokeColor(navy)
                p.setLineWidth(2)
                p.circle(x + 7.5, radio_y + 2, 7.5, fill=False, stroke=True)
                # Inner white dot
                p.setFillColorRGB(1, 1, 1)
                p.circle(x + 7.5, radio_y + 2, 4, fill=True, stroke=False)
            else:
                # Not selected - empty circle
                p.setFillColorRGB(1, 1, 1)
                p.circle(x + 7.5, radio_y + 2, 7.5, fill=True, stroke=True)
                p.setStrokeColor(navy)
                p.setLineWidth(2)
                p.circle(x + 7.5, radio_y + 2, 7.5, fill=False, stroke=True)

            # Draw label
            p.setFillColorRGB(0, 0, 0)
            p.setFont("Helvetica", 10)
            p.drawString(x + 25, radio_y, label)

        # Field 4: Number of Professionals
        y -= 35
        p.setFillColor(light_bg)
        p.rect(40, y-30, width-80, 50, fill=True, stroke=False)
        p.setFillColorRGB(0, 0, 0)
        p.setFont("Helvetica-Bold", 12)
        p.drawString(50, y, "4. Number of Licensed Professionals")
        p.setFont("Helvetica", 10)
        p.drawString(50, y-15, "Total number of licensed architects and engineers:")
        # Draw filled data
        p.setFillColor(HexColor('#ffffff'))
        p.rect(50, y-40, 150, 25, fill=True, stroke=True)
        p.setStrokeColor(navy)
        p.setLineWidth(2)
        p.rect(50, y-40, 150, 25, fill=False, stroke=True)
        p.setFillColor(navy)
        p.setFont("Helvetica-Bold", 11)
        p.drawString(58, y-30, str(guide.num_professionals))

        # Footer
        p.setFillColor(navy)
        p.setFont("Helvetica", 8)
        p.drawString(50, 40, f"A&E Appetite Guide - {guide.firm_name} - Generated with ReportLab")
        p.drawString(width - 150, 40, "© 2025 Professional Liability")

        p.save()
        buffer.seek(0)
        return buffer.getvalue()


class UploadAEGuideFormView(View):
    """Upload and process completed A&E Appetite Guide form"""
    template_name = 'quotes/ae_upload_form.html'

    def get(self, request):
        form = ApplicationUploadForm()
        return render(request, self.template_name, {'form': form})

    def post(self, request):
        form = ApplicationUploadForm(request.POST, request.FILES)
        if form.is_valid():
            pdf_file = form.cleaned_data['pdf_file']

            try:
                # Extract data from PDF
                extracted_data = self._extract_ae_pdf_data(pdf_file)

                # Validate required fields
                if not extracted_data.get('firm_name') or not extracted_data.get('firm_name').strip():
                    raise ValueError("Firm name is required and cannot be empty")

                # Validate annual revenue
                annual_revenue_str = extracted_data.get('annual_revenue', '').strip()
                if not annual_revenue_str:
                    raise ValueError("Annual revenue is required")
                try:
                    annual_revenue = float(annual_revenue_str)
                    if annual_revenue < 0:
                        raise ValueError("Annual revenue must be a positive number")
                except ValueError as e:
                    if "could not convert" in str(e) or "invalid literal" in str(e):
                        raise ValueError(f"Annual revenue must be a valid number (found: '{annual_revenue_str}')")
                    raise

                # Validate project type
                project_type = extracted_data.get('project_type', '').strip()
                if not project_type:
                    raise ValueError("Project type is required - please select Residential, Commercial, Infrastructure, or Industrial")
                valid_types = ['residential', 'commercial', 'infrastructure', 'industrial']
                if project_type.lower() not in valid_types:
                    raise ValueError(f"Invalid project type '{project_type}'. Must be one of: Residential, Commercial, Infrastructure, or Industrial")

                # Validate number of professionals
                num_professionals_str = extracted_data.get('num_professionals', '').strip()
                if not num_professionals_str:
                    raise ValueError("Number of professionals is required")
                try:
                    num_professionals = int(num_professionals_str)
                    if num_professionals < 1:
                        raise ValueError("Number of professionals must be at least 1")
                except ValueError as e:
                    if "invalid literal" in str(e):
                        raise ValueError(f"Number of professionals must be a whole number (found: '{num_professionals_str}')")
                    raise

                # Create AEAppetiteGuide instance
                guide = AEAppetiteGuide(
                    firm_name=extracted_data['firm_name'].strip(),
                    annual_revenue=annual_revenue,
                    project_type=project_type.lower(),
                    num_professionals=num_professionals
                )
                guide.save()

                # Generate PDF
                try:
                    pdf_content = self._generate_ae_guide_pdf(guide)
                    filename = f'ae_guide_{guide.firm_name.replace(" ", "_")}_{guide.id}.pdf'
                    guide.generated_pdf.save(filename, ContentFile(pdf_content), save=True)
                except TypstCompilationError as e:
                    messages.warning(request, f'Data saved but PDF generation failed: {str(e)}')

                messages.success(request, f'A&E Appetite Guide created from uploaded form for {guide.firm_name}!')
                return redirect('ae_upload_success', guide_id=guide.id)

            except Exception as e:
                messages.error(request, f'Error processing PDF: {str(e)}')
                return render(request, self.template_name, {'form': form})

        return render(request, self.template_name, {'form': form})

    def _extract_ae_pdf_data(self, pdf_file):
        """Extract 4 fields from A&E form PDF using PyPDF2"""
        reader = PdfReader(pdf_file)
        fields = reader.get_fields()

        data = {}
        if fields:
            for field_name, field_data in fields.items():
                value = field_data.get('/V', '')

                # Handle radio button values for project_type
                if field_name == 'project_type' and value:
                    data[field_name] = str(value).replace('/', '')
                else:
                    data[field_name] = str(value) if value else ''

        return data

    def _generate_ae_guide_pdf(self, guide):
        """Generate A&E Appetite Guide PDF using Typst"""
        context = {
            'firm_name': guide.firm_name,
            'annual_revenue': float(guide.annual_revenue),
            'project_type': guide.get_project_type_display(),
            'num_professionals': guide.num_professionals,
            'created_date': guide.created_at.strftime('%m/%d/%Y')
        }
        pdf = TypstRenderer.render_template('ae_guide.typ', context)
        return pdf


class AEUploadSuccessView(View):
    """Show success page after uploading A&E form"""
    template_name = 'quotes/ae_upload_success.html'

    def get(self, request, guide_id):
        guide = get_object_or_404(AEAppetiteGuide, id=guide_id)
        return render(request, self.template_name, {'guide': guide})


# ============================================================================
# DEMO COMPARISON PAGE - Compare ReportLab vs LibreOffice Methods
# ============================================================================

class ComparisonDemoView(TemplateView):
    """Main demo page showing both PDF generation methods"""
    template_name = 'quotes/comparison_demo.html'


class DemoCreateGuideView(View):
    """Shared form for creating A&E guides (used by both methods)"""
    template_name = 'quotes/demo_create.html'

    def get(self, request):
        form = AEAppetiteGuideForm()
        return render(request, self.template_name, {'form': form})

    def post(self, request):
        form = AEAppetiteGuideForm(request.POST)
        if form.is_valid():
            guide = form.save()
            messages.success(request, f'A&E Appetite Guide created successfully for {guide.firm_name}!')
            return redirect('comparison_demo')
        return render(request, self.template_name, {'form': form})


# ============================================================================
# METHOD 1: ReportLab (100% Python)
# ============================================================================

class Method1BlankFormView(View):
    """Generate blank editable form using ReportLab"""

    def get(self, request):
        # Reuse existing ReportLab form generation
        blank_form_view = GenerateAEBlankFormView()
        return blank_form_view.get(request)


class Method1UploadView(View):
    """Upload and process completed ReportLab form"""
    template_name = 'quotes/method1_upload.html'

    def get(self, request):
        form = ApplicationUploadForm()
        return render(request, self.template_name, {'form': form})

    def post(self, request):
        form = ApplicationUploadForm(request.POST, request.FILES)
        if form.is_valid():
            pdf_file = form.cleaned_data['pdf_file']

            try:
                # Extract data using PyPDF2
                reader = PdfReader(pdf_file)
                fields = reader.get_fields()

                if not fields:
                    messages.error(request, 'No form fields found in the PDF. Please upload a valid form.')
                    return render(request, self.template_name, {'form': form})

                # Extract field values
                firm_name = fields.get('firm_name', {}).get('/V', '').strip()
                annual_revenue_str = fields.get('annual_revenue', {}).get('/V', '').strip()
                project_type_raw = fields.get('project_type', {}).get('/V', '').strip()
                num_professionals_str = fields.get('num_professionals', {}).get('/V', '').strip()

                # Validate extracted data
                errors = []
                if not firm_name:
                    errors.append('Firm name is required')

                try:
                    annual_revenue = float(annual_revenue_str.replace(',', '').replace('$', ''))
                except (ValueError, AttributeError):
                    errors.append(f'Annual revenue must be a valid number (found: "{annual_revenue_str}")')

                # Map project type
                project_type_map = {
                    'residential': 'residential',
                    'commercial': 'commercial',
                    'infrastructure': 'infrastructure',
                    'industrial': 'industrial'
                }
                project_type = project_type_map.get(project_type_raw.lower())
                if not project_type:
                    errors.append(f'Invalid project type (found: "{project_type_raw}")')

                try:
                    num_professionals = int(num_professionals_str)
                    if num_professionals < 1:
                        errors.append('Number of professionals must be at least 1')
                except (ValueError, AttributeError):
                    errors.append(f'Number of professionals must be a whole number (found: "{num_professionals_str}")')

                if errors:
                    for error in errors:
                        messages.error(request, error)
                    return render(request, self.template_name, {'form': form})

                # Create guide
                guide = AEAppetiteGuide.objects.create(
                    firm_name=firm_name,
                    annual_revenue=annual_revenue,
                    project_type=project_type,
                    num_professionals=num_professionals
                )

                messages.success(request, f'Successfully extracted data from PDF for {firm_name}!')
                return redirect('method1_success', guide_id=guide.id)

            except Exception as e:
                messages.error(request, f'Error processing PDF: {str(e)}')
                return render(request, self.template_name, {'form': form})

        return render(request, self.template_name, {'form': form})


class Method1SuccessView(View):
    """Success page for Method 1"""
    template_name = 'quotes/method1_success.html'

    def get(self, request, guide_id):
        guide = get_object_or_404(AEAppetiteGuide, id=guide_id)
        return render(request, self.template_name, {'guide': guide})


# ============================================================================
# METHOD 2: LibreOffice ODT (Hybrid)
# ============================================================================

class Method2StaticFormView(View):
    """Serve static PDF form generated from LibreOffice ODT"""

    def get(self, request):
        import os
        from django.conf import settings

        # Path to static PDF file
        pdf_path = os.path.join(settings.BASE_DIR, 'quotes', 'static', 'forms', 'ae_guide_template.pdf')

        if not os.path.exists(pdf_path):
            messages.error(request, 'Static form PDF not found. Please export the ODT template to PDF.')
            return redirect('home')

        with open(pdf_path, 'rb') as pdf_file:
            response = HttpResponse(pdf_file.read(), content_type='application/pdf')
            response['Content-Disposition'] = 'attachment; filename="AE_Guide_Form_LibreOffice.pdf"'
            return response


class Method2UploadView(View):
    """Upload and process completed LibreOffice form"""
    template_name = 'quotes/method2_upload_home.html'

    def get(self, request):
        form = ApplicationUploadForm()
        return render(request, self.template_name, {'form': form})

    def post(self, request):
        # Reuse same upload logic as Method 1
        form = ApplicationUploadForm(request.POST, request.FILES)
        if form.is_valid():
            pdf_file = form.cleaned_data['pdf_file']

            try:
                # Extract data using PyPDF2
                reader = PdfReader(pdf_file)
                fields = reader.get_fields()

                if not fields:
                    messages.error(request, 'No form fields found in the PDF. Please upload a valid form.')
                    return render(request, self.template_name, {'form': form})

                # Extract field values (same as Method 1)
                firm_name = fields.get('firm_name', {}).get('/V', '').strip()
                annual_revenue_str = fields.get('annual_revenue', {}).get('/V', '').strip()
                project_type_raw = fields.get('project_type', {}).get('/V', '').strip()
                num_professionals_str = fields.get('num_professionals', {}).get('/V', '').strip()

                # Validate extracted data
                errors = []
                if not firm_name:
                    errors.append('Firm name is required')

                try:
                    annual_revenue = float(annual_revenue_str.replace(',', '').replace('$', ''))
                except (ValueError, AttributeError):
                    errors.append(f'Annual revenue must be a valid number (found: "{annual_revenue_str}")')

                # Map project type - LibreOffice may use indices instead of values
                project_type_map = {
                    'residential': 'residential',
                    'commercial': 'commercial',
                    'infrastructure': 'infrastructure',
                    'industrial': 'industrial',
                    # LibreOffice indices mapping
                    '/0': 'residential',
                    '/1': 'commercial',
                    '/2': 'infrastructure',
                    '/3': 'industrial',
                    '0': 'residential',
                    '1': 'commercial',
                    '2': 'infrastructure',
                    '3': 'industrial',
                }
                project_type = project_type_map.get(project_type_raw.lower()) or project_type_map.get(project_type_raw)
                if not project_type:
                    errors.append(f'Invalid project type (found: "{project_type_raw}"). Please ensure radio buttons are properly configured in LibreOffice.')

                try:
                    num_professionals = int(num_professionals_str)
                    if num_professionals < 1:
                        errors.append('Number of professionals must be at least 1')
                except (ValueError, AttributeError):
                    errors.append(f'Number of professionals must be a whole number (found: "{num_professionals_str}")')

                if errors:
                    for error in errors:
                        messages.error(request, error)
                    return render(request, self.template_name, {'form': form})

                # Create guide
                guide = AEAppetiteGuide.objects.create(
                    firm_name=firm_name,
                    annual_revenue=annual_revenue,
                    project_type=project_type,
                    num_professionals=num_professionals
                )

                messages.success(request, f'Successfully extracted data from PDF for {firm_name}!')
                return redirect('method2_success', guide_id=guide.id)

            except Exception as e:
                messages.error(request, f'Error processing PDF: {str(e)}')
                return render(request, self.template_name, {'form': form})

        return render(request, self.template_name, {'form': form})


class Method2SuccessView(View):
    """Success page for Method 2"""
    template_name = 'quotes/method2_success.html'

    def get(self, request, guide_id):
        guide = get_object_or_404(AEAppetiteGuide, id=guide_id)
        return render(request, self.template_name, {'guide': guide})


# ============================================================================
# METHOD 3: Pure ReportLab Workflow (NEW)
# ============================================================================

class Method3CreateView(View):
    """Create A&E guide for Method 3"""
    template_name = 'quotes/method3_create.html'

    def get(self, request):
        form = AEAppetiteGuideForm()
        return render(request, self.template_name, {'form': form})

    def post(self, request):
        form = AEAppetiteGuideForm(request.POST)
        if form.is_valid():
            guide = form.save()
            messages.success(request, f'A&E Appetite Guide created successfully for {guide.firm_name}!')
            # Redirect to filled PDF download
            return redirect('method3_filled_pdf', guide_id=guide.id)
        return render(request, self.template_name, {'form': form})


class Method3FilledPDFView(View):
    """Generate filled PDF using ReportLab (no form fields)"""

    def get(self, request, guide_id):
        guide = get_object_or_404(AEAppetiteGuide, id=guide_id)

        # Use the new ReportLab filled PDF function
        blank_form_view = GenerateAEBlankFormView()
        pdf_content = blank_form_view._create_ae_filled_pdf(guide)

        # Return PDF as download
        response = HttpResponse(pdf_content, content_type='application/pdf')
        response['Content-Disposition'] = f'attachment; filename="AE_Guide_Filled_{guide.firm_name.replace(" ", "_")}_ReportLab.pdf"'
        return response


class Method3BlankFormView(View):
    """Generate blank editable form using ReportLab (reuse existing)"""

    def get(self, request):
        # Reuse existing ReportLab form generation
        blank_form_view = GenerateAEBlankFormView()
        return blank_form_view.get(request)


class Method3UploadView(View):
    """Upload and process completed ReportLab form for Method 3"""
    template_name = 'quotes/method3_upload.html'

    def get(self, request):
        form = ApplicationUploadForm()
        return render(request, self.template_name, {'form': form})

    def post(self, request):
        form = ApplicationUploadForm(request.POST, request.FILES)
        if form.is_valid():
            pdf_file = form.cleaned_data['pdf_file']

            try:
                # Extract data using PyPDF2
                reader = PdfReader(pdf_file)
                fields = reader.get_fields()

                if not fields:
                    messages.error(request, 'No form fields found in the PDF. Please upload a valid form.')
                    return render(request, self.template_name, {'form': form})

                # Extract field values
                firm_name = fields.get('firm_name', {}).get('/V', '').strip()
                annual_revenue_str = fields.get('annual_revenue', {}).get('/V', '').strip()
                project_type_raw = fields.get('project_type', {}).get('/V', '').strip()
                num_professionals_str = fields.get('num_professionals', {}).get('/V', '').strip()

                # Validate extracted data
                errors = []
                if not firm_name:
                    errors.append('Firm name is required')

                try:
                    annual_revenue = float(annual_revenue_str.replace(',', '').replace('$', ''))
                except (ValueError, AttributeError):
                    errors.append(f'Annual revenue must be a valid number (found: "{annual_revenue_str}")')

                # Map project type - handle ReportLab prefix with /
                # Remove leading / if present
                project_type_clean = project_type_raw.lstrip('/')
                project_type_map = {
                    'residential': 'residential',
                    'commercial': 'commercial',
                    'infrastructure': 'infrastructure',
                    'industrial': 'industrial'
                }
                project_type = project_type_map.get(project_type_clean.lower())
                if not project_type:
                    errors.append(f'Invalid project type (found: "{project_type_raw}")')

                try:
                    num_professionals = int(num_professionals_str)
                    if num_professionals < 1:
                        errors.append('Number of professionals must be at least 1')
                except (ValueError, AttributeError):
                    errors.append(f'Number of professionals must be a whole number (found: "{num_professionals_str}")')

                if errors:
                    for error in errors:
                        messages.error(request, error)
                    return render(request, self.template_name, {'form': form})

                # Create guide
                guide = AEAppetiteGuide.objects.create(
                    firm_name=firm_name,
                    annual_revenue=annual_revenue,
                    project_type=project_type,
                    num_professionals=num_professionals
                )

                messages.success(request, f'Successfully extracted data from PDF for {firm_name}!')
                return redirect('method3_success', guide_id=guide.id)

            except Exception as e:
                messages.error(request, f'Error processing PDF: {str(e)}')
                return render(request, self.template_name, {'form': form})

        return render(request, self.template_name, {'form': form})


class Method3SuccessView(View):
    """Success page for Method 3"""
    template_name = 'quotes/method3_success.html'

    def get(self, request, guide_id):
        guide = get_object_or_404(AEAppetiteGuide, id=guide_id)
        return render(request, self.template_name, {'guide': guide})
