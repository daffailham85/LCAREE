from django.shortcuts import render, redirect
from . import models
from .decorators import role_required
from django.http import HttpResponse
from django.contrib import messages
from django.contrib.auth import login, logout, authenticate
from django.contrib.auth.decorators import login_required
from datetime import datetime
from django.db.models import Count
import math
from xhtml2pdf import pisa
from django.template.loader import render_to_string
from django.urls import reverse


def round_up_to_multiple(value, multiple):
    return math.ceil(value / multiple) * multiple


def format_rupiah(value):
    try:
        value = int(float(value))
        return "{:,}".format(value).replace(',', '.')
    except (ValueError, TypeError):
        return str(value)


# ==========================
# LOGIN SYSTEM
# ==========================

def loginview(request):
    """Tampilkan halaman login"""
    if request.user.is_authenticated:
        group = None
        if request.user.groups.exists():
            group = request.user.groups.all()[0].name

        # Redirect sesuai role
        if group == "petugas":
            return redirect("read_pelanggan")
        return redirect("dashboard")

    return render(request, "base/login.html")


def performlogin(request):
    """Proses login"""
    if request.method != "POST":
        return HttpResponse("Method not Allowed")

    username = request.POST.get("username", "")
    password = request.POST.get("password", "")

    user = authenticate(request, username=username, password=password)

    if user is None:
        messages.error(request, "❌ Username atau Password salah.")
        return redirect("login")

    login(request, user)

    if user.groups.filter(name="owner").exists():
        return redirect("dashboard")
    elif user.groups.filter(name="petugas").exists():
        return redirect("read_pelanggan")

    messages.error(request, "❌ Akses ditolak.")
    return redirect("login")


@login_required(login_url="login")
def performlogout(request):
    logout(request)
    messages.success(request, "👋 Logout berhasil!")
    return redirect("login")


# ==========================
# DASHBOARD

@login_required(login_url="login")
@role_required(["owner"])
def base(request):
    # Hitung statistik dashboard
    total_pelanggan = models.Pelanggan.objects.count()
    total_petugas = models.Petugas.objects.count()
    total_tipelayanan = models.TipeLayanan.objects.count()
    total_reservasi = models.Reservasi.objects.count()

    ctx = {
        "total_pelanggan": total_pelanggan,
        "total_petugas": total_petugas,
        "total_tipelayanan": total_tipelayanan,
        "total_reservasi": total_reservasi,
    }

    return render(request, "base/dashboard.html", ctx)



# ==========================
# CRUD PELANGGAN
# ==========================

@login_required(login_url='login')
@role_required(['owner', 'petugas'])
def read_pelanggan(request):
    sort = request.GET.get("sort", "nama_pelanggan")
    order = request.GET.get("order", "asc")

    if order == "desc":
        data = models.Pelanggan.objects.all().order_by(f"-{sort}")
    else:
        data = models.Pelanggan.objects.all().order_by(sort)

    return render(request, "pelanggan/read_pelanggan.html", {
        "allpelanggan": data,
        "sort_by": sort,
        "order": order
    })


@login_required(login_url="login")
@role_required(["owner", "petugas"])
def create_pelanggan(request):
    if request.method == "GET":
        return render(request, "pelanggan/create_pelanggan.html")

    nama = request.POST.get("nama_pelanggan", "").strip()

    if not nama:
        messages.error(request, "Nama pelanggan tidak boleh kosong.")
        return redirect("create_pelanggan")

    if models.Pelanggan.objects.filter(nama_pelanggan__iexact=nama).exists():
        messages.error(request, "Nama pelanggan sudah terdaftar.")
        return redirect("create_pelanggan")

    models.Pelanggan(
        nama_pelanggan=nama,
        alamat=request.POST.get("alamat", ""),
        no_telepon=request.POST.get("no_telepon", "")
    ).save()

    messages.success(request, "Data pelanggan berhasil ditambahkan!")
    return redirect("read_pelanggan")


