from django.db import models
from django.utils import timezone
from django.contrib.auth.models import User
# ================= Nhân viên =================
class NhanVien(models.Model):
    manv = models.AutoField(db_column='MaNV', primary_key=True)
    ho_ten = models.CharField(db_column='HoTen', max_length=100, blank=True, null=True)
    ngay_sinh = models.DateField(db_column='NgaySinh', blank=True, null=True)
    gioi_tinh = models.CharField(db_column='GioiTinh', max_length=10, blank=True, null=True)
    so_dien_thoai = models.CharField(db_column='SoDienThoai', max_length=20, blank=True, null=True)
    cmnd = models.CharField(db_column='CMND', max_length=20, blank=True, null=True)
    email = models.CharField(db_column='Email', max_length=100, blank=True, null=True)
    dia_chi = models.CharField(db_column='DiaChi', max_length=200, blank=True, null=True)

    class Meta:
        managed = False
        db_table = 'nhanvien'

    def __str__(self):
        return self.ho_ten or f"Nhân viên {self.manv}"


# ================= Tài khoản =================
class TaiKhoan(models.Model):
    VAI_TRO_CHOICES = [
        ("Quản lý", "Quản lý"),
        ("Lễ tân", "Lễ tân"),
    ]

    ten_dang_nhap = models.CharField(db_column='TenDangNhap', primary_key=True, max_length=50)
    mat_khau = models.CharField(db_column='MatKhau', max_length=100, blank=True, null=True)
    ma_nv = models.OneToOneField('NhanVien', on_delete=models.CASCADE, db_column='MaNV', blank=True, null=True)
    vai_tro = models.CharField(
        db_column='VaiTro',
        max_length=20,
        choices=VAI_TRO_CHOICES,
        default="Lễ tân"
    )

    class Meta:
        managed = False  # nếu bạn không muốn Django tự quản lý migration
        db_table = 'taikhoan'

# ================= Khách hàng =================
class KhachHang(models.Model):
    ma_kh = models.AutoField(db_column='MaKH', primary_key=True)
    ho_ten = models.CharField(db_column='HoTen', max_length=100, blank=True, null=True)
    cmnd = models.CharField(db_column='CMND', max_length=20, blank=True, null=True)
    so_dien_thoai = models.CharField(db_column='SoDienThoai', max_length=20, blank=True, null=True)
    email = models.EmailField(db_column='Email', max_length=100, blank=True, null=True)
    dia_chi = models.CharField(db_column='DiaChi', max_length=200, blank=True, null=True)
    quoc_tich = models.CharField(db_column='QuocTich', max_length=50, blank=True, null=True)

    class Meta:
        managed = False
        db_table = 'khachhang'

    def __str__(self):
        # Hiển thị khách hàng kiểu "Nguyễn Văn A - 0901234567"
        return f"{self.ho_ten} - {self.so_dien_thoai}"


# ================= Khách hàng phụ thuộc =================
class KhachHangPhuThuoc(models.Model):
    ma_kh_phu_thuoc = models.AutoField(db_column='MaKHPhuThuoc', primary_key=True)
    ho_ten = models.CharField(db_column='HoTen', max_length=100)
    cmnd = models.CharField(db_column='CMND', max_length=20)

    class Meta:
        managed = False
        db_table = 'khachhangphuthuoc'


class KhachHangPhuThuoc_DatPhong(models.Model):
    ma_dat_phong = models.ForeignKey('DatPhong', on_delete=models.CASCADE, db_column='MaDatPhong')
    ma_kh_phu_thuoc = models.ForeignKey(KhachHangPhuThuoc, on_delete=models.CASCADE, db_column='MaKHPhuThuoc')

    class Meta:
        managed = False
        db_table = 'khachhangphuthuoc_datphong'
        unique_together = (('ma_dat_phong', 'ma_kh_phu_thuoc'),)

# ================= Loại phòng =================
class LoaiPhong(models.Model):
    ma_loai = models.AutoField(db_column='MaLoai', primary_key=True)
    ten_loai = models.CharField(db_column='TenLoai', max_length=50)
    so_nguoi_toi_da = models.PositiveIntegerField(db_column='SoNguoiToiDa')
    hinh = models.CharField(db_column='Hinh', max_length=255, blank=True, null=True)

    class Meta:
        db_table = 'loaiphong'

    def __str__(self):
        return self.ten_loai

# ================= Phòng =================
class Phong(models.Model):
    ma_phong = models.AutoField(db_column='MaPhong', primary_key=True)
    ten_phong = models.CharField(db_column='TenPhong', max_length=50, blank=True, null=True)
    ma_loai = models.ForeignKey(LoaiPhong, on_delete=models.SET_NULL, db_column='MaLoai', blank=True, null=True)
    TINH_TRANG_CHOICES = [
        ("Trống", "Trống"),
        ("Đang sử dụng", "Đang sử dụng"),
        ("Bảo trì", "Bảo trì"),
        ("Hỏng", "Hỏng"),
    ]
    tinh_trang = models.CharField(db_column='TinhTrang', max_length=20, choices=TINH_TRANG_CHOICES, default="Trống")
    mo_ta = models.CharField(db_column='MoTa', max_length=200, blank=True, null=True)

    class Meta:
        managed = False
        db_table = 'phong'

    def __str__(self):
        return f"{self.ten_phong} ({self.ma_loai.ten_loai if self.ma_loai else 'Chưa có loại'})"

