from django.template.defaultfilters import date
from .forms import (NhanVienForm,KhachHangForm, LoaiPhongForm, GiaPhongForm,
                    PhongForm, DangNhapForm, DatPhongForm)
from .momo_test import create_momo_payment
# from .momo_test import ACCESS_KEY, SECRET_KEY, IPN_URL, PARTNER_CODE, RETURN_URL
from django.db.models import Exists, OuterRef, Q, Sum, Count, F
from functools import wraps
from django.http import HttpResponseForbidden, JsonResponse
from .models import (NhanVien, TaiKhoan, LoaiPhong, KhachHang, DatPhong,
                     ThanhToan, DichVu, ChiTietDichVu, PhuThuPhong,
                     KhachHangPhuThuoc, KhachHangPhuThuoc_DatPhong, GiaPhongTheoMua)
from datetime import date, datetime
from django.templatetags.static import static
from django.utils.dateparse import parse_date
from django.contrib import messages
from .utils import (cap_nhat_dich_vu_tu_form, tinh_tien_phong,
                    tinh_tien_dich_vu, tinh_tien_phat, lay_gia_theo_ngay,
                    huy_dat_phong, lay_dich_vu_datphong)
from django.views.decorators.http import require_GET
from decimal import Decimal
from django.shortcuts import render, redirect, get_object_or_404
from .models import Phong, ChiTietDatPhong
from django.template.loader import render_to_string
import json
from django.views.decorators.csrf import csrf_exempt
from django.db.models.functions import TruncDay, TruncMonth, TruncYear
from django.utils import timezone
import os
import io
from django.conf import settings
from django.http import FileResponse
from reportlab.lib.pagesizes import A4
from reportlab.lib.units import mm
from reportlab.lib import colors
from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer, Table, TableStyle
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont
from django.contrib.auth.hashers import make_password, check_password


def login_required_custom(view_func):
    def wrapper(request, *args, **kwargs):
        if not request.session.get('ten_dang_nhap'):
            return redirect(f"/dang-nhap/?next={request.path}")
        return view_func(request, *args, **kwargs)
    return wrapper

# def dang_nhap(request):
#     next_url = request.GET.get('next')  # lấy đường dẫn muốn tới trước khi login
#     form = DangNhapForm(request.POST or None)
#
#     if request.method == "POST" and form.is_valid():
#         ten_dang_nhap = form.cleaned_data['ten_dang_nhap']
#         mat_khau = form.cleaned_data['mat_khau']
#
#         try:
#             tk = TaiKhoan.objects.get(ten_dang_nhap=ten_dang_nhap, mat_khau=mat_khau)
#             request.session['ten_dang_nhap'] = tk.ten_dang_nhap
#             request.session['vai_tro'] = tk.vai_tro
#
#             # Nếu có next thì redirect tới next, ngược lại về home
#             return redirect(next_url if next_url else 'home')
#
#         except TaiKhoan.DoesNotExist:
#             messages.error(request, "Sai tên đăng nhập hoặc mật khẩu!")
#
#     return render(request, 'dang_nhap.html', {'form': form, 'next': next_url})
def dang_nhap(request):
    next_url = request.GET.get('next')
    form = DangNhapForm(request.POST or None)

    if request.method == "POST" and form.is_valid():
        ten_dang_nhap = form.cleaned_data['ten_dang_nhap']
        mat_khau = form.cleaned_data['mat_khau']

        try:
            tk = TaiKhoan.objects.get(ten_dang_nhap=ten_dang_nhap)
            if check_password(mat_khau, tk.mat_khau):  # 🔒 Kiểm tra hash
                request.session['ten_dang_nhap'] = tk.ten_dang_nhap
                request.session['vai_tro'] = tk.vai_tro
                return redirect(next_url if next_url else 'home')
            else:
                messages.error(request, "Sai tên đăng nhập hoặc mật khẩu!")
        except TaiKhoan.DoesNotExist:
            messages.error(request, "Sai tên đăng nhập hoặc mật khẩu!")

    return render(request, 'dang_nhap.html', {'form': form, 'next': next_url})

def dang_xuat(request):
    request.session.flush()  # xóa session
    return redirect('home')



def role_required(*roles):
    """
    Decorator kiểm tra vai trò người dùng từ session.
    Dùng: @role_required("Quản lý") hoặc @role_required("Quản lý", "Admin")
    """
    def decorator(view_func):
        @wraps(view_func)
        def _wrapped_view(request, *args, **kwargs):
            user_role = request.session.get("vai_tro")
            if user_role in roles:
                return view_func(request, *args, **kwargs)
            # Nếu chưa đăng nhập thì chuyển hướng login
            if not user_role:
                return redirect("login")
            # Nếu sai vai trò thì cấm truy cập
            return HttpResponseForbidden("Bạn không có quyền truy cập")
        return _wrapped_view
    return decorator


@role_required("Quản lý")
@login_required_custom
def danh_sach_nhanvien(request):
    keyword = request.GET.get('search', '')
    if keyword:
        nhanviens = NhanVien.objects.filter(
            Q(ho_ten__icontains=keyword) | Q(email__icontains=keyword) | Q(so_dien_thoai__icontains=keyword)
        )
    else:
        nhanviens = NhanVien.objects.all()
    return render(request, 'nhanvien_list.html', {'nhanviens': nhanviens, 'search': keyword})

def them_nhanvien(request):
    if request.method == 'POST':
        form = NhanVienForm(request.POST)
        if form.is_valid():
            form.save()
            return redirect('danh_sach_nhanvien')
    else:
        form = NhanVienForm()
    return render(request, 'nhanvien_form.html', {'form': form})

def sua_nhanvien(request, pk):
    nv = get_object_or_404(NhanVien, pk=pk)
    if request.method == 'POST':
        form = NhanVienForm(request.POST, instance=nv)
        if form.is_valid():
            form.save()
            return redirect('danh_sach_nhanvien')
    else:
        form = NhanVienForm(instance=nv)
    return render(request, 'nhanvien_form.html', {'form': form})
def them_nhanvien_ajax(request):
    if request.method == "POST":
        form = NhanVienForm(request.POST)
        if form.is_valid():
            form.save()
            return JsonResponse({"success": True})
    else:
        form = NhanVienForm()

    html_form = render_to_string("nhanvien_form.html", {"form": form}, request=request)
    return JsonResponse({"success": False, "html_form": html_form})


def sua_nhanvien_ajax(request, pk):
    nv = get_object_or_404(NhanVien, pk=pk)
    if request.method == "POST":
        form = NhanVienForm(request.POST, instance=nv)
        if form.is_valid():
            form.save()
            return JsonResponse({"success": True})
    else:
        form = NhanVienForm(instance=nv)

    html_form = render_to_string("nhanvien_form.html", {"form": form}, request=request)
    return JsonResponse({"success": False, "html_form": html_form})

def xoa_nhanvien_ajax(request, pk):
    nv = get_object_or_404(NhanVien, pk=pk)

    if request.method == "POST":
        nv.delete()
        return JsonResponse({"success": True})

    # GET → render form xác nhận
    html_form = render_to_string("nhanvien_xoa_form.html", {"nv": nv}, request=request)
    return JsonResponse({"success": False, "html_form": html_form})



