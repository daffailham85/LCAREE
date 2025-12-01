from django.contrib import admin
from .models import Pelanggan, Petugas, TipeLayanan, Reservasi, DetailReservasi

admin.site.register(Pelanggan)
admin.site.register(Petugas)
admin.site.register(TipeLayanan)
admin.site.register(Reservasi)
admin.site.register(DetailReservasi)