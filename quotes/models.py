from django.db import models
from django.core.validators import MinValueValidator
from decimal import Decimal


class AEAppetiteGuide(models.Model):
    """A&E (Architecture & Engineering) Appetite Guide - 4 key fields only"""

    firm_name = models.CharField(
        max_length=200,
        verbose_name="Firm Name",
        help_text="Architecture or Engineering firm name"
    )

    annual_revenue = models.DecimalField(
        max_digits=12,
        decimal_places=2,
        verbose_name="Annual Revenue",
        help_text="Total annual revenue in USD",
        validators=[MinValueValidator(Decimal('0.00'))]
    )

    PROJECT_TYPES = [
        ('residential', 'Residential'),
        ('commercial', 'Commercial'),
        ('infrastructure', 'Infrastructure'),
        ('industrial', 'Industrial'),
    ]
    project_type = models.CharField(
        max_length=50,
        choices=PROJECT_TYPES,
        verbose_name="Primary Project Type"
    )

    num_professionals = models.IntegerField(
        verbose_name="Number of Licensed Professionals",
        help_text="Total licensed architects/engineers",
        validators=[MinValueValidator(1)]
    )

    generated_pdf = models.FileField(upload_to='ae_guides/', blank=True)

    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ['-created_at']
        verbose_name = 'A&E Appetite Guide'
        verbose_name_plural = 'A&E Appetite Guides'

    def __str__(self):
        return f"{self.firm_name} - {self.get_project_type_display()}"
