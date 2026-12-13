from django.urls import path
from . import views


urlpatterns = [
    path('bed-transfer/', views.add_bed_transfer, name='add_bed_transfer'),
    path('bed-transfer/save/', views.save_bed_transfer, name='save_bed_transfer'),
    path('bed-transfer/update/', views.update_bed_transfer, name='update_bed_transfer'),
    path('bed-transfer/load/', views.load_bed_transfer, name='load_bed_transfer'),
    path('bed-transfer/remove/', views.remove_bed_transfer, name='remove_bed_transfer'),
    path('bed-transfer/guest-search/', views.search_bed_guest, name='search_bed_guest'),
    path('bed-transfer/bed-status/', views.load_bed_status, name='load_bed_status'),
    path('bed-transfer/category-combo/', views.load_bed_category_combo, name='load_bed_category_combo'),
    path('bed-transfer/bed-combo/', views.load_vacant_bed_combo, name='load_vacant_bed_combo'),
]