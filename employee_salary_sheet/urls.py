from django.urls import path
from . import views
urlpatterns = [
    path('salary-sheet/', views.page, name='salary_sheet_page'),
    path('salary-sheet/preview/', views.preview, name='salary_sheet_preview'),
    path('salary-sheet/save/', views.save, name='salary_sheet_save'),
    path('salary-sheet/edit/', views.edit, name='salary_sheet_edit'),
    path('salary-sheet/update/', views.update, name='salary_sheet_update'),
    path('salary-sheet/delete/', views.delete, name='salary_sheet_delete'),
    path('salary-month-combo/', views.salary_month_combo, name='salary_month_combo'),
    path('salary-year-combo/', views.salary_year_combo, name='salary_year_combo'),
    path('salary-sheet/slip/', views.salary_slip_preview, name='salary_slip_preview'),
    path('salary-sheet/report/pdf/', views.salary_sheet_report_pdf, name='salary_sheet_report_pdf'),

]
