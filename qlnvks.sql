CREATE DATABASE IF NOT EXISTS QLKhachSan;
USE QLKhachSan;

-- Bảng nhân viên
CREATE TABLE NhanVien (
    MaNV INT PRIMARY KEY AUTO_INCREMENT,
    HoTen VARCHAR(100),
    NgaySinh DATE,
    GioiTinh VARCHAR(10),
    SoDienThoai VARCHAR(20),
    CMND VARCHAR(20),
    DiaChi VARCHAR(200)
);

-- Bảng tài khoản đăng nhập
CREATE TABLE TaiKhoan (
    TenDangNhap VARCHAR(50) PRIMARY KEY,
    MatKhau VARCHAR(100),
    MaNV INT UNIQUE,
    VaiTro VARCHAR(20),
    FOREIGN KEY (MaNV) REFERENCES NhanVien(MaNV)
);

-- Bảng khách hàng
CREATE TABLE KhachHang (
    MaKH INT PRIMARY KEY AUTO_INCREMENT,
    HoTen VARCHAR(100),
    CMND VARCHAR(20),
    SoDienThoai VARCHAR(20),
    DiaChi VARCHAR(200),
    QuocTich VARCHAR(50)
);

-- Bảng loại phòng
CREATE TABLE LoaiPhong (
    MaLoai INT PRIMARY KEY AUTO_INCREMENT,
    TenLoai VARCHAR(50),
    SoNguoiToiDa INT
);

-- Bảng phòng
CREATE TABLE Phong (
    MaPhong INT PRIMARY KEY AUTO_INCREMENT,
    TenPhong VARCHAR(50),
    MaLoai INT,
    TinhTrang VARCHAR(20),
    MoTa VARCHAR(200),
    FOREIGN KEY (MaLoai) REFERENCES LoaiPhong(MaLoai)
);

-- Giá phòng theo mùa
CREATE TABLE GiaPhongTheoMua (
    MaGia INT PRIMARY KEY AUTO_INCREMENT,
    MaLoai INT,
    Gia DECIMAL(18,2),
    TuNgay DATE,
    DenNgay DATE,
    FOREIGN KEY (MaLoai) REFERENCES LoaiPhong(MaLoai)
);

-- Đặt phòng
CREATE TABLE DatPhong (
    MaDatPhong INT PRIMARY KEY AUTO_INCREMENT,
    NgayDat DATE,
    NgayDen DATE,
    NgayDi DATE,
    MaNV INT,
    MaKH INT,
    TrangThai VARCHAR(30),
    FOREIGN KEY (MaNV) REFERENCES NhanVien(MaNV),
    FOREIGN KEY (MaKH) REFERENCES KhachHang(MaKH)
);

-- Chi tiết đặt phòng
CREATE TABLE ChiTietDatPhong (
    MaDatPhong INT,
    MaPhong INT,
    MaKH INT,
    PRIMARY KEY (MaDatPhong, MaPhong, MaKH),
    FOREIGN KEY (MaDatPhong) REFERENCES DatPhong(MaDatPhong),
    FOREIGN KEY (MaPhong) REFERENCES Phong(MaPhong),
    FOREIGN KEY (MaKH) REFERENCES KhachHang(MaKH)
);

-- Thanh toán
-- Thanh toán
CREATE TABLE ThanhToan (
    MaThanhToan INT PRIMARY KEY AUTO_INCREMENT,
    MaDatPhong INT,
    NgayThanhToan DATE,
    TongTien DECIMAL(18,2),
    HinhThuc VARCHAR(50),
    TienDichVu DECIMAL(18,2) DEFAULT 0,
    TienPhat DECIMAL(18,2) DEFAULT 0,
    FOREIGN KEY (MaDatPhong) REFERENCES DatPhong(MaDatPhong)
);

-- Dịch vụ
CREATE TABLE DichVu (
    MaDV INT PRIMARY KEY AUTO_INCREMENT,
    TenDV VARCHAR(100),
    DonGia DECIMAL(18,2)
);


CREATE TABLE PhuThuPhong (
    MaDatPhong INT PRIMARY KEY,
    SoNgayTre INT,
    TienPhat DECIMAL(18, 2),
    FOREIGN KEY (MaDatPhong) REFERENCES DatPhong(MaDatPhong)
);

CREATE TABLE ChiTietDichVu (
    MaDatPhong INT,
    MaDV INT,
    SoLuong INT,
    PRIMARY KEY (MaDatPhong, MaDV),
    FOREIGN KEY (MaDatPhong) REFERENCES DatPhong(MaDatPhong),
    FOREIGN KEY (MaDV) REFERENCES DichVu(MaDV)
);
CREATE TABLE KhachHangPhuThuoc (
    MaKHPhuThuoc INT PRIMARY KEY AUTO_INCREMENT,
    HoTen NVARCHAR(100) NOT NULL,
    CMND NVARCHAR(20) NOT NULL
);

-- Liên kết khách hàng phụ thuộc với đặt phòng
CREATE TABLE KhachHangPhuThuoc_DatPhong (
    MaDatPhong INT NOT NULL,
    MaKHPhuThuoc INT NOT NULL,
    PRIMARY KEY (MaDatPhong, MaKHPhuThuoc),
    FOREIGN KEY (MaDatPhong) REFERENCES DatPhong(MaDatPhong),
    FOREIGN KEY (MaKHPhuThuoc) REFERENCES KhachHangPhuThuoc(MaKHPhuThuoc)
);
ALTER TABLE KhachHang 
ADD Email VARCHAR(100) NULL;
ALTER TABLE NhanVien
ADD Email VARCHAR(100);