@login_required(login_url="login")
@role_required(["owner", "petugas"])
def update_pelanggan(request, id):
    try:
        obj = models.Pelanggan.objects.get(id_pelanggan=id)
    except:
        messages.error(request, "Pelanggan tidak ditemukan.")
        return redirect("read_pelanggan")

    if request.method == "GET":
        return render(request, "pelanggan/update_pelanggan.html", {"pelanggan": obj})

    nama = request.POST.get("nama_pelanggan", "").strip()

    if models.Pelanggan.objects.filter(nama_pelanggan__iexact=nama).exclude(id_pelanggan=id).exists():
        messages.error(request, "Nama sudah dipakai pelanggan lain.")
        return redirect("update_pelanggan", id=id)

    obj.nama_pelanggan = nama
    obj.alamat = request.POST.get("alamat", "")
    obj.no_telepon = request.POST.get("no_telepon", "")
    obj.save()

    messages.success(request, "Data pelanggan berhasil diperbarui!")
    return redirect("read_pelanggan")


@login_required(login_url="login")
@role_required(["owner"])
def delete_pelanggan(request, id):
    try:
        models.Pelanggan.objects.get(id_pelanggan=id).delete()
        messages.success(request, "Data pelanggan berhasil dihapus.")
    except:
        messages.error(request, "Pelanggan tidak ditemukan.")

    return redirect("read_pelanggan")


# ==========================
# CRUD PETUGAS
# ==========================

@login_required(login_url="login")
@role_required(["owner"])
def read_petugas(request):
    sort = request.GET.get("sort", "nama_petugas")
    order = request.GET.get("order", "asc")

    if order == "desc":
        data = models.Petugas.objects.all().order_by(f"-{sort}")
    else:
        data = models.Petugas.objects.all().order_by(sort)

    return render(request, "petugas/read_petugas.html", {
        "allpetugas": data,
        "sort_by": sort,
        "order": order
    })


@login_required(login_url="login")
@role_required(["owner"])
def create_petugas(request):
    if request.method == "GET":
        return render(request, "petugas/create_petugas.html")

    nama = request.POST.get("nama_petugas", "").strip()

    if models.Petugas.objects.filter(nama_petugas__iexact=nama).exists():
        messages.error(request, "Nama petugas sudah terdaftar.")
        return redirect("create_petugas")

    models.Petugas(
        nama_petugas=nama,
        jabatan=request.POST.get("jabatan", "")
    ).save()

    messages.success(request, "Data petugas berhasil ditambahkan!")
    return redirect("read_petugas")


@login_required(login_url="login")
@role_required(["owner"])
def update_petugas(request, id):
    try:
        obj = models.Petugas.objects.get(id_petugas=id)
    except:
        messages.error(request, "Petugas tidak ditemukan.")
        return redirect("read_petugas")

    if request.method == "GET":
        return render(request, "petugas/update_petugas.html", {"petugas": obj})

    nama = request.POST.get("nama_petugas", "").strip()

    if models.Petugas.objects.filter(nama_petugas__iexact=nama).exclude(id_petugas=id).exists():
        messages.error(request, "Nama sudah dipakai petugas lain.")
        return redirect("update_petugas", id=id)

    obj.nama_petugas = nama
    obj.jabatan = request.POST.get("jabatan", "")
    obj.save()

    messages.success(request, "Data petugas berhasil diperbarui!")
    return redirect("read_petugas")


@login_required(login_url="login")
@role_required(["owner"])
def delete_petugas(request, id):
    try:
        models.Petugas.objects.get(id_petugas=id).delete()
        messages.success(request, "Data petugas berhasil dihapus.")
    except:
        messages.error(request, "Petugas tidak ditemukan.")

    return redirect("read_petugas")


# ==========================
# CRUD TIPE LAYANAN
# ==========================

@login_required(login_url="login")
@role_required(["owner"])
def read_tipelayanan(request):
    sort = request.GET.get("sort", "nama_layanan")
    order = request.GET.get("order", "asc")

    if order == "desc":
        data = models.TipeLayanan.objects.all().order_by(f"-{sort}")
    else:
        data = models.TipeLayanan.objects.all().order_by(sort)

    return render(request, "tipelayanan/read_tipelayanan.html", {
        "alltipelayanan": data,
        "sort_by": sort,
        "order": order
    })