def tao_tai_khoan(request):
    # Lấy danh sách nhân viên chưa có tài khoản
    nhan_vien_chua_co_tk = NhanVien.objects.exclude(manv__in=TaiKhoan.objects.values_list("ma_nv", flat=True))

    if request.method == "POST":
        ten_dang_nhap = request.POST.get("ten_dang_nhap")
        mat_khau = request.POST.get("mat_khau")
        ma_nv = request.POST.get("ma_nv")
        vai_tro = request.POST.get("vai_tro")

        if not ma_nv:
            messages.error(request, "Vui lòng chọn nhân viên")
        elif TaiKhoan.objects.filter(ten_dang_nhap=ten_dang_nhap).exists():
            messages.error(request, "Tên đăng nhập đã tồn tại!")
        else:
            TaiKhoan.objects.create(
                ten_dang_nhap=ten_dang_nhap,
                mat_khau=make_password(mat_khau),
                ma_nv_id=ma_nv,
                vai_tro=vai_tro
            )
            messages.success(request, "Tạo tài khoản thành công!")
            return redirect("danh_sach_nhanvien")

    return render(request, "taikhoan/tao_tai_khoan.html", {
        "nhanviens": nhan_vien_chua_co_tk
    })
@login_required_custom
def doi_mat_khau(request):
    ten_dang_nhap = request.session.get("ten_dang_nhap")
    if not ten_dang_nhap:
        return redirect("dang_nhap")

    try:
        user = TaiKhoan.objects.get(ten_dang_nhap=ten_dang_nhap)
    except TaiKhoan.DoesNotExist:
        messages.error(request, "Người dùng không tồn tại.")
        return redirect("dang_nhap")

    if request.method == "POST":
        matkhau_cu = request.POST.get("matkhau_cu")
        matkhau_moi = request.POST.get("matkhau_moi")
        xacnhan_mk = request.POST.get("xacnhan_mk")

        if not check_password(matkhau_cu, user.mat_khau):
            messages.error(request, "Mật khẩu cũ không đúng.")
        elif matkhau_moi != xacnhan_mk:
            messages.error(request, "Mật khẩu mới và xác nhận không khớp.")
        else:
            user.mat_khau = make_password(matkhau_moi)
            user.save()
            messages.success(request, "Đổi mật khẩu thành công.")
            return redirect("home")

    return render(request, "taikhoan/doi_mat_khau.html")


@role_required("Quản lý")
def dat_lai_mat_khau(request, pk):  # pk = manv
    user = get_object_or_404(TaiKhoan, ma_nv=pk)

    if request.method == "POST":
        mat_khau_moi = request.POST.get("mat_khau_moi")
        if not mat_khau_moi:
            html_form = render(
                request,
                "taikhoan/dat_lai_mat_khau.html",
                {"user": user, "error": "Vui lòng nhập mật khẩu mới!"}
            ).content.decode("utf-8")
            return JsonResponse({"success": False, "html_form": html_form})

        user.set_password(mat_khau_moi)  # hash mật khẩu
        user.save()
        return JsonResponse({"success": True})

    # GET → trả về form
    html_form = render(
        request,
        "taikhoan/dat_lai_mat_khau.html",
        {"user": user}
    ).content.decode("utf-8")
    return JsonResponse({"html_form": html_form})


@role_required("Quản lý")
def doi_ten_taikhoan(request, pk):  # pk = manv
    user = get_object_or_404(TaiKhoan, ma_nv=pk)

    if request.method == "POST":
        ten_moi = request.POST.get("ten_dang_nhap")
        if TaiKhoan.objects.filter(ten_dang_nhap=ten_moi).exclude(ma_nv=pk).exists():
            html_form = render(
                request,
                "taikhoan/doi_ten_taikhoan.html",
                {"user": user, "error": "Tên đăng nhập đã tồn tại!", "ten_moi": ten_moi}
            ).content.decode("utf-8")
            return JsonResponse({"success": False, "html_form": html_form})
        else:
            user.ten_dang_nhap = ten_moi
            user.save()
            return JsonResponse({"success": True})

    # GET → load form
    html_form = render(
        request,
        "taikhoan/doi_ten_taikhoan.html",
        {"user": user}
    ).content.decode("utf-8")
    return JsonResponse({"html_form": html_form})
#
# @login_required_custom
# def doi_mat_khau(request):
#     if not request.session.get("ten_dang_nhap"):
#         return redirect("dang_nhap")
#
#     ten_dang_nhap = request.session["ten_dang_nhap"]
#     try:
#         user = TaiKhoan.objects.get(ten_dang_nhap=ten_dang_nhap)
#     except TaiKhoan.DoesNotExist:
#         messages.error(request, "Người dùng không tồn tại.")
#         return redirect("dang_nhap")
#
#     if request.method == "POST":
#         matkhau_cu = request.POST.get("matkhau_cu")
#         matkhau_moi = request.POST.get("matkhau_moi")
#         xacnhan_mk = request.POST.get("xacnhan_mk")
#
#         # kiểm tra mật khẩu cũ
#         if user.mat_khau != matkhau_cu:
#             messages.error(request, "Mật khẩu cũ không đúng.")
#         elif matkhau_moi != xacnhan_mk:
#             messages.error(request, "Mật khẩu mới và xác nhận không khớp.")
#         else:
#             user.mat_khau = matkhau_moi
#             user.save()
#             messages.success(request, "Đổi mật khẩu thành công.")
#             return redirect("home")
#
#     return render(request, "taikhoan/doi_mat_khau.html")

# @login_required_custom
# def danh_sach_khachhang(request):
#     keyword = request.GET.get('search', '')
#     if keyword:
#         khachhangs = KhachHang.objects.filter(ho_ten__icontains=keyword)
#     else:
#         khachhangs = KhachHang.objects.all()
#     return render(request, 'khachhang_list.html', {'khachhangs': khachhangs, 'search': keyword})


@login_required_custom
def danh_sach_khachhang(request):
    keyword = request.GET.get('search', '')
    if keyword:
        # Tìm theo tên, CMND, hoặc số điện thoại
        khachhangs = KhachHang.objects.filter(
            Q(ho_ten__icontains=keyword) |
            Q(cmnd__icontains=keyword) |
            Q(so_dien_thoai__icontains=keyword)
        )
    else:
        khachhangs = KhachHang.objects.all()

    # --- Phân trang ---
    paginator = Paginator(khachhangs, 7)  # 10 dòng / trang
    page_number = request.GET.get('page')
    page_obj = paginator.get_page(page_number)

    return render(request, 'khachhang_list.html', {
        'page_obj': page_obj,
        'search': keyword
    })
def them_khachhang(request):
    next_url = request.GET.get('next', 'danh_sach_khachhang')  # URL mặc định sau khi thêm xong

    if request.method == "POST":
        form = KhachHangForm(request.POST)
        if form.is_valid():
            kh = form.save()
            messages.success(request, "Thêm khách hàng thành công!")
            # quay lại URL trước
            return redirect(next_url)
    else:
        form = KhachHangForm()

    return render(request, "khachhang_form.html", {"form": form})

def sua_khachhang(request, pk):
    kh = get_object_or_404(KhachHang, pk=pk)
    if request.method == 'POST':
        form = KhachHangForm(request.POST, instance=kh)
        if form.is_valid():
            form.save()
            return redirect('danh_sach_khachhang')
    else:
        form = KhachHangForm(instance=kh)
    return render(request, 'khachhang_form.html', {'form': form})

def xoa_khachhang(request, pk):
    kh = get_object_or_404(KhachHang, pk=pk)
    if request.method == 'POST':
        kh.delete()
        if request.is_ajax():
            return JsonResponse({'success': True})
        return redirect('danh_sach_khachhang')
    return render(request, 'khachhang_confirm_delete.html', {'kh': kh})

