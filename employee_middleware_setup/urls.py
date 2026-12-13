from django.urls import path
from . import views

urlpatterns = [
path('salary-middleware/', views.page, name='salary_middleware_page'),
path('salary-middleware/get/', views.get_middleware, name='salary_middleware_get'),
path('salary-middleware/save/', views.save_middleware, name='salary_middleware_save'),
path('salary-middleware/update/', views.update_middleware, name='salary_middleware_update'),
path('salary-middleware/delete/', views.delete_middleware, name='salary_middleware_delete'),
path('salary-middleware/duplicate-check-salary-sheet/', views.duplicate_check_salary_sheet, name='duplicate_check_salary_sheet'),
path('salary-middleware/save-to-salary-sheet/', views.save_to_salary_sheet, name='save_to_salary_sheet'),
path('salary-middleware/import-from-setup/', views.import_from_setup, name='salary_middleware_import'),

]
