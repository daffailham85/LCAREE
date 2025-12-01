import os
import django
from datetime import date, timedelta, time, datetime
import random

os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'Lcare.settings')
django.setup()

from nails.models import Pelanggan, Petugas, TipeLayanan, Reservasi, DetailReservasi

# Bersihkan semua data lama
Pelanggan.objects.all().delete()
Petugas.objects.all().delete()
TipeLayanan.objects.all().delete()
Reservasi.objects.all().delete()
DetailReservasi.objects.all().delete()

print("All data deleted.\n")

# 1. Dummy Petugas
petugas_list = [
    Petugas(nama_petugas='Salsa', jabatan='Nail Artist'),
    Petugas(nama_petugas='Rani', jabatan='Nail Artist'),
    Petugas(nama_petugas='Nadya', jabatan='Admin'),
    Petugas(nama_petugas='Bella', jabatan='Kasir'),
    Petugas(nama_petugas='Dewi', jabatan='Owner'),
]
Petugas.objects.bulk_create(petugas_list)
print("Dummy Petugas created.\n")

# 2. Dummy Layanan Nail Art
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

print("Dummy Layanan Nail Art created.\n")

# 3. Dummy Pelanggan
pelanggan_data = [
    "Aulia", "Bella", "Cindy", "Dewi", "Eka",
    "Fitri", "Gita", "Hana", "Intan", "Joko"
]

for p in pelanggan_data:
    Pelanggan.objects.create(
        nama_pelanggan=p,
        alamat=f"Jl. Mawar No. {random.randint(1,100)}",
        no_telepon=81200000000 + random.randint(100,999)
    )

print("Dummy Pelanggan created.\n")

# 4. Dummy Reservasi
pelanggan_all = list(Pelanggan.objects.all())
petugas_all = list(Petugas.objects.all())
layanan_all = list(TipeLayanan.objects.all())

reservasi_list = []

base_date = date.today() - timedelta(days=180)

for i in range(40):  # 40 reservasi
    pelanggan = random.choice(pelanggan_all)
    petugas = random.choice(petugas_all)

    tanggal = base_date + timedelta(days=random.randint(0, 180))
    waktu = time(random.randint(9, 18), random.choice([0, 15, 30, 45]))

    # generate no_reservasi
    date_str = tanggal.strftime('%Y%m%d')
    existing = Reservasi.objects.filter(no_reservasi__startswith=f"RES-{date_str}-").values_list("no_reservasi", flat=True)
    seqs = [int(x.split("-")[-1]) for x in existing] if existing else []
    next_seq = max(seqs) + 1 if seqs else 1
    no_reservasi = f"RES-{date_str}-{next_seq:04d}"

    reserv = Reservasi.objects.create(
        no_reservasi=no_reservasi,
        id_pelanggan=pelanggan,
        id_petugas=petugas,
        tanggal_reservasi=tanggal,
        waktu_reservasi=waktu
    )

    # buat detail 1–3 layanan
    for j in range(random.randint(1, 3)):
        layanan = random.choice(layanan_all)
        DetailReservasi.objects.create(
            id_reservasi=reserv,
            id_layanan=layanan,
            harga_final=layanan.harga_dasar
        )

print("Dummy Reservasi + DetailReservasi created.\n")
print("=== DONE: Dummy data berhasil dibuat ===")