# def danh_sach_khach_luu_tru(request):
#     query = request.GET.get('q', '').strip().lower()
#
#     # --- Khách chính ---
#     khach_chinh_qs = (
#         DatPhong.objects
#         .filter(trang_thai="Đã nhận phòng")
#         .values(
#             'ma_dat_phong',
#             ten_phong=F('chitietdatphong__ma_phong__ten_phong'),
#             ten_khach=F('ma_kh__ho_ten'),
#             cmnd=F('ma_kh__cmnd')
#         )
#     )
#
#     khach_phu_thuoc_qs = (
#         KhachHangPhuThuoc_DatPhong.objects
#         .filter(ma_dat_phong__trang_thai="Đã nhận phòng")
#         .values(
#             'ma_dat_phong',
#             ten_phong=F('ma_dat_phong__chitietdatphong__ma_phong__ten_phong'),
#             ten_khach=F('ma_kh_phu_thuoc__ho_ten'),
#             cmnd=F('ma_kh_phu_thuoc__cmnd')
#         )
#     )
#
#     # --- Kết hợp 2 danh sách ---
#     danh_sach = list(khach_chinh_qs) + list(khach_phu_thuoc_qs)
#
#     # --- Lọc tìm kiếm nếu có ---
#     if query:
#         danh_sach = [
#             kh for kh in danh_sach
#             if query in (kh['ten_khach'] or '').lower()
#                or query in (kh.get('cmnd') or '').lower()
#                or query in (kh['ten_phong'] or '').lower()
#         ]
#
#     # --- Sắp xếp theo mã đặt phòng, tên khách ---
#     danh_sach.sort(key=lambda x: (x['ma_dat_phong'], x['ten_khach']))
#
#     context = {
#         'danh_sach': danh_sach,
#         'query': request.GET.get('q', '')
#     }
#     return render(request, 'khachluutru/danh_sach.html', context)
@login_required_custom
def danh_sach_khach_luu_tru(request):
    query = request.GET.get('q', '').strip().lower()

    # --- Khách chính ---
    khach_chinh_qs = (
        DatPhong.objects
        .filter(trang_thai="Đã nhận phòng")
        .values(
            'ma_dat_phong',
            ten_phong=F('chitietdatphong__ma_phong__ten_phong'),
            ten_khach=F('ma_kh__ho_ten'),
            cmnd=F('ma_kh__cmnd')
        )
    )

    khach_phu_thuoc_qs = (
        KhachHangPhuThuoc_DatPhong.objects
        .filter(ma_dat_phong__trang_thai="Đã nhận phòng")
        .values(
            'ma_dat_phong',
            ten_phong=F('ma_dat_phong__chitietdatphong__ma_phong__ten_phong'),
            ten_khach=F('ma_kh_phu_thuoc__ho_ten'),
            cmnd=F('ma_kh_phu_thuoc__cmnd')
        )
    )

    # --- Kết hợp 2 danh sách ---
    danh_sach = list(khach_chinh_qs) + list(khach_phu_thuoc_qs)

    # --- Lọc tìm kiếm nếu có ---
    if query:
        danh_sach = [
            kh for kh in danh_sach
            if query in (kh['ten_khach'] or '').lower()
               or query in (kh.get('cmnd') or '').lower()
               or query in (kh['ten_phong'] or '').lower()
        ]

    # --- Sắp xếp ---
    danh_sach.sort(key=lambda x: (x['ma_dat_phong'], x['ten_khach']))

    # --- Phân trang 8 dòng / trang ---
    paginator = Paginator(danh_sach, 8)
    page_number = request.GET.get('page')
    page_obj = paginator.get_page(page_number)

    context = {
        'page_obj': page_obj,
        'query': request.GET.get('q', '')
    }
    return render(request, 'khachluutru/danh_sach.html', context)
@login_required_custom
def danh_sach_loai_phong(request):
    loai_phongs = LoaiPhong.objects.all()
    return render(request, 'loai_phong_list.html', {'loai_phongs': loai_phongs})

def them_loai_phong_ajax(request):
    if request.method == "POST":
        form = LoaiPhongForm(request.POST)
        if form.is_valid():
            form.save()
            return JsonResponse({"success": True})
    else:
        form = LoaiPhongForm()
    context = {"form": form}
    html_form = render_to_string("loai_phong_form.html", context, request=request)
    return JsonResponse({"success": False, "html_form": html_form})


def sua_loai_phong_ajax(request, pk):
    lp = get_object_or_404(LoaiPhong, pk=pk)
    if request.method == "POST":
        form = LoaiPhongForm(request.POST, instance=lp)
        if form.is_valid():
            form.save()
            return JsonResponse({"success": True})
    else:
        form = LoaiPhongForm(instance=lp)
    context = {"form": form}
    html_form = render_to_string("loai_phong_form.html", context, request=request)
    return JsonResponse({"success": False, "html_form": html_form})

def xoa_loai_phong_ajax(request, pk):
    lp = get_object_or_404(LoaiPhong, pk=pk)
    if request.method == "POST":
        lp.delete()
        return JsonResponse({"success": True})
    context = {"loai_phong": lp}
    html_form = render_to_string("loai_phong_confirm_delete.html", context, request=request)
    return JsonResponse({"success": False, "html_form": html_form})

@login_required_custom
def danh_sach_gia_phong(request):
    gia_phongs = GiaPhongTheoMua.objects.select_related('ma_loai').all().order_by('tu_ngay')
    return render(request, 'gia_phong_list.html', {'gia_phongs': gia_phongs})

# def them_gia_phong_ajax(request):
#     if request.method == "POST":
#         form = GiaPhongForm(request.POST)
#         if form.is_valid():
#             form.save()
#             return JsonResponse({"success": True})
#     else:
#         form = GiaPhongForm()
#     html_form = render_to_string("gia_phong_form.html", {"form": form}, request=request)
#     return JsonResponse({"success": False, "html_form": html_form})
def them_gia_phong_ajax(request):
    if request.method == "POST":
        form = GiaPhongForm(request.POST)
        if form.is_valid():
            form.save()
            return JsonResponse({"success": True})
    else:
        ma_loai = request.GET.get("ma_loai")
        if ma_loai:
            form = GiaPhongForm(initial={"ma_loai": ma_loai})
        else:
            form = GiaPhongForm()

    html_form = render_to_string("gia_phong_form.html", {"form": form}, request=request)
    return JsonResponse({"success": False, "html_form": html_form})


def sua_gia_phong_ajax(request, pk):
    gia_phong = get_object_or_404(GiaPhongTheoMua, pk=pk)
    if request.method == "POST":
        form = GiaPhongForm(request.POST, instance=gia_phong)
        if form.is_valid():
            form.save()
            return JsonResponse({"success": True})
    else:
        form = GiaPhongForm(instance=gia_phong)
    html_form = render_to_string("gia_phong_form.html", {"form": form}, request=request)
    return JsonResponse({"success": False, "html_form": html_form})


def xoa_gia_phong_ajax(request, pk):
    gia_phong = get_object_or_404(GiaPhongTheoMua, pk=pk)
    if request.method == "POST":
        gia_phong.delete()
        return JsonResponse({"success": True})
    html_form = render_to_string("gia_phong_confirm_delete.html", {"gia_phong": gia_phong}, request=request)
    return JsonResponse({"success": False, "html_form": html_form})