@login_required(login_url="login")
@role_required(["owner"])
def create_tipelayanan(request):
    if request.method == "GET":
        return render(request, "tipelayanan/create_tipelayanan.html")

    nama = request.POST.get("nama_layanan", "").strip()

    if models.TipeLayanan.objects.filter(nama_layanan__iexact=nama).exists():
        messages.error(request, "Nama layanan sudah ada.")
        return redirect("create_tipelayanan")

    models.TipeLayanan(
        nama_layanan=nama,
        estimasi_durasi=request.POST.get("estimasi_durasi", None),
        harga_dasar=request.POST.get("harga_dasar", 0)
    ).save()

    messages.success(request, "Data tipe layanan berhasil ditambah!")
    return redirect("read_tipelayanan")


@login_required(login_url="login")
@role_required(["owner"])
def update_tipelayanan(request, id):
    try:
        obj = models.TipeLayanan.objects.get(id_layanan=id)
    except:
        messages.error(request, "Tipe layanan tidak ditemukan.")
        return redirect("read_tipelayanan")

    if request.method == "GET":
        return render(request, "tipelayanan/update_tipelayanan.html", {"tipelayanan": obj})

    nama = request.POST.get("nama_layanan", "").strip()

    if models.TipeLayanan.objects.filter(nama_layanan__iexact=nama).exclude(id_layanan=id).exists():
        messages.error(request, "Nama sudah ada.")
        return redirect("update_tipelayanan", id=id)

    obj.nama_layanan = nama
    obj.estimasi_durasi = request.POST.get("estimasi_durasi", None)
    obj.harga_dasar = request.POST.get("harga_dasar", 0)
    obj.save()

    messages.success(request, "Data tipe layanan berhasil diperbarui!")
    return redirect("read_tipelayanan")


@login_required(login_url="login")
@role_required(["owner"])
def delete_tipelayanan(request, id):
    try:
        models.TipeLayanan.objects.get(id_layanan=id).delete()
        messages.success(request, "Data tipe layanan berhasil dihapus.")
    except:
        messages.error(request, "Data tidak ditemukan.")

    return redirect("read_tipelayanan")


# ==========================
# CRUD RESERVASI
# ==========================

@login_required(login_url="login")
@role_required(["owner", "petugas"])
def read_reservasi(request):
    sort = request.GET.get("sort", "tanggal_reservasi")
    order = request.GET.get("order", "asc")

    if order == "desc":
        data = models.Reservasi.objects.select_related("id_pelanggan", "id_petugas").all().order_by(f"-{sort}")
    else:
        data = models.Reservasi.objects.select_related("id_pelanggan", "id_petugas").all().order_by(sort)

    # Group details by reservasi and calculate totals
    details_grouped = {}
    totals = {}
    
    for d in models.DetailReservasi.objects.select_related("id_reservasi", "id_layanan").all():
        rid = d.id_reservasi.id_reservasi
        
        if rid not in details_grouped:
            details_grouped[rid] = []
            totals[rid] = 0
        
        details_grouped[rid].append(d)
        totals[rid] += float(d.harga_final)

    return render(request, "reservasi/read_reservasi.html", {
        "reservasiobj": data,
        "details_by_reservasi": details_grouped,
        "totals_by_reservasi": totals,
        "sort_by": sort,
        "order": order
    })


