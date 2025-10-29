"""
Typst PDF Renderer Utility

This module provides utilities to render Typst templates to PDF files.
It replaces WeasyPrint for static PDF generation.
"""

import subprocess
import tempfile
import os
import shutil
from pathlib import Path
from django.conf import settings
from django.template.loader import render_to_string
from django.core.exceptions import ImproperlyConfigured


class TypstCompilationError(Exception):
    """Raised when Typst compilation fails"""
    pass


class TypstRenderer:
    """Utility class to render Typst templates to PDF"""

    @staticmethod
    def check_typst_installed():
        """
        Check if Typst CLI is installed and accessible

        Raises:
            ImproperlyConfigured: If Typst CLI is not found
        """
        if not shutil.which('typst'):
            raise ImproperlyConfigured(
                "Typst CLI not found. Please install Typst from https://typst.app\n"
                "macOS: brew install typst\n"
                "Linux: curl -fsSL https://typst.app/install.sh | sh\n"
                "Windows: winget install typst"
            )

    @staticmethod
    def render_template(template_name, context):
        """
        Render a single Typst template with context data

        Args:
            template_name: Name of .typ template file (e.g., 'quote_cover.typ')
            context: Dictionary with template variables

        Returns:
            bytes: PDF file content

        Raises:
            TypstCompilationError: If Typst compilation fails
        """
        TypstRenderer.check_typst_installed()

        # Render Typst template with Django template engine
        # This allows us to use {{ variable }} syntax in .typ files
        typst_content = render_to_string(
            f'pdfs/typst/{template_name}',
            context
        )

        # Create temporary file for Typst source
        with tempfile.NamedTemporaryFile(
            mode='w',
            suffix='.typ',
            delete=False,
            encoding='utf-8'
        ) as typ_file:
            typ_file.write(typst_content)
            typ_path = typ_file.name

        try:
            # Compile with Typst CLI
            pdf_path = typ_path.replace('.typ', '.pdf')

            result = subprocess.run(
                ['typst', 'compile', typ_path, pdf_path],
                capture_output=True,
                text=True,
                timeout=30  # 30 second timeout
            )

            if result.returncode != 0:
                raise TypstCompilationError(
                    f"Typst compilation failed:\n"
                    f"stdout: {result.stdout}\n"
                    f"stderr: {result.stderr}"
                )

            # Read generated PDF
            with open(pdf_path, 'rb') as pdf_file:
                pdf_content = pdf_file.read()

            return pdf_content

        except subprocess.TimeoutExpired:
            raise TypstCompilationError("Typst compilation timed out after 30 seconds")

        except FileNotFoundError as e:
            raise TypstCompilationError(f"Error reading generated PDF: {e}")

        finally:
            # Cleanup temp files
            try:
                if os.path.exists(typ_path):
                    os.unlink(typ_path)
                if 'pdf_path' in locals() and os.path.exists(pdf_path):
                    os.unlink(pdf_path)
            except Exception:
                pass  # Ignore cleanup errors

    @staticmethod
    def render_multi_page(templates, context):
        """
        Render multiple Typst templates and combine into one PDF

        This is useful for creating multi-page documents like a quote
        with a cover page and details page.

        Args:
            templates: List of template names (e.g., ['quote_cover.typ', 'quote_details.typ'])
            context: Dictionary with template variables

        Returns:
            bytes: Combined PDF content

        Raises:
            TypstCompilationError: If Typst compilation fails
        """
        TypstRenderer.check_typst_installed()

        # Render each template and combine with page breaks
        combined_content = []

        for i, template in enumerate(templates):
            typst_content = render_to_string(
                f'pdfs/typst/{template}',
                context
            )
            combined_content.append(typst_content)

            # Add page break between templates (but not after the last one)
            if i < len(templates) - 1:
                combined_content.append('\n#pagebreak()\n')

        full_typst = '\n\n'.join(combined_content)

        # Create temporary file for combined Typst source
        with tempfile.NamedTemporaryFile(
            mode='w',
            suffix='.typ',
            delete=False,
            encoding='utf-8'
        ) as typ_file:
            typ_file.write(full_typst)
            typ_path = typ_file.name

        try:
            pdf_path = typ_path.replace('.typ', '.pdf')

            result = subprocess.run(
                ['typst', 'compile', typ_path, pdf_path],
                capture_output=True,
                text=True,
                timeout=30
            )

            if result.returncode != 0:
                raise TypstCompilationError(
                    f"Typst compilation failed:\n"
                    f"stdout: {result.stdout}\n"
                    f"stderr: {result.stderr}"
                )

            with open(pdf_path, 'rb') as pdf_file:
                return pdf_file.read()

        except subprocess.TimeoutExpired:
            raise TypstCompilationError("Typst compilation timed out after 30 seconds")

        except FileNotFoundError as e:
            raise TypstCompilationError(f"Error reading generated PDF: {e}")

        finally:
            # Cleanup temp files
            try:
                if os.path.exists(typ_path):
                    os.unlink(typ_path)
                if 'pdf_path' in locals() and os.path.exists(pdf_path):
                    os.unlink(pdf_path)
            except Exception:
                pass  # Ignore cleanup errors