@login_required_custom
def danh_sach_phong(request):
    keyword = request.GET.get('q', '')
    phong_list = Phong.objects.all()
    if keyword:
        phong_list = phong_list.filter(ten_phong__icontains=keyword)
    return render(request, 'phong_list.html', {'phong_list': phong_list})

def get_phong(request, pk):
    phong = get_object_or_404(Phong, pk=pk)
    data = {
        "ma_phong": phong.ma_phong,
        "ten_phong": phong.ten_phong,
        "tinh_trang": phong.tinh_trang,
    }
    return JsonResponse(data)
#
# def them_phong_ajax(request):
#     if request.method == "POST":
#         form = PhongForm(request.POST)
#         if form.is_valid():
#             form.save()
#             return JsonResponse({"success": True})
#     else:
#         form = PhongForm()
#     html_form = render_to_string("phong_form.html", {"form": form}, request=request)
#     return JsonResponse({"success": False, "html_form": html_form})
def them_phong_ajax(request):
    if request.method == "POST":
        form = PhongForm(request.POST)
        if form.is_valid():
            form.save()
            return JsonResponse({"success": True})
    else:
        # lấy ma_loai từ query string (data-ma-loai trong nút bấm)
        ma_loai = request.GET.get("ma_loai")
        if ma_loai:
            form = PhongForm(initial={"ma_loai": ma_loai})
        else:
            form = PhongForm()

    html_form = render_to_string("phong_form.html", {"form": form}, request=request)
    return JsonResponse({"success": False, "html_form": html_form})

def sua_phong_ajax(request, pk):
    phong = get_object_or_404(Phong, pk=pk)
    if request.method == "POST":
        form = PhongForm(request.POST, instance=phong)
        if form.is_valid():
            form.save()
            return JsonResponse({"success": True})
    else:
        form = PhongForm(instance=phong)
    html_form = render_to_string("phong_form.html", {"form": form}, request=request)
    return JsonResponse({"success": False, "html_form": html_form})


def xoa_phong_ajax(request, pk):
    phong = get_object_or_404(Phong, pk=pk)
    if request.method == "POST":
        phong.delete()
        return JsonResponse({"success": True})
    html_form = render_to_string("phong_confirm_delete.html", {"phong": phong}, request=request)
    return JsonResponse({"success": False, "html_form": html_form})

def home(request):
    if request.session.get("ten_dang_nhap"):
        """
            Trang home sau khi đăng nhập.
            Hiển thị dashboard: số lượng phòng, khách hàng, đặt phòng, doanh thu,...
            """
        tong_phong = Phong.objects.count()
        tong_khach = KhachHang.objects.count()
        tong_datphong = DatPhong.objects.count()
        tong_doanhthu = ThanhToan.objects.aggregate(total=Sum("tong_tien"))["total"] or 0

        # Lấy danh sách đặt phòng gần nhất
        datphong_moi = (
            DatPhong.objects
            .select_related("ma_kh")
            .order_by("-ngay_dat")[:5]
        )

        context = {
            "tong_phong": tong_phong,
            "tong_khach": tong_khach,
            "tong_datphong": tong_datphong,
            "tong_doanhthu": tong_doanhthu,
            "datphong_moi": datphong_moi,
            "nhanvien": get_nhanvien_from_request(request),
        }
        return render(request, "home.html", context)
    else:
        # khách chưa login -> trang giới thiệu + phòng nổi bật
        return home_guest(request)

def home_guest(request):
    phong_list = LoaiPhong.objects.all()
    phong_data = []
    today = date.today()

    for phong in phong_list:
        if phong.hinh:
            hinh_file = static(f"images/rooms/{phong.hinh}")
        # else:
        #     hinh_file = static("images/phongDoi.jpg")

        gia = lay_gia_theo_ngay(phong.ma_loai, today)

        phong_data.append({
            "ten": phong.ten_loai,
            "hinh": hinh_file,
            "gia": gia,
        })
    return render(request, "home_guest.html", {
        "phong_data": phong_data,
        "so_phong": len(phong_data),
    })

def get_nhanvien_from_request(request):
    """
    Lấy đối tượng NhanVien từ session đăng nhập.
    Trả về None nếu không tìm thấy.
    """
    ten_dang_nhap = request.session.get("ten_dang_nhap")
    if not ten_dang_nhap:
        return None

    tk = TaiKhoan.objects.select_related("ma_nv").filter(ten_dang_nhap=ten_dang_nhap).first()
    return tk.ma_nv if tk else None
#
# @login_required_custom
# def danh_sach_datphong(request):
#     search = request.GET.get("search", "").strip()
#     trang_thai = request.GET.get("trang_thai", "").strip()
#     order = request.GET.get("order", "ngay_den")
#     # Lấy tất cả DatPhong
#     datphongs = DatPhong.objects.select_related("ma_kh", "ma_nv").prefetch_related("chitietdatphong_set__ma_phong")
#
#     # Search
#     if search:
#         if search.isdigit():
#             datphongs = datphongs.filter(
#                 Q(ma_dat_phong=int(search)) |
#                 Q(ma_kh__ho_ten__icontains=search) |
#                 Q(ma_kh__so_dien_thoai__icontains=search) |
#                 Q(chitietdatphong__ma_phong__ten_phong__icontains=search)
#             ).distinct()
#         else:
#             datphongs = datphongs.filter(
#                 Q(ma_kh__ho_ten__icontains=search) |
#                 Q(ma_kh__so_dien_thoai__icontains=search) |
#                 Q(chitietdatphong__ma_phong__ten_phong__icontains=search)
#             ).distinct()
#
#     # Lọc trạng thái
#     if trang_thai:
#         datphongs = datphongs.filter(trang_thai=trang_thai)
#
#     if order == "ngay_di":
#         datphongs = datphongs.order_by("-ngay_di")
#     else:
#         datphongs = datphongs.order_by("-ngay_den")
#
#     danh_sach = []
#     now = timezone.localtime()
#     # datphongs = DatPhong.objects.select_related("ma_kh", "ma_nv").all()
#
#
#     for dp in datphongs:
#         # Danh sách phòng
#         phong_list = [ctdp.ma_phong.ten_phong for ctdp in dp.chitietdatphong_set.all()]
#
#         # Số ngày thuê
#         so_ngay = 0
#         if dp.ngay_den and dp.ngay_di:
#             so_ngay = (dp.ngay_di - dp.ngay_den).days
#
#         # Luôn tính tiền phòng
#         tien_phong = tinh_tien_phong(dp)
#
#         # Nếu đã có bản ghi thanh toán -> lấy tổng từ đó
#         thanh_toan = ThanhToan.objects.filter(ma_dat_phong=dp).first()
#         if thanh_toan:
#             tien_dv = thanh_toan.tien_dich_vu
#             tien_phat = thanh_toan.tien_phat
#             tong_tien = thanh_toan.tong_tien
#         else:
#             tien_dv = 0
#             tien_phat = 0
#             tong_tien = tien_phong
#
#         # Thêm logic class màu
#         row_class = ""
#         if dp.trang_thai == "Đã nhận phòng":
#             checkout_dt = timezone.make_aware(
#                 datetime.combine(dp.ngay_di, datetime.min.time())
#             ).replace(hour=12)
#             if now > checkout_dt:
#                 row_class = "row-overdue"   # đỏ
#             else:
#                 row_class = "row-active"    # xanh
#         elif dp.trang_thai == "Đặt trước":
#             row_class = "row-reserved"     # vàng
#
#         danh_sach.append({
#             "dp": dp,
#             "khach_hang": dp.ma_kh.ho_ten if dp.ma_kh else "N/A",
#             "sdt_kh": dp.ma_kh.so_dien_thoai if dp.ma_kh else "",
#             "nhan_vien": dp.ma_nv.ho_ten if dp.ma_nv else "N/A",
#             "phongs": phong_list,
#             "so_ngay": so_ngay,
#             "tien_phong": tien_phong,
#             "tien_dv": tien_dv,
#             "tien_phat": tien_phat,
#             "tong_tien": tong_tien,
#             "row_class": row_class,  # thêm vào dict
#         })
#
#     context = {
#         "danh_sach": danh_sach,
#         "search": search,
#         "trang_thai": trang_thai,  #  để giữ select đã chọn
#         "nhanvien": get_nhanvien_from_request(request),
#     }
#
#     return render(request, "datphong_list.html", context)
from django.core.paginator import Paginator

