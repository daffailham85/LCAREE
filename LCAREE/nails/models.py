from django.db import models

# Create your models here.
class Pelanggan(models.Model):
    id_pelanggan = models.AutoField(primary_key=True)
    nama_pelanggan = models.CharField(max_length=100)
    alamat = models.TextField(blank=True, null=True)
    no_telepon = models.PositiveBigIntegerField()

    def __str__(self):
        return str(self.nama_pelanggan)

class Petugas(models.Model):
    id_petugas = models.AutoField(primary_key=True)
    nama_petugas = models.CharField(max_length=100)
    jabatan = models.TextField(blank=True, null=True)

    def __str__(self):
        return str(self.nama_petugas)

class TipeLayanan(models.Model):
    id_layanan = models.AutoField(primary_key=True)
    nama_layanan = models.CharField(max_length=100, unique=True)
    harga_dasar = models.IntegerField()
    estimasi_durasi = models.TimeField(null=True, blank=True)

    def __str__(self):
        return self.nama_layanan

class Reservasi(models.Model):
    id_reservasi = models.AutoField(primary_key=True)
    id_pelanggan = models.ForeignKey(Pelanggan,on_delete=models.CASCADE)
    id_petugas = models.ForeignKey(Petugas,on_delete=models.CASCADE)
    tanggal_reservasi = models.DateField()
    waktu_reservasi = models.TimeField(null=True, blank=True)

    def __str__(self):
        return str(self.id_pelanggan)

class DetailReservasi(models.Model):
    id_detailreservasi = models.AutoField(primary_key=True)
    id_reservasi = models.ForeignKey(Reservasi, on_delete=models.CASCADE)
    id_layanan = models.ForeignKey(TipeLayanan, on_delete=models.CASCADE)
    harga_final = models.DecimalField(max_digits=12, decimal_places=2)

    def __str__(self):
        return str(self.id_detailreservasi)