@login_required(login_url="login")
@role_required(["owner", "petugas"])
def create_reservasi(request):
    pelanggan = models.Pelanggan.objects.all()
    petugas = models.Petugas.objects.all()
    layanan = models.TipeLayanan.objects.all()

    if request.method == "GET":
        return render(request, "reservasi/create_reservasi.html", {
            "pelangganobj": pelanggan,
            "petugasobj": petugas,
            "layananobj": layanan
        })

    # simpan data
    r = models.Reservasi(
        id_pelanggan=models.Pelanggan.objects.get(id_pelanggan=request.POST.get("nama_pelanggan")),
        id_petugas=models.Petugas.objects.get(id_petugas=request.POST.get("nama_petugas")),
        tanggal_reservasi=request.POST.get("tanggal_reservasi"),
        waktu_reservasi=request.POST.get("waktu_reservasi")
    )
    r.save()

    for lid in request.POST.getlist("layanan_ids"):
        layanan_obj = models.TipeLayanan.objects.get(id_layanan=lid)
        models.DetailReservasi(
            id_reservasi=r,
            id_layanan=layanan_obj,
            harga_final=layanan_obj.harga_dasar
        ).save()

    messages.success(request, "Reservasi berhasil ditambahkan!")
    return redirect("read_reservasi")


@login_required(login_url="login")
@role_required(["owner", "petugas"])
def update_reservasi(request, id):
    try:
        obj = models.Reservasi.objects.get(id_reservasi=id)
    except:
        messages.error(request, "Reservasi tidak ditemukan.")
        return redirect("read_reservasi")

    if request.method == "GET":
        pelanggan = models.Pelanggan.objects.all()
        petugas = models.Petugas.objects.all()
        layanan = models.TipeLayanan.objects.all()
        details = models.DetailReservasi.objects.filter(id_reservasi=obj)
        return render(request, "reservasi/update_reservasi.html", {
            "getreservasi": obj,
            "detail_list": details,
            "pelangganobj": pelanggan,
            "petugasobj": petugas,
            "layananobj": layanan
        })

    obj.id_pelanggan = models.Pelanggan.objects.get(id_pelanggan=request.POST.get("nama_pelanggan"))
    obj.id_petugas = models.Petugas.objects.get(id_petugas=request.POST.get("nama_petugas"))
    obj.tanggal_reservasi = request.POST.get("tanggal_reservasi")
    obj.waktu_reservasi = request.POST.get("waktu_reservasi")
    obj.save()

    messages.success(request, "Reservasi berhasil diperbarui!")
    return redirect("read_reservasi")


@login_required(login_url="login")
@role_required(["owner", "petugas"])
def delete_reservasi(request, id):
    try:
        models.Reservasi.objects.get(id_reservasi=id).delete()
        messages.success(request, "Reservasi berhasil dihapus.")
    except:
        messages.error(request, "Reservasi tidak ditemukan.")

    return redirect("read_reservasi")


# ==========================
# DETAIL RESERVASI
# ==========================

@login_required(login_url="login")
@role_required(["owner", "petugas"])
def read_detailreservasi(request):
    data = models.DetailReservasi.objects.all()
    return render(request, "detailreservasi/read_detailreservasi.html", {
        "detailreservasiobj": data
    })


@login_required(login_url="login")
@role_required(["owner", "petugas"])
def create_detailreservasi(request):
    if request.method == "GET":
        return render(request, "detailreservasi/create_detailreservasi.html", {
            "reservasiobj": models.Reservasi.objects.all(),
            "layananobj": models.TipeLayanan.objects.all()
        })

    reservasi = models.Reservasi.objects.get(id_reservasi=request.POST.get("reservasi_id"))
    layanan = models.TipeLayanan.objects.get(id_layanan=request.POST.get("layanan_id"))

    if models.DetailReservasi.objects.filter(id_reservasi=reservasi, id_layanan=layanan).exists():
        messages.error(request, "Detail Reservasi sudah ada.")
        return redirect("create_detailreservasi")

    models.DetailReservasi(
        id_reservasi=reservasi,
        id_layanan=layanan,
        harga_final=layanan.harga_dasar
    ).save()

    messages.success(request, "Detail reservasi berhasil ditambahkan!")
    return redirect("read_detailreservasi")