@login_required_custom
def danh_sach_datphong(request):
    search = request.GET.get("search", "").strip()
    trang_thai = request.GET.get("trang_thai", "").strip()
    order = request.GET.get("order", "ngay_den")
    page_number = request.GET.get("page")  # Lấy trang hiện tại

    datphongs = DatPhong.objects.select_related("ma_kh", "ma_nv").prefetch_related("chitietdatphong_set__ma_phong")

    # Search
    if search:
        if search.isdigit():
            datphongs = datphongs.filter(
                Q(ma_dat_phong=int(search)) |
                Q(ma_kh__ho_ten__icontains=search) |
                Q(ma_kh__so_dien_thoai__icontains=search) |
                Q(chitietdatphong__ma_phong__ten_phong__icontains=search)
            ).distinct()
        else:
            datphongs = datphongs.filter(
                Q(ma_kh__ho_ten__icontains=search) |
                Q(ma_kh__so_dien_thoai__icontains=search) |
                Q(chitietdatphong__ma_phong__ten_phong__icontains=search)
            ).distinct()

    # Lọc trạng thái
    if trang_thai:
        datphongs = datphongs.filter(trang_thai=trang_thai)

    # Sắp xếp
    if order == "ngay_di":
        datphongs = datphongs.order_by("-ngay_di")
    else:
        datphongs = datphongs.order_by("-ngay_den")

    # Tạo danh_sach như trước
    danh_sach = []
    now = timezone.localtime()
    for dp in datphongs:
        phong_list = [ctdp.ma_phong.ten_phong for ctdp in dp.chitietdatphong_set.all()]
        so_ngay = (dp.ngay_di - dp.ngay_den).days if dp.ngay_den and dp.ngay_di else 0
        tien_phong = tinh_tien_phong(dp)
        thanh_toan = ThanhToan.objects.filter(ma_dat_phong=dp).first()
        if thanh_toan:
            tien_dv = thanh_toan.tien_dich_vu
            tien_phat = thanh_toan.tien_phat
            tong_tien = thanh_toan.tong_tien
        else:
            tien_dv = 0
            tien_phat = 0
            tong_tien = tien_phong

        row_class = ""
        if dp.trang_thai == "Đã nhận phòng":
            checkout_dt = timezone.make_aware(datetime.combine(dp.ngay_di, datetime.min.time())).replace(hour=12)
            row_class = "row-overdue" if now > checkout_dt else "row-active"
        elif dp.trang_thai == "Đặt trước":
            row_class = "row-reserved"

        danh_sach.append({
            "dp": dp,
            "khach_hang": dp.ma_kh.ho_ten if dp.ma_kh else "N/A",
            "sdt_kh": dp.ma_kh.so_dien_thoai if dp.ma_kh else "",
            "nhan_vien": dp.ma_nv.ho_ten if dp.ma_nv else "N/A",
            "phongs": phong_list,
            "so_ngay": so_ngay,
            "tien_phong": tien_phong,
            "tien_dv": tien_dv,
            "tien_phat": tien_phat,
            "tong_tien": tong_tien,
            "row_class": row_class,
        })

    # --- Phân trang ---
    paginator = Paginator(danh_sach, 5)  # 10 dòng / trang
    page_obj = paginator.get_page(page_number)

    context = {
        "danh_sach": page_obj,  # truyền page_obj để template dùng for
        "page_obj": page_obj,
        "search": search,
        "trang_thai": trang_thai,
        "order": order,
        "nhanvien": get_nhanvien_from_request(request),
    }
    return render(request, "datphong_list.html", context)

import logging
logger = logging.getLogger(__name__)

def _build_dich_vu_ctx(datphong):
    existing_ct = {x.ma_dv_id: x.so_luong
                   for x in ChiTietDichVu.objects.filter(ma_dat_phong=datphong)}
    dich_vus = []
    for dv in DichVu.objects.all().order_by("ten_dv"):
        so_luong = existing_ct.get(dv.pk, 0) or 0
        thanh_tien = (dv.don_gia or Decimal("0")) * so_luong
        dich_vus.append({
            "id": dv.pk,
            "ten": dv.ten_dv,
            "don_gia": dv.don_gia or Decimal("0"),
            "so_luong": so_luong,
            "thanh_tien": thanh_tien,
        })
    return dich_vus

def tra_phong(request, pk):
    datphong = get_object_or_404(DatPhong, pk=pk)
    if request.method == "POST":
        cap_nhat_dich_vu_tu_form(datphong, request.POST)
        ngay_tra = request.POST.get("ngay_tra")
        # Sau khi cập nhật, tính lại tiền
        tien_phong = tinh_tien_phong(datphong)
        tien_dichvu = tinh_tien_dich_vu(datphong)
        tien_phat = tinh_tien_phat(datphong, ngay_tra)
        tong_tien = tien_phong + tien_dichvu + tien_phat

        hinh_thuc = request.POST.get("hinh_thuc", "cash")

        # tuỳ biến nếu cần
        if hinh_thuc == "bank":
            # TODO: gửi thông báo kèm số tài khoản cho khách
            pass
        elif hinh_thuc == "card":
            # TODO: gọi API POS, xác thực giao dịch
            pass
        elif hinh_thuc == "momo":
            order_info = f"Thanh toán đặt phòng {datphong.ma_dat_phong}"
            extra_data = {
                "ma_dat_phong": datphong.ma_dat_phong,
                "ngay_tra": ngay_tra,
            }
            pay_url = create_momo_payment(tong_tien, order_info, order_id=str(datphong.ma_dat_phong), extra_data=extra_data)
            return JsonResponse({"success": True, "momo_url": pay_url})

        ThanhToan.objects.create(
            ma_dat_phong=datphong,
            ngay_thanh_toan=timezone.now(),
            # ngay_thanh_toan=ngay_tra,
            tong_tien=tong_tien,
            tien_dich_vu=tien_dichvu,
            tien_phat=tien_phat,
            hinh_thuc=hinh_thuc,
        )

        # ThanhToan.objects.create(
        #     ma_dat_phong=datphong,
        #     ngay_thanh_toan=timezone.now().date(),
        #     tong_tien=tong_tien,
        #     tien_dich_vu=tien_dichvu,
        #     tien_phat=tien_phat,
        #     hinh_thuc=hinh_thuc,
        # )

        datphong.trang_thai = "Đã trả phòng"
        datphong.save()

        return JsonResponse({"success": True})

    # GET → render form lần đầu
    dich_vus = _build_dich_vu_ctx(datphong)
    tien_phong = tinh_tien_phong(datphong)
    tien_dichvu = tinh_tien_dich_vu(datphong)
    tien_phat = tinh_tien_phat(datphong)
    tong_tien = tien_phong + tien_dichvu + tien_phat

    context = {
        "datphong": datphong,
        "dich_vus": dich_vus,
        "tien_phong": tien_phong,
        "tien_dichvu": tien_dichvu,
        "tien_phat": tien_phat,
        "tong_tien": tong_tien,
        "ngay_hien_tai": timezone.localtime(),
    }
    html_form = render(request, "partials/datphong_traphong.html", context).content.decode("utf-8")
    return JsonResponse({"html_form": html_form})
