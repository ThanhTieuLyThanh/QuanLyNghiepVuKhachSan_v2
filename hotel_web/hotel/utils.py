# utils.py
from datetime import time
from .models import DichVu
from datetime import datetime, timedelta
from decimal import Decimal
from django.utils import timezone
from .models import DatPhong, ChiTietDatPhong, GiaPhongTheoMua, ChiTietDichVu, PhuThuPhong
from django.db.models import F, ExpressionWrapper, DurationField

def _get_dp(dp_or_id):
    if isinstance(dp_or_id, DatPhong):
        return dp_or_id
    return DatPhong.objects.get(pk=dp_or_id)

def lay_gia_theo_ngay(ma_loai, ngay):
    # Tính độ dài khoảng
    gia = GiaPhongTheoMua.objects.filter(
        ma_loai_id=ma_loai,
        tu_ngay__lte=ngay,
        den_ngay__gte=ngay
    ).annotate(
        do_dai=ExpressionWrapper(F("den_ngay") - F("tu_ngay"), output_field=DurationField())
    ).order_by("do_dai").first()   # ⚡ lấy khoảng ngắn nhất trước

    if gia:
        return gia.gia

    # Nếu không có -> fallback giá mặc định
    gia_mac_dinh = GiaPhongTheoMua.objects.filter(
        ma_loai_id=ma_loai,
        tu_ngay__lte="1900-01-01",
        den_ngay__gte="9999-12-31"
    ).first()

    return gia_mac_dinh.gia if gia_mac_dinh else 0

# ================== HÀM LẤY ĐỐI TƯỢNG ==================
def _get_dp(dp_or_id):
    """Cho phép truyền vào DatPhong hoặc ID"""
    if isinstance(dp_or_id, DatPhong):
        return dp_or_id
    return DatPhong.objects.get(pk=dp_or_id)

# ================== TIỀN PHÒNG ==================

def tinh_tien_phong(dp_or_id):
    dp = _get_dp(dp_or_id)
    cts = list(ChiTietDatPhong.objects
               .filter(ma_dat_phong=dp)
               .select_related('ma_phong__ma_loai'))
    if not cts:
        return Decimal('0')

    total = Decimal('0')
    day = dp.ngay_den
    while day < dp.ngay_di:
        for ct in cts:
            if ct.ma_phong and ct.ma_phong.ma_loai_id:
                total += lay_gia_theo_ngay(ct.ma_phong.ma_loai_id, day)
        day += timedelta(days=1)
    return total


def tinh_tien_dich_vu(dp_or_id):
    dp = _get_dp(dp_or_id)
    total = Decimal('0')
    for row in (ChiTietDichVu.objects
                .filter(ma_dat_phong=dp)
                .select_related('ma_dv')):
        # Thêm kiểm tra
        don_gia = row.ma_dv.don_gia if row.ma_dv and row.ma_dv.don_gia is not None else Decimal('0')
        so_luong = row.so_luong if row.so_luong is not None else 0
        total += don_gia * so_luong
    return total
def tinh_tien_phat(dp_or_id, ngay_tra=None):
    """
    Tính tiền phạt khi trả phòng muộn:
    - Trễ <= 30 phút: không phạt
    - >30p và <2h: 20% giá 1 ngày
    - >=4h: 50% giá 1 ngày
    - >=8h: 100% giá 1 ngày
    - Nếu trễ nhiều ngày thì nhân số ngày
    """
    dp = _get_dp(dp_or_id)

    # Giá 1 ngày (từ hàm tính tiền phòng theo mùa)
    gia_mot_ngay = tinh_tien_phong(dp) / max((dp.ngay_di - dp.ngay_den).days, 1)

    # Ngày giờ trả thực tế
    if not ngay_tra:
        ngay_tra = timezone.localtime()
    elif isinstance(ngay_tra, str):
        # parse từ input datetime-local (ISO format: 2025-09-03T14:00)
        ngay_tra = datetime.fromisoformat(ngay_tra)
        if timezone.is_naive(ngay_tra):
            ngay_tra = timezone.make_aware(ngay_tra)

    # Giờ checkout chuẩn (12:00 trưa ngày đi)
    ngay_di_datetime = datetime.combine(dp.ngay_di, time(12, 0))
    ngay_di_datetime = timezone.make_aware(ngay_di_datetime)

    # Tính số giờ trễ
    diff = ngay_tra - ngay_di_datetime
    total_hours = diff.total_seconds() / 3600

    if total_hours <= 0:
        return Decimal('0')

    # Số ngày trễ (làm tròn xuống)
    so_ngay_tre = int(total_hours // 24)
    gio_le = total_hours % 24

    tien_phat_trong_ngay = Decimal('0')
    if gio_le <= 0.5:  # <= 30 phút
        tien_phat_trong_ngay = Decimal('0')
    elif gio_le < 2:
        tien_phat_trong_ngay = gia_mot_ngay * Decimal('0.2')
    elif gio_le >= 4 and gio_le < 8:
        tien_phat_trong_ngay = gia_mot_ngay * Decimal('0.5')
    elif gio_le >= 8:
        tien_phat_trong_ngay = gia_mot_ngay

    # Tổng tiền phạt = số ngày trễ * giá 1 ngày + tiền phạt trong ngày cuối
    tong_phat = (so_ngay_tre * gia_mot_ngay) + tien_phat_trong_ngay

    return tong_phat.quantize(Decimal('1'))

def cap_nhat_dich_vu_tu_form(datphong, post_data):
    for key, value in post_data.items():
        if key.startswith("dv_"):
            try:
                dv_id = int(key.split("_")[1])
                so_luong = int(value or 0)
            except (ValueError, IndexError):
                continue

            dv_obj = DichVu.objects.filter(pk=dv_id).first()
            if not dv_obj:
                continue

            if so_luong > 0:
                ChiTietDichVu.objects.update_or_create(
                    ma_dat_phong=datphong,
                    ma_dv=dv_obj,
                    defaults={"so_luong": so_luong}
                )
            else:
                ChiTietDichVu.objects.filter(ma_dat_phong=datphong, ma_dv=dv_obj).delete()

def lay_dich_vu_datphong(dp_or_id):
    dp = _get_dp(dp_or_id)

    # Map dịch vụ đã chọn (dv_id -> số lượng)
    existing_ct = {
        x.ma_dv_id: x.so_luong
        for x in ChiTietDichVu.objects.filter(ma_dat_phong=dp)
    }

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

def huy_dat_phong(ma_dat_phong):
    dp = DatPhong.objects.get(pk=ma_dat_phong)
    dp.trang_thai = 'Đã hủy'
    dp.save()
