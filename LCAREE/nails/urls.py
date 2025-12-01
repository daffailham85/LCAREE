from django.urls import path
from . import views

urlpatterns = [
    # AUTH
    path('', views.loginview, name='login'),
    path('performlogin/', views.performlogin, name='performlogin'),
    path('performlogout/', views.performlogout, name='performlogout'),
    path('logout/', views.performlogout, name='logout'),

    # DASHBOARD
    path('base/', views.base, name='base'),
    path('dashboard/', views.base, name='dashboard'),

    # CRUD PELANGGAN
    path('create_pelanggan/', views.create_pelanggan, name='create_pelanggan'),
    path('create_customer/', views.create_pelanggan, name='create_customer'),
    path('read_pelanggan/', views.read_pelanggan, name='read_pelanggan'),
    path('update_pelanggan/<str:id>/', views.update_pelanggan, name='update_pelanggan'),
    path('delete_pelanggan/<str:id>/', views.delete_pelanggan, name='delete_pelanggan'),

    # CRUD PETUGAS
    path('create_petugas/', views.create_petugas, name='create_petugas'),
    path('read_petugas/', views.read_petugas, name='read_petugas'),
    path('update_petugas/<str:id>/', views.update_petugas, name='update_petugas'),
    path('delete_petugas/<str:id>/', views.delete_petugas, name='delete_petugas'),

    # CRUD TIPE LAYANAN
    path('read_tipelayanan/', views.read_tipelayanan, name='read_tipelayanan'),
    path('create_tipelayanan/', views.create_tipelayanan, name='create_tipelayanan'),
    path('update_tipelayanan/<int:id>/', views.update_tipelayanan, name='update_tipelayanan'),
    path('delete_tipelayanan/<int:id>/', views.delete_tipelayanan, name='delete_tipelayanan'),

    # CRUD RESERVASI
    path('create_reservasi/', views.create_reservasi, name='create_reservasi'),
    path('read_reservasi/', views.read_reservasi, name='read_reservasi'),
    path('update_reservasi/<str:id>/', views.update_reservasi, name='update_reservasi'),
    path('delete_reservasi/<str:id>/', views.delete_reservasi, name='delete_reservasi'),

    # CRUD DETAIL RESERVASI
    path('create_detailreservasi/', views.create_detailreservasi, name='create_detailreservasi'),
    path('read_detailreservasi/', views.read_detailreservasi, name='read_detailreservasi'),
    path('update_detailreservasi/<str:id>/', views.update_detailreservasi, name='update_detailreservasi'),
    path('delete_detailreservasi/<str:id>/', views.delete_detailreservasi, name='delete_detailreservasi'),

    # LAPORAN & EXPORT
    path('laporan_transaksi/', views.laporan_transaksi, name='laporan_transaksi'),
    path('reservasi/nota/<int:id>/', views.nota_reservasi_pdf, name='nota_reservasi_pdf'),

    # test
    path('dashboard-test/', views.dashboard_test, name='dashboard_test'),
]