@csrf_exempt
def momo_return(request):
    result_code = request.GET.get("resultCode")
    order_id = request.GET.get("orderId")
    message = request.GET.get("message")
    extra_data_raw = request.GET.get("extraData")

    ma_dp = None
    ngay_tra = None
    if extra_data_raw:
        try:
            extra_data = json.loads(extra_data_raw)
            ma_dp = extra_data.get("ma_dat_phong")
            ngay_tra = extra_data.get("ngay_tra")
        except Exception:
            pass

    if result_code == "0" and ma_dp:
        try:
            dp = DatPhong.objects.get(ma_dat_phong=ma_dp)

            tien_phong = tinh_tien_phong(dp)
            tien_dichvu = tinh_tien_dich_vu(dp)
            tien_phat = tinh_tien_phat(dp, ngay_tra)  #có ngày trả chuẩn
            tong_tien = tien_phong + tien_dichvu + tien_phat

            tt, created = ThanhToan.objects.get_or_create(
                ma_dat_phong=dp,
                defaults={
                    "ngay_thanh_toan": timezone.now(),
                    # "ngay_thanh_toan": ngay_tra,
                    "tong_tien": tong_tien,
                    "tien_dich_vu": tien_dichvu,
                    "tien_phat": tien_phat,
                    "hinh_thuc": "momo",
                }
            )
            if not created:
                tt.tong_tien = tong_tien
                tt.tien_dich_vu = tien_dichvu
                tt.tien_phat = tien_phat
                tt.save()

            dp.trang_thai = "Đã trả phòng"
            dp.save()

        except DatPhong.DoesNotExist:
            message = "Không tìm thấy đơn đặt phòng để cập nhật"

    context = {
        "result_code": result_code,
        "order_id": order_id,
        "message": message,
        "extra_data": extra_data_raw,
    }
    return render(request, "momo_return.html", context)

@require_GET
def ajax_tinh_tien_phat(request, pk):
    datphong = get_object_or_404(DatPhong, pk=pk)
    ngay_tra = request.GET.get("ngay_tra")
    tien_phong = tinh_tien_phong(datphong)
    tien_dichvu = tinh_tien_dich_vu(datphong)
    tien_phat = tinh_tien_phat(datphong, ngay_tra)
    tong_tien = tien_phong + tien_dichvu + tien_phat
    return JsonResponse({
        "tien_phong": f"{tien_phong:,.0f}",
        "tien_phat": f"{tien_phat:,.0f}",
        "tong_tien": f"{tong_tien:,.0f}",
    })

ACTIVE_STATES = ["Đặt trước", "Đã nhận phòng"]
def get_phong_theo_loai(request):
    loai_id = request.GET.get("loai_id")
    ngay_den_s = request.GET.get("ngay_den")
    ngay_di_s  = request.GET.get("ngay_di")

    # Validate input
    ngay_den = parse_date(ngay_den_s or "")
    ngay_di  = parse_date(ngay_di_s or "")
    if not (loai_id and ngay_den and ngay_di) or ngay_den >= ngay_di:
        return JsonResponse([], safe=False)

    overlapping_active = (
        DatPhong.objects
        .filter(
            trang_thai__in=ACTIVE_STATES,
            chitietdatphong__ma_phong=OuterRef("pk")
        )
        .filter(
            ngay_den__lt=ngay_di,
            ngay_di__gt=ngay_den,
        )
    )

    qs = (
        Phong.objects
        .filter(ma_loai_id=loai_id)
        .annotate(is_booked=Exists(overlapping_active))
        .filter(is_booked=False)
        .order_by("ten_phong")
        .distinct()
    )

    data = [{"id": p.pk, "ten": str(p)} for p in qs]
    return JsonResponse(data, safe=False)

# ACTIVE_STATES = ["Đặt trước", "Đã nhận phòng"]
#
# def get_phong_theo_loai(request):
#     loai_id = request.GET.get("loai_id")
#     ngay_den_s = request.GET.get("ngay_den")
#     ngay_di_s  = request.GET.get("ngay_di")
#
#     # Validate input
#     ngay_den = parse_date(ngay_den_s or "")
#     ngay_di  = parse_date(ngay_di_s or "")
#     if not (loai_id and ngay_den and ngay_di) or ngay_den >= ngay_di:
#         return JsonResponse([], safe=False)
#
#     # Tìm các đơn đặt phòng trùng khoảng thời gian
#     overlapping_active = (
#         DatPhong.objects
#         .filter(
#             trang_thai__in=ACTIVE_STATES,
#             chitietdatphong__ma_phong__ma_loai_id=loai_id,
#             ngay_den__lt=ngay_di,
#             ngay_di__gt=ngay_den,
#         )
#         .values_list("chitietdatphong__ma_phong_id", flat=True)
#     )
#
#     # Lấy danh sách phòng khả dụng
#     phongs = (
#         Phong.objects
#         .filter(ma_loai_id=loai_id)
#         .exclude(pk__in=overlapping_active)
#         .values("ma_phong", "ten_phong")
#     )
#
#     return JsonResponse(list(phongs), safe=False)

def tao_datphong_ajax(request):
    if request.method == "POST":
        form = DatPhongForm(request.POST)
        phong_id = request.POST.get("phong")

        if form.is_valid() and phong_id:
            phong = get_object_or_404(Phong, pk=phong_id)
            datphong = form.save(commit=False)

            # Gán ngày đặt và trạng thái
            datphong.ngay_dat = timezone.now().date()
            datphong.trang_thai = "Đặt trước"

            nhanvien = get_nhanvien_from_request(request)
            if nhanvien:
                datphong.ma_nv = nhanvien

            datphong.save()

            # Tạo ChiTietDatPhong
            ChiTietDatPhong.objects.create(
                ma_dat_phong=datphong,
                ma_phong=phong
            )

            return JsonResponse({"success": True})
        else:
            # render lại form kèm lỗi
            html_form = render(request, "partials/datphong_form.html", {"form": form}).content.decode("utf-8")
            return JsonResponse({"success": False, "html_form": html_form})

    else:  # GET
        form = DatPhongForm()
        return render(request, "partials/datphong_form.html", {"form": form})