SELECT * FROM NhanVien;
INSERT INTO LoaiPhong (TenLoai, SoNguoiToiDa)
VALUES 
(N'Phòng đơn', 2),
(N'Phòng đôi', 4),
(N'Phòng VIP', 2);
INSERT INTO GiaPhongTheoMua (MaLoai, Gia, TuNgay, DenNgay)
VALUES 
(1, 500000, '2025-01-01', '2025-12-31'),
(2, 800000, '2025-01-01', '2025-12-31'),
(3, 1600000, '2025-01-01', '2025-12-31');

INSERT INTO Phong (TenPhong, MaLoai, TinhTrang, MoTa)
VALUES 
(N'101', 1, N'Trống', N'Phòng đơn có cửa sổ'),
(N'102', 2, N'Trống', N'Phòng đôi có ban công'),
(N'103', 2, N'Trống', N'Phòng đôi có ban công'),
(N'201', 1, N'Trống', N'Phòng đơn có cửa sổ'),
(N'202', 2, N'Trống', N'Phòng đôi có ban công'),
(N'203', 1, N'Trống', N'Phòng đơn có cửa sổ'),
(N'301', 3, N'Trống', N'Phòng VIP view biển'),
(N'401', 3, N'Trống', N'Phòng VIP view núi'),
(N'501', 3, N'Trống', N'Phòng VIP view biển');
SELECT * FROM Phong;
DELETE FROM Phong;
ALTER TABLE Phong AUTO_INCREMENT = 1;

-- Tắt kiểm tra ràng buộc
-- SET FOREIGN_KEY_CHECKS = 0;

-- Xóa tất cả dữ liệu trong bảng
-- TRUNCATE TABLE phong;

-- Reset AUTO_INCREMENT về 1
-- ALTER TABLE phong AUTO_INCREMENT = 1;

-- Bật lại kiểm tra ràng buộc
-- SET FOREIGN_KEY_CHECKS = 1;
INSERT INTO TaiKhoan (TenDangNhap, MatKhau, MaNV, VaiTro)
VALUES 
('admin', 'admin123', 1, N'Quản lý'),
('letan1', '123456', 2, N'Lễ tân');


select * from chitietdatphong;

INSERT INTO DichVu (TenDV, DonGia)
VALUES 
(N'Nước suối', 10000),
(N'Nước ngọt', 20000),
(N'Bánh snack', 20000),
(N'Trái cây', 30000),
(N'Giặt ủi', 50000),
(N'Gọi taxi hộ', 20000),
(N'Buffet sáng', 100000);
select* from DichVu;

ALTER TABLE chitietdatphong DROP PRIMARY KEY;
ALTER TABLE chitietdatphong DROP COLUMN ma_kh;

ALTER TABLE chitietdatphong 
ADD COLUMN id INT NOT NULL AUTO_INCREMENT PRIMARY KEY FIRST;

ALTER TABLE chitietdatphong 
ADD UNIQUE KEY unique_dp_phong (ma_dat_phong, ma_phong);

select* from datphong;
select* from chitietdatphong;
-- 1️⃣ Xóa foreign key MaKH
ALTER TABLE chitietdatphong DROP FOREIGN KEY chitietdatphong_ibfk_3;

-- 2️⃣ Xóa cột MaKH
ALTER TABLE chitietdatphong DROP COLUMN MaKH;

-- 3️⃣ Thêm cột id tự tăng làm primary key
ALTER TABLE chitietdatphong 
ADD COLUMN id INT NOT NULL AUTO_INCREMENT PRIMARY KEY FIRST;

-- 4️⃣ Thêm unique constraint cho (MaDatPhong, MaPhong)
ALTER TABLE chitietdatphong 
ADD UNIQUE KEY unique_dp_phong (MaDatPhong, MaPhong);

SHOW CREATE TABLE chitietdatphong;

ALTER TABLE chitietdatphong 
ADD COLUMN id INT NOT NULL AUTO_INCREMENT PRIMARY KEY FIRST;

ALTER TABLE chitietdatphong 
ADD UNIQUE KEY unique_dp_phong (MaDatPhong, MaPhong);

ALTER TABLE chitietdatphong DROP PRIMARY KEY;

ALTER TABLE chitietdatphong
ADD COLUMN id INT NOT NULL AUTO_INCREMENT PRIMARY KEY FIRST;

ALTER TABLE chitietdatphong
ADD UNIQUE KEY unique_dp_phong (MaDatPhong, MaPhong);
select * from giaphongtheomua;
select * from chitietdatphong;
select* from datphong;
select* from thanhtoan;
select* from khachhang;
select* from phong;
select* from khachhangphuthuoc;
select* from khachhangphuthuoc_datphong;
SET FOREIGN_KEY_CHECKS = 0;

select *
from dichvu;

select *
from chitietdichvu;

select *
from datphong;

select *
from chitietdatphong;
-- Tắt kiểm tra ràng buộc
-- SET FOREIGN_KEY_CHECKS = 0;

-- Xóa tất cả dữ liệu trong bảng
-- TRUNCATE TABLE datphong;

-- Reset AUTO_INCREMENT về 1
-- ALTER TABLE datphong AUTO_INCREMENT = 1;

-- Bật lại kiểm tra ràng buộc
-- SET FOREIGN_KEY_CHECKS = 1;
DELETE FROM chitietdatphong;
ALTER TABLE chitietdatphong AUTO_INCREMENT = 1;

DELETE FROM datphong;
ALTER TABLE datphong AUTO_INCREMENT = 1;
select *
from datphong;

select *
from thanhtoan;
select *
from chitietdichvu;

select * 
from giaphongtheomua;

select * 
from nhanvien;
select*
from phong;
delete 
from phong
where TenPhong="601";