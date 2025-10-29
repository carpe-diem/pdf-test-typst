from django.urls import path
from . import views

urlpatterns = [
    path('', views.HomeView.as_view(), name='home'),

    # Method 1: Typst + ReportLab + PyPDF2
    path('method1/create/', views.CreateAEGuideView.as_view(), name='method1_create'),
    path('method1/filled-pdf/<int:guide_id>/', views.GenerateAEGuidePDFView.as_view(), name='method1_filled_pdf'),
    path('method1/blank-form/', views.GenerateAEBlankFormView.as_view(), name='method1_blank_form'),
    path('method1/upload/', views.UploadAEGuideFormView.as_view(), name='method1_upload'),
    path('method1/success/<int:guide_id>/', views.AEUploadSuccessView.as_view(), name='method1_success'),

    # Method 2: Typst + LibreOffice ODT + PyPDF2
    path('method2/create/', views.CreateAEGuideView.as_view(), name='method2_create'),
    path('method2/filled-pdf/<int:guide_id>/', views.GenerateAEGuidePDFView.as_view(), name='method2_filled_pdf'),
    path('method2/static-form/', views.Method2StaticFormView.as_view(), name='method2_static_form'),
    path('method2/upload/', views.Method2UploadView.as_view(), name='method2_upload'),
    path('method2/success/<int:guide_id>/', views.Method2SuccessView.as_view(), name='method2_success'),

    # Method 3: Pure ReportLab + PyPDF2
    path('method3/create/', views.Method3CreateView.as_view(), name='method3_create'),
    path('method3/filled-pdf/<int:guide_id>/', views.Method3FilledPDFView.as_view(), name='method3_filled_pdf'),
    path('method3/blank-form/', views.Method3BlankFormView.as_view(), name='method3_blank_form'),
    path('method3/upload/', views.Method3UploadView.as_view(), name='method3_upload'),
    path('method3/success/<int:guide_id>/', views.Method3SuccessView.as_view(), name='method3_success'),

    path('ae-guide/list/', views.AEGuideListView.as_view(), name='ae_guide_list'),
    path('ae-guide/create/', views.CreateAEGuideView.as_view(), name='ae_guide_create'),
    path('ae-guide/pdf/<int:guide_id>/', views.GenerateAEGuidePDFView.as_view(), name='ae_guide_pdf'),
    path('ae-guide/blank-form/', views.GenerateAEBlankFormView.as_view(), name='ae_blank_form'),
    path('ae-guide/upload/', views.UploadAEGuideFormView.as_view(), name='ae_upload_form'),
    path('ae-guide/upload/success/<int:guide_id>/', views.AEUploadSuccessView.as_view(), name='ae_upload_success'),
]