def nhan_phong_ajax(request, pk):
    datphong = get_object_or_404(DatPhong, pk=pk)

    if datphong.trang_thai != "Đặt trước":
        return JsonResponse({
            "success": False,
            "message": "Chỉ có thể nhận các đơn đang ở trạng thái 'Đặt trước'."
        })

    so_luong_options = list(range(6))  # 0..5

    if request.method == "POST":
        so_luong = int(request.POST.get('so_luong', 0))

        for i in range(so_luong):
            ho_ten = request.POST.get(f'ho_ten_{i}', '').strip()
            cmnd = request.POST.get(f'cmnd_{i}', '').strip()

            if not ho_ten or not cmnd:
                html_form = render_to_string("nhanphong_form.html", {
                    "datphong": datphong,
                    "so_luong_options": so_luong_options,
                    "khpt_indices": list(range(5)),
                    "error": f"Khách phụ thuộc {i+1} chưa nhập đầy đủ",
                }, request=request)
                return JsonResponse({"success": False, "html_form": html_form})

            khpt = KhachHangPhuThuoc.objects.create(ho_ten=ho_ten, cmnd=cmnd)
            KhachHangPhuThuoc_DatPhong.objects.create(
                ma_dat_phong=datphong,
                ma_kh_phu_thuoc=khpt
            )

        # cập nhật trạng thái đặt phòng
        datphong.trang_thai = "Đã nhận phòng"
        datphong.save()

        # cập nhật phòng
        phong_list = ChiTietDatPhong.objects.filter(ma_dat_phong=datphong)
        for ct in phong_list:
            ct.ma_phong.tinh_trang = "Đang sử dụng"
            ct.ma_phong.save()

        return JsonResponse({"success": True})

    # GET → trả form để hiển thị trong modal
    html_form = render_to_string("nhanphong_form.html", {
        "datphong": datphong,
        "so_luong_options": so_luong_options,
        "khpt_indices": list(range(5)),
    }, request=request)
    return JsonResponse({"success": False, "html_form": html_form})

def huy_datphong_ajax(request, pk):
    dp = get_object_or_404(DatPhong, pk=pk)
    if request.method == "POST":
        if dp.trang_thai == 'Đặt trước':
            huy_dat_phong(pk)
            return JsonResponse({"success": True})
        return JsonResponse({"success": False, "html_form": "<p>Không thể hủy!</p>"})

    context = {"dp": dp}
    html_form = render_to_string("huyphong_confirm.html", context, request=request)
    return JsonResponse({"success": False, "html_form": html_form})



def thong_ke_doanh_thu(request):
    # Thống kê doanh thu theo tháng
    doanh_thu_thang = (
        ThanhToan.objects
        .annotate(month=TruncMonth("ngay_thanh_toan"))
        .values("month")
        .annotate(total=Sum("tong_tien"))
        .order_by("month")
    )

    # Tách labels và data cho Chart.js
    labels = [item["month"].strftime("%m/%Y") for item in doanh_thu_thang]
    data = [float(item["total"]) for item in doanh_thu_thang]

    context = {
        "labels": labels,
        "data": data,
    }
    return render(request, "thongke/doanhthu.html", context)



def thong_ke_don_dat(request, loai_thoi_gian='month'):
    qs = DatPhong.objects.all()

    # Chọn thời gian: 'day', 'month', 'year'
    if loai_thoi_gian == 'day':
        qs = qs.annotate(period=TruncDay('ngay_dat'))
        date_format = "%d/%m/%Y"
    elif loai_thoi_gian == 'month':
        qs = qs.annotate(period=TruncMonth('ngay_dat'))
        date_format = "%m/%Y"
    else:
        qs = qs.annotate(period=TruncYear('ngay_dat'))
        date_format = "%Y"

    # Thống kê tổng số đơn và phân loại theo trạng thái
    thong_ke = (
        qs.values('period', 'trang_thai')
        .annotate(count=Count('ma_dat_phong'))
        .order_by('period')
    )

    # Chuẩn bị nhãn
    labels = []
    for item in thong_ke:
        period = item['period']
        if period:  # kiểm tra không None
            labels.append(period.strftime(date_format))
    labels = sorted(list(set(labels)))

    # Chuẩn bị dữ liệu datasets
    trang_thai_list = ['Đặt trước', 'Đã nhận phòng', 'Đã trả phòng', 'Đã hủy']
    colors = ['#36A2EB','#4BC0C0','#FFCE56','#FF6384']
    datasets = []

    for idx, tt in enumerate(trang_thai_list):
        data = []
        for label in labels:
            # Tìm bản ghi phù hợp
            found_item = next(
                (i for i in thong_ke
                 if i['trang_thai']==tt and i['period'] and i['period'].strftime(date_format)==label),
                None
            )
            data.append(found_item['count'] if found_item else 0)
        datasets.append({
            'label': tt,
            'data': data,
            'backgroundColor': colors[idx],
        })

    context = {'labels': labels, 'datasets': datasets}
    return render(request, "thongke/dondat.html", context)

from django.db.models import Sum
from django.shortcuts import render

def thong_ke_doanh_thu_loai(request):
    # Lấy doanh thu theo từng loại phòng
    doanh_thu = (
        ChiTietDatPhong.objects
        .filter(ma_dat_phong__thanhtoan__isnull=False)
        .values('ma_phong__ma_loai__ten_loai')
        .annotate(total=Sum('ma_dat_phong__thanhtoan__tong_tien'))
        .order_by('ma_phong__ma_loai__ten_loai')
    )

    labels = [item['ma_phong__ma_loai__ten_loai'] or "Chưa có loại" for item in doanh_thu]
    data = [float(item['total']) for item in doanh_thu]

    context = {'labels': labels, 'data': data}
    return render(request, "thongke/doanhthu_loai.html", context)

def thong_ke_khach_hang(request):
    # Tổng số khách hàng
    tong_kh = KhachHang.objects.count()

    # Top 5 khách hàng có nhiều đơn nhất
    top5_kh = (
        DatPhong.objects
        .values('ma_kh__ho_ten')   # <-- sửa ở đây
        .annotate(soluong=Count('ma_dat_phong'))
        .order_by('-soluong')[:5]
    )

    context = {'tong_kh': tong_kh, 'top5_kh': top5_kh}
    return render(request, "thongke/khachhang.html", context)



def thong_ke_nhan_vien(request):
    # Thống kê số đơn mỗi nhân viên
    nv_data = (
        DatPhong.objects
        .values('ma_nv__ho_ten')  # <-- sửa ở đây
        .annotate(soluong=Count('ma_dat_phong'))
        .order_by('-soluong')
    )

    # Tính tỷ lệ %
    total = sum(item['soluong'] for item in nv_data)
    for item in nv_data:
        item['tyle'] = round(item['soluong'] / total * 100, 2) if total else 0

    context = {'nv_data': nv_data}
    return render(request, "thongke/nhanvien.html", context)

