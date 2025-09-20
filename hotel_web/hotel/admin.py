from django.contrib import admin
from .models import NhanVien, TaiKhoan, KhachHang, LoaiPhong, Phong, GiaPhongTheoMua, DatPhong, ChiTietDatPhong, DichVu, PhuThuPhong, ChiTietDichVu, ThanhToan, KhachHangPhuThuoc, KhachHangPhuThuoc_DatPhong

admin.site.register(NhanVien)
admin.site.register(TaiKhoan)
admin.site.register(KhachHang)
admin.site.register(LoaiPhong)
admin.site.register(Phong)
admin.site.register(GiaPhongTheoMua)
admin.site.register(DatPhong)
admin.site.register(ChiTietDatPhong)
admin.site.register(DichVu)
admin.site.register(PhuThuPhong)
admin.site.register(ChiTietDichVu)
admin.site.register(ThanhToan)
admin.site.register(KhachHangPhuThuoc)
admin.site.register(KhachHangPhuThuoc_DatPhong)