@login_required(login_url="login")
@role_required(["owner", "petugas"])
def update_detailreservasi(request, id):
    try:
        obj = models.DetailReservasi.objects.get(id_detailreservasi=id)
    except:
        messages.error(request, "Detail tidak ditemukan.")
        return redirect("read_detailreservasi")

    if request.method == "GET":
        return render(request, "detailreservasi/update_detailreservasi.html", {
            "getdetailreservasi": obj,
            "reservasiobj": models.Reservasi.objects.all(),
            "layananobj": models.TipeLayanan.objects.all()
        })

    obj.id_reservasi = models.Reservasi.objects.get(id_reservasi=request.POST.get("reservasi_id"))
    obj.id_layanan = models.TipeLayanan.objects.get(id_layanan=request.POST.get("layanan_id"))
    obj.harga_final = request.POST.get("harga_final") or obj.id_layanan.harga_dasar
    obj.save()

    messages.success(request, "Detail reservasi berhasil diperbarui!")
    return redirect("read_detailreservasi")


@login_required(login_url="login")
@role_required(["owner", "petugas"])
def delete_detailreservasi(request, id):
    try:
        models.DetailReservasi.objects.get(id_detailreservasi=id).delete()
        messages.success(request, "Detail reservasi berhasil dihapus.")
    except:
        messages.error(request, "Detail tidak ditemukan.")

    return redirect("read_detailreservasi")


# ==========================
# LAPORAN TRANSAKSI
# ==========================

@login_required(login_url="login")
@role_required(["owner", "petugas"])
def laporan_transaksi(request):
    start = request.GET.get("start_date")
    end = request.GET.get("end_date")

    details = models.DetailReservasi.objects.select_related(
        "id_reservasi", "id_reservasi__id_pelanggan", "id_layanan"
    ).all()

    if start and end:
        details = details.filter(
            id_reservasi__tanggal_reservasi__gte=start,
            id_reservasi__tanggal_reservasi__lte=end
        )

    laporan = {}
    for d in details:
        rid = d.id_reservasi.id_reservasi

        if rid not in laporan:
            laporan[rid] = {
                "id_reservasi": rid,
                "nama_pelanggan": d.id_reservasi.id_pelanggan.nama_pelanggan,
                "tanggal_reservasi": d.id_reservasi.tanggal_reservasi,
                "waktu_reservasi": d.id_reservasi.waktu_reservasi,
                "total": 0,
                "details": []
            }

        laporan[rid]["details"].append({
            "nama_layanan": d.id_layanan.nama_layanan,
            "harga_final": float(d.harga_final)
        })

        laporan[rid]["total"] += float(d.harga_final)

    total_all = sum(r["total"] for r in laporan.values())

    return render(request, "laporan_transaksi/read_laporan_transaksi.html", {
        "transaction_reports": laporan.values(),
        "total_all": total_all,
        "start_date": start,
        "end_date": end
    })


# ==========================
# PDF EXPORT
# ==========================

def generate_pdf(html_string):
    import io
    pdf = io.BytesIO()
    pisa_status = pisa.CreatePDF(html_string, dest=pdf)
    if pisa_status.err:
        return None
    return pdf.getvalue()


@login_required(login_url="login")
@role_required(["owner", "petugas"])
def nota_reservasi_pdf(request, id):
    try:
        reservasi = models.Reservasi.objects.get(id_reservasi=id)
    except:
        return HttpResponse("Reservasi tidak ditemukan")

    details = models.DetailReservasi.objects.filter(id_reservasi=reservasi)
    total = sum([float(d.harga_final) for d in details])

    html = render_to_string("reservasi/nota_pdf.html", {
        "reservasi": reservasi,
        "details": details,
        "total": total,
        "format_rupiah": format_rupiah,
    })

    pdf = generate_pdf(html)

    if pdf is None:
        return HttpResponse("Gagal membuat PDF")

    response = HttpResponse(pdf, content_type="application/pdf")
    response["Content-Disposition"] = f"attachment; filename=nota-{id}.pdf"
    return response

# ...existing code...
from django.http import HttpResponse

def dashboard_test(request):
    return HttpResponse("DASHBOARD OK")
# ...existing code...