def xuat_hoa_don(request, pk):
    # Đường dẫn font Arial trong Windows
    ARIAL_PATH = r"C:\Windows\Fonts\arial.ttf"
    ARIAL_BOLD_PATH = r"C:\Windows\Fonts\arialbd.ttf"

    # Đăng ký font
    pdfmetrics.registerFont(TTFont("Arial", ARIAL_PATH))
    pdfmetrics.registerFont(TTFont("Arial-Bold", ARIAL_BOLD_PATH))
    pdfmetrics.registerFontFamily("Arial",
                                  normal="Arial",
                                  bold="Arial-Bold",
                                  italic="Arial",
                                  boldItalic="Arial-Bold"
                                  )
    styles = getSampleStyleSheet()

    # Tạo styles riêng với font Arial
    normal_style = ParagraphStyle(
        "NormalArial",
        parent=styles["Normal"],
        fontName="Arial",
        fontSize=11,
    )

    title_style = ParagraphStyle(
        "TitleArial",
        parent=styles["Title"],
        fontName="Arial-Bold",
        fontSize=16,
        alignment=1  # căn giữa
    )

    heading_style = ParagraphStyle(
        "HeadingArial",
        parent=styles["Heading2"],
        fontName="Arial-Bold",
        fontSize=13,
    )

    """
    URL: /datphong/<pk>/hoa-don/
    Nếu muốn in phiếu tạm tính: /datphong/<pk>/hoa-don/?tam_tinh=1
    """
    la_tam_tinh = request.GET.get("tam_tinh", "0") in ("1", "true", "True")

    dp = get_object_or_404(DatPhong.objects.select_related("ma_kh", "ma_nv"), pk=pk)
    phong_cts = list(ChiTietDatPhong.objects.filter(ma_dat_phong=dp).select_related("ma_phong"))

    # Nếu là phiếu tạm tính
    if la_tam_tinh:
        tien_phong = tinh_tien_phong(dp) or 0
        tien_dv = tinh_tien_dich_vu(dp) or 0
        tien_phat = tinh_tien_phat(dp) or 0
        tong_tien = tien_phong + tien_dv + tien_phat
        dich_vu_list = lay_dich_vu_datphong(dp)  # list dict {ten, so_luong, don_gia, thanh_tien}

    #  Nếu đã thanh toán
    else:
        tt = get_object_or_404(ThanhToan, ma_dat_phong=dp)
        tien_phong = (tt.tong_tien or 0) - (tt.tien_dich_vu or 0) - (tt.tien_phat or 0)
        tien_dv = tt.tien_dich_vu or 0
        tien_phat = tt.tien_phat or 0
        tong_tien = tt.tong_tien or 0

        # Lấy danh sách dịch vụ từ ChiTietDichVu (theo hóa đơn đã chốt)
        dich_vu_list = []
        ctdvs = ChiTietDichVu.objects.filter(ma_dat_phong=dp).select_related("ma_dv")
        for ct in ctdvs:
            if ct.so_luong and ct.ma_dv:
                thanh_tien = (ct.ma_dv.don_gia or 0) * ct.so_luong
                dich_vu_list.append({
                    "ten": ct.ma_dv.ten_dv,
                    "so_luong": ct.so_luong,
                    "don_gia": ct.ma_dv.don_gia,
                    "thanh_tien": thanh_tien,
                })

    # Xuất PDF
    buffer = io.BytesIO()
    doc = SimpleDocTemplate(buffer, pagesize=A4,
                            rightMargin=15*mm, leftMargin=15*mm,
                            topMargin=15*mm, bottomMargin=15*mm)
    styles = getSampleStyleSheet()
    elements = []

    # Header
    elements.append(Paragraph("KHÁCH SẠN TIULEE", title_style))
    elements.append(Paragraph("PHIẾU TẠM TÍNH" if la_tam_tinh else "HÓA ĐƠN THANH TOÁN", heading_style))
    elements.append(Spacer(1, 6))

    # Thông tin chung
    elements.append(Paragraph(f"Mã đặt phòng: {dp.ma_dat_phong}", normal_style))
    kh_info = f"{dp.ma_kh.ho_ten} - {dp.ma_kh.so_dien_thoai}" if dp.ma_kh else "N/A"
    elements.append(Paragraph(f"Khách hàng: {kh_info}", normal_style))
    phong_names = ", ".join([ct.ma_phong.ten_phong for ct in phong_cts]) if phong_cts else "(Chưa có phòng)"
    elements.append(Paragraph(f"Phòng: {phong_names}", normal_style))
    elements.append(Paragraph(f"Ngày đến: {dp.ngay_den.strftime('%d/%m/%Y') if dp.ngay_den else ''}", normal_style))
    elements.append(Paragraph(f"Ngày đi: {dp.ngay_di.strftime('%d/%m/%Y') if dp.ngay_di else ''}", normal_style))
    elements.append(Paragraph(f"Nhân viên xử lý: {dp.ma_nv.ho_ten if dp.ma_nv else ''}", normal_style))
    elements.append(Spacer(1, 8))

    # Style cho bảng
    table_style_left = ParagraphStyle(
        "TableArialLeft",
        parent=normal_style,
        alignment=0  # LEFT
    )
    table_style_center = ParagraphStyle(
        "TableArialCenter",
        parent=normal_style,
        alignment=1  # CENTER
    )
    table_style_right = ParagraphStyle(
        "TableArialRight",
        parent=normal_style,
        alignment=2  # RIGHT
    )

    # Bảng chi tiết
    # data = [["Tên dịch vụ / Phòng", "Số lượng", "Đơn giá", "Thành tiền"]]

    # Dùng Paragraph để đảm bảo render tiếng Việt
    def P(text, style=normal_style):
        return Paragraph(str(text), style)

    # Bảng chi tiết
    data = [
        [P("Tên dịch vụ / Phòng", table_style_left),
         P("Số lượng", table_style_center),
         P("Đơn giá", table_style_right),
         P("Thành tiền", table_style_right)]
    ]

    # Tiền phòng
    try:
        so_dem = (dp.ngay_di - dp.ngay_den).days
    except Exception:
        so_dem = 0
    if so_dem <= 0:
        so_dem = 1
    per_night = (tien_phong / so_dem) if so_dem else tien_phong
    data.append([
        P(f"Tiền phòng ({so_dem} đêm)", table_style_left),
        P(str(so_dem), table_style_center),
        P(f"{per_night:,.0f} VNĐ", table_style_right),
        P(f"{tien_phong:,.0f} VNĐ", table_style_right),
    ])
    # Dịch vụ
    for dv in dich_vu_list:
        data.append([
            P(dv.get("ten", ""), table_style_left),
            P(str(dv.get("so_luong", 0)), table_style_center),
            P(f"{dv.get('don_gia', 0):,.0f} VNĐ", table_style_right),
            P(f"{dv.get('thanh_tien', 0):,.0f} VNĐ", table_style_right),
        ])

    # Tiền phạt
    if tien_phat and tien_phat != 0:
        data.append([
            P("Phụ thu / Tiền phạt", table_style_left),
            P("1", table_style_center),
            P(f"{tien_phat:,.0f} VNĐ", table_style_right),
            P(f"{tien_phat:,.0f} VNĐ", table_style_right),
        ])

    # Table
    table = Table(data, colWidths=[90 * mm, 25 * mm, 35 * mm, 35 * mm])
    table.setStyle(TableStyle([
        ("GRID", (0, 0), (-1, -1), 0.5, colors.black),
        ("BACKGROUND", (0, 0), (-1, 0), colors.lightgrey),
        ("ALIGN", (1, 1), (-1, -1), "CENTER"),
        ("VALIGN", (0, 0), (-1, -1), "MIDDLE"),
    ]))
    elements.append(table)
    elements.append(Spacer(1, 10))

    # Footer
    elements.append(Paragraph(f"<b>Tổng cộng: {tong_tien:,.0f} VNĐ</b>", normal_style))
    elements.append(Paragraph(f"Ngày {'lập phiếu' if la_tam_tinh else 'xuất hóa đơn'}: {datetime.now().strftime('%d/%m/%Y')}", normal_style))
    if la_tam_tinh:
        elements.append(Paragraph("<i>(*) Đây là phiếu tạm tính. Không có giá trị thanh toán.</i>", normal_style))
    else:
        elements.append(Paragraph("Xin cảm ơn quý khách!", normal_style))

    # Build PDF
    # Build PDF
    doc.build(elements)
    buffer.seek(0)

    # Đặt tên file: hoa_don_dat_phong_{mã đặt phòng}.pdf hoặc phieu_tam_tinh_dat_phong_{mã đặt phòng}.pdf
    if la_tam_tinh:
        filename = f"PhieuTamTinh{dp.ma_dat_phong}.pdf"
    else:
        filename = f"HoaDon{dp.ma_dat_phong}.pdf"

    return FileResponse(buffer, as_attachment=False, filename=filename)

