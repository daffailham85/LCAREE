import os
import django
from datetime import date, timedelta, time
import random

os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'LCAREE.settings')
django.setup()

from nails.models import Pelanggan, Petugas, TipeLayanan, Reservasi, DetailReservasi

# Bersihkan semua data lama
print("Menghapus data lama...")
DetailReservasi.objects.all().delete()
Reservasi.objects.all().delete()
TipeLayanan.objects.all().delete()
Petugas.objects.all().delete()
Pelanggan.objects.all().delete()
print("✓ Semua data lama berhasil dihapus.\n")

# 1. Dummy Petugas
print("Membuat data Petugas...")
petugas_data = [
    ('Salsa', 'Nail Artist'),
    ('Rani', 'Nail Artist'),
    ('Nadya', 'Admin'),
    ('Bella', 'Kasir'),
    ('Dewi', 'Owner'),
]

for nama, jabatan in petugas_data:
    Petugas.objects.create(
        nama_petugas=nama,
        jabatan=jabatan
    )
print(f"✓ {Petugas.objects.count()} Petugas berhasil dibuat.\n")

# 2. Dummy Layanan Nail Art
print("Membuat data Layanan...")
layanan_data = [
    ("Basic Nail Art", 50000, time(0, 30)),
    ("Premium Nail Art", 95000, time(1, 0)),
    ("Gel Polish", 70000, time(0, 45)),
    ("Nail Extension", 150000, time(1, 30)),
    ("Nail Treatment", 45000, time(0, 25)),
    ("Remover", 20000, time(0, 15)),
    ("Ombre Nails", 80000, time(0, 50)),
    ("Hand Spa", 60000, time(0, 40)),
]

for nama, harga, durasi in layanan_data:
    TipeLayanan.objects.create(
        nama_layanan=nama,
        harga_dasar=harga,
        estimasi_durasi=durasi
    )
print(f"✓ {TipeLayanan.objects.count()} Layanan berhasil dibuat.\n")

# 3. Dummy Pelanggan
print("Membuat data Pelanggan...")
pelanggan_data = [
    "Aulia", "Bella", "Cindy", "Dewi", "Eka",
    "Fitri", "Gita", "Hana", "Intan", "Joko",
    "Kartika", "Linda", "Maya", "Nisa", "Olivia"
]

for nama in pelanggan_data:
    Pelanggan.objects.create(
        nama_pelanggan=nama,
        alamat=f"Jl. Mawar No. {random.randint(1, 100)}, Malang",
        no_telepon=81200000000 + random.randint(100000, 999999)
    )
print(f"✓ {Pelanggan.objects.count()} Pelanggan berhasil dibuat.\n")

# 4. Dummy Reservasi + Detail
print("Membuat data Reservasi dan Detail...")
pelanggan_all = list(Pelanggan.objects.all())
petugas_all = list(Petugas.objects.all())
layanan_all = list(TipeLayanan.objects.all())

base_date = date.today() - timedelta(days=180)

for i in range(50):  # 50 reservasi
    pelanggan = random.choice(pelanggan_all)
    petugas = random.choice(petugas_all)

    # Random tanggal dalam 6 bulan terakhir
    tanggal = base_date + timedelta(days=random.randint(0, 180))
    
    # Random waktu kerja 09:00 - 18:00
    waktu = time(random.randint(9, 18), random.choice([0, 15, 30, 45]))

    # Buat reservasi
    reserv = Reservasi.objects.create(
        id_pelanggan=pelanggan,
        id_petugas=petugas,
        tanggal_reservasi=tanggal,
        waktu_reservasi=waktu
    )

    # Buat detail dengan 1-3 layanan random
    num_layanan = random.randint(1, 3)
    selected_layanan = random.sample(layanan_all, num_layanan)
    
    for layanan in selected_layanan:
        DetailReservasi.objects.create(
            id_reservasi=reserv,
            id_layanan=layanan,
            harga_final=layanan.harga_dasar
        )

print(f"✓ {Reservasi.objects.count()} Reservasi berhasil dibuat.")
print(f"✓ {DetailReservasi.objects.count()} Detail Reservasi berhasil dibuat.\n")

# Summary
print("=" * 50)
print("SUMMARY - DATA BERHASIL DIBUAT")
print("=" * 50)
print(f"Total Pelanggan      : {Pelanggan.objects.count()}")
print(f"Total Petugas        : {Petugas.objects.count()}")
print(f"Total Layanan        : {TipeLayanan.objects.count()}")
print(f"Total Reservasi      : {Reservasi.objects.count()}")
print(f"Total Detail         : {DetailReservasi.objects.count()}")
print("=" * 50)
print("\n✅ Dummy data berhasil dibuat! Silahkan refresh dashboard.\n")