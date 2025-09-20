from django import forms
from .models import NhanVien
from .models import LoaiPhong
from .models import GiaPhongTheoMua
from .models import DatPhong, ChiTietDatPhong, KhachHang, Phong
from django import forms
from django.db.models import Q
from datetime import datetime
from .models import DatPhong, Phong, KhachHang, LoaiPhong, ChiTietDatPhong
from django.forms import modelformset_factory
from .models import KhachHangPhuThuoc
GIOI_TINH_CHOICES = [
    ('Nam', 'Nam'),
    ('Nữ', 'Nữ'),
]


class NhanVienForm(forms.ModelForm):
    GIOI_TINH_CHOICES = [
        ('Nam', 'Nam'),
        ('Nữ', 'Nữ')
    ]
    gioi_tinh = forms.ChoiceField(choices=GIOI_TINH_CHOICES, widget=forms.RadioSelect)


    class Meta:
        model = NhanVien
        fields = ['ho_ten', 'ngay_sinh', 'gioi_tinh', 'so_dien_thoai', 'cmnd', 'email', 'dia_chi']

class KhachHangForm(forms.ModelForm):
    class Meta:
        model = KhachHang
        fields = ['ho_ten', 'cmnd', 'so_dien_thoai', 'email', 'dia_chi', 'quoc_tich']
        widgets = {
            'ho_ten': forms.TextInput(attrs={'class': 'form-control'}),
            'cmnd': forms.TextInput(attrs={'class': 'form-control'}),
            'so_dien_thoai': forms.TextInput(attrs={'class': 'form-control'}),
            'email': forms.EmailInput(attrs={'class': 'form-control'}),
            'dia_chi': forms.TextInput(attrs={'class': 'form-control'}),
            'quoc_tich': forms.TextInput(attrs={'class': 'form-control'}),
        }

class LoaiPhongForm(forms.ModelForm):
    class Meta:
        model = LoaiPhong
        fields = ['ten_loai', 'so_nguoi_toi_da']
        labels = {
            'ten_loai': 'Tên loại phòng',
            'so_nguoi_toi_da': 'Số người tối đa'
        }

class GiaPhongForm(forms.ModelForm):
    class Meta:
        model = GiaPhongTheoMua
        fields = ['ma_loai', 'gia', 'tu_ngay', 'den_ngay']
        widgets = {
            'tu_ngay': forms.DateInput(attrs={'type': 'date'}),
            'den_ngay': forms.DateInput(attrs={'type': 'date'}),
        }

    def clean_gia(self):
        gia = self.cleaned_data.get('gia')
        if gia is None or gia <= 0:
            raise forms.ValidationError("Giá phòng phải là số dương.")
        return gia
class PhongForm(forms.ModelForm):
    class Meta:
        model = Phong
        fields = ['ten_phong', 'mo_ta', 'ma_loai', 'tinh_trang']
        widgets = {
            'ten_phong': forms.TextInput(attrs={'class': 'form-control'}),
            'mo_ta': forms.Textarea(attrs={'class': 'form-control', 'rows': 3}),
            'ma_loai': forms.Select(attrs={'class': 'form-select'}),
            'tinh_trang': forms.Select(attrs={'class': 'form-select'}),
        }

class DangNhapForm(forms.Form):
    ten_dang_nhap = forms.CharField(
        label='Tên đăng nhập',
        widget=forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'Tên đăng nhập'})
    )
    mat_khau = forms.CharField(
        label='Mật khẩu',
        widget=forms.PasswordInput(attrs={'class': 'form-control', 'placeholder': 'Mật khẩu'})
    )

TRANG_THAI_CHOICES = [
    ('Đặt trước', 'Đặt trước'),
    ('Đã nhận phòng', 'Đã nhận phòng'),
    ('Đã trả phòng', 'Đã trả phòng'),
    ('Đã hủy', 'Đã hủy'),
]


class DatPhongForm(forms.ModelForm):
    loai_phong = forms.ModelChoiceField(
        queryset=LoaiPhong.objects.all(),
        required=True,
        label="Loại phòng"
    )

    class Meta:
        model = DatPhong
        fields = ["ma_kh", "ngay_den", "ngay_di", "loai_phong"]
        widgets = {
            "ngay_den": forms.DateInput(attrs={'type': 'date'}),
            "ngay_di": forms.DateInput(attrs={'type': 'date'}),
        }

class KhachHangPhuThuocForm(forms.ModelForm):
    class Meta:
        model = KhachHangPhuThuoc
        fields = ['ho_ten', 'cmnd']

KhachHangPhuThuocFormSet = modelformset_factory(
    KhachHangPhuThuoc,
    form=KhachHangPhuThuocForm,
    extra=0,  # khởi tạo 0 form, JS sẽ thêm theo số lượng
    can_delete=False
)

from django import forms
from .models import TaiKhoan, NhanVien

class TaiKhoanForm(forms.ModelForm):
    mat_khau = forms.CharField(widget=forms.PasswordInput, label="Mật khẩu")

    class Meta:
        model = TaiKhoan
        fields = ['ten_dang_nhap', 'mat_khau', 'ma_nv', 'vai_tro']
        labels = {
            'ten_dang_nhap': 'Tên đăng nhập',
            'mat_khau': 'Mật khẩu',
            'ma_nv': 'Nhân viên',
            'vai_tro': 'Vai trò',
        }