# ================= Giá phòng theo mùa =================
class GiaPhongTheoMua(models.Model):
    ma_gia = models.AutoField(db_column='MaGia', primary_key=True)
    ma_loai = models.ForeignKey(LoaiPhong, on_delete=models.SET_NULL, db_column='MaLoai', blank=True, null=True)
    gia = models.DecimalField(db_column='Gia', max_digits=18, decimal_places=2, blank=True, null=True)
    tu_ngay = models.DateField(db_column='TuNgay', blank=True, null=True)
    den_ngay = models.DateField(db_column='DenNgay', blank=True, null=True)

    class Meta:
        managed = False
        db_table = 'giaphongtheomua'


# ================= Đặt phòng =================
class DatPhong(models.Model):
    ma_dat_phong = models.AutoField(db_column='MaDatPhong', primary_key=True)
    ngay_dat = models.DateField(db_column='NgayDat', blank=True, null=True)
    ngay_den = models.DateField(db_column='NgayDen', blank=True, null=True)
    ngay_di = models.DateField(db_column='NgayDi', blank=True, null=True)
    ma_nv = models.ForeignKey(NhanVien, on_delete=models.SET_NULL, db_column='MaNV', blank=True, null=True)
    ma_kh = models.ForeignKey(KhachHang, on_delete=models.SET_NULL, db_column='MaKH', blank=True, null=True)
    trang_thai = models.CharField(db_column='TrangThai', max_length=30, blank=True, null=True)

    class Meta:
        managed = False
        db_table = 'datphong'

# ================= Chi tiết đặt phòng =================
class ChiTietDatPhong(models.Model):
    ma_dat_phong = models.ForeignKey(DatPhong, on_delete=models.CASCADE, db_column='MaDatPhong')
    ma_phong = models.ForeignKey(Phong, on_delete=models.CASCADE, db_column='MaPhong')

    # Thêm field id để Django không lỗi
    id = models.AutoField(primary_key=True)

    class Meta:
        managed = False
        db_table = 'chitietdatphong'
        unique_together = (('ma_dat_phong', 'ma_phong'))



# ================= Dịch vụ =================
class DichVu(models.Model):
    ma_dv = models.AutoField(db_column='MaDV', primary_key=True)
    ten_dv = models.CharField(db_column='TenDV', max_length=100, blank=True, null=True)
    don_gia = models.DecimalField(db_column='DonGia', max_digits=18, decimal_places=2, blank=True, null=True)

    class Meta:
        managed = False
        db_table = 'dichvu'

class ChiTietDichVu(models.Model):
    ma_dat_phong = models.ForeignKey(
        DatPhong, on_delete=models.CASCADE, db_column='MaDatPhong', primary_key=True
    )
    ma_dv = models.ForeignKey(DichVu, on_delete=models.CASCADE, db_column='MaDV')
    so_luong = models.IntegerField(db_column='SoLuong', blank=True, null=True)

    class Meta:
        managed = False
        db_table = 'chitietdichvu'
        unique_together = (('ma_dat_phong', 'ma_dv'),)

# ================= Phụ thu phòng =================
class PhuThuPhong(models.Model):
    ma_dat_phong = models.OneToOneField(DatPhong, on_delete=models.CASCADE, db_column='MaDatPhong', primary_key=True)
    so_ngay_tre = models.IntegerField(db_column='SoNgayTre', blank=True, null=True)
    tien_phat = models.DecimalField(db_column='TienPhat', max_digits=18, decimal_places=2, blank=True, null=True)

    class Meta:
        managed = False
        db_table = 'phuthuphong'


# ================= Thanh toán =================
class ThanhToan(models.Model):
    ma_thanh_toan = models.AutoField(db_column='MaThanhToan', primary_key=True)
    ma_dat_phong = models.ForeignKey(DatPhong, on_delete=models.SET_NULL, db_column='MaDatPhong', blank=True, null=True)
    ngay_thanh_toan = models.DateField(db_column='NgayThanhToan', blank=True, null=True)
    tong_tien = models.DecimalField(db_column='TongTien', max_digits=18, decimal_places=2, blank=True, null=True)
    hinh_thuc = models.CharField(db_column='HinhThuc', max_length=50, blank=True, null=True)
    tien_dich_vu = models.DecimalField(db_column='TienDichVu', max_digits=18, decimal_places=2, blank=True, null=True)
    tien_phat = models.DecimalField(db_column='TienPhat', max_digits=18, decimal_places=2, blank=True, null=True)

    class Meta:
        managed = False
        db_table = 'thanhtoan'