from django.contrib import admin
from django.utils.html import format_html
from .models import AEAppetiteGuide


@admin.register(AEAppetiteGuide)
class AEAppetiteGuideAdmin(admin.ModelAdmin):
    """Admin interface for A&E Appetite Guides"""

    list_display = [
        'firm_name',
        'project_type',
        'annual_revenue',
        'num_professionals',
        'created_at',
        'pdf_link'
    ]
    list_filter = ['project_type', 'created_at']
    search_fields = ['firm_name']
    readonly_fields = ['created_at', 'pdf_preview']

    fieldsets = (
        ('Firm Information', {
            'fields': ('firm_name',)
        }),
        ('Business Details', {
            'fields': ('annual_revenue', 'project_type', 'num_professionals')
        }),
        ('Generated PDF', {
            'fields': ('generated_pdf', 'pdf_preview')
        }),
        ('Timestamps', {
            'fields': ('created_at',),
            'classes': ('collapse',)
        })
    )

    def pdf_link(self, obj):
        """Display link to PDF if available"""
        if obj.generated_pdf:
            return format_html(
                '<a href="{}" target="_blank">View PDF</a>',
                obj.generated_pdf.url
            )
        return '-'
    pdf_link.short_description = 'PDF'

    def pdf_preview(self, obj):
        """Display PDF preview link"""
        if obj.generated_pdf:
            return format_html(
                '<a href="{}" target="_blank">Open PDF in new tab</a>',
                obj.generated_pdf.url
            )
        return 'No PDF generated yet'
    pdf_preview.short_description = 'PDF Preview'
