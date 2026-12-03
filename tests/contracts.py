"""Hợp đồng biến theo route và ca render."""
from dataclasses import dataclass


@dataclass(frozen=True)
class Ca:
    duong_dan: str
    tep: str
    bien: str = ""
    ma: int = 200


CHUNG = {"csrf", "khach", "la_quan_ly", "so_trong_gio", "danh_muc_menu", "so_don_dang_xu_ly", "request"}

KHACH = (
    Ca("/", "home.html", "sach_moi ban_chay danh_muc noi_bat tieu_diem uu_dai goc_review ten_khoi vua_xem"),
    Ca("/sach", "book_list.html", "ket_qua bo_loc danh_muc danh_muc_dang_chon danh_muc_kem_dem"),
    Ca("/sach?q=khong-tim-thay", "book_list.html", "ket_qua bo_loc danh_muc danh_muc_dang_chon danh_muc_kem_dem"),
    Ca("/sach/1", "book_detail.html", "sach danh_gia lien_quan co_the_danh_gia danh_gia_cua_toi danh_muc_sach bai_review cung_tac_gia vua_xem"),
    Ca("/sach/9999", "error.html", "ma_loi tieu_de thong_bao", 404),
    Ca("/gio", "cart.html", "gio"),
    Ca("/dat-hang", "checkout.html", "gio giao_toi mo_form_giao mac_dinh ma_thao_tac loi loi_truong ma_giam_gia"),
    Ca("/don/{ma_tra_cuu}", "order.html", "don qr_svg ngan_hang co_the_huy huy_con_lai_giay"),
    Ca("/dang-ky", "account/register.html", "form loi_truong"),
    Ca("/dang-nhap", "account/login.html", "form"),
    Ca("/tai-khoan", "account/profile.html", "ho_so loi_truong so_don"),
    Ca("/tai-khoan/don-hang", "account/orders.html", "don loc dem"),
)

QUAN_LY = (
    Ca("/quan-ly/dang-nhap", "admin/login.html"),
    Ca("/quan-ly/", "admin/dashboard.html", "the doanh_thu_ngay doanh_thu_thang ban_chay sap_het don_cho_thanh_toan"),
    Ca("/quan-ly/sach", "admin/books.html", "ket_qua danh_muc bo_loc loc"),
    Ca("/quan-ly/sach/moi", "admin/edit_book.html", "sach danh_muc form ma_thao_tac loi_truong"),
    Ca("/quan-ly/sach/1/sua", "admin/edit_book.html", "sach danh_muc form ma_thao_tac loi_truong"),
    Ca("/quan-ly/danh-muc", "admin/categories.html", "danh_muc"),
    Ca("/quan-ly/tu-dong", "admin/automation.html", "cai_dat loi_truong lan_chay_cuoi ket_qua_gan_day"),
    Ca("/quan-ly/don", "admin/orders.html", "ket_qua loc cac_trang_thai q"),
    Ca("/quan-ly/don/1", "admin/order_detail.html", "don buoc_tiep"),
    Ca("/quan-ly/don/1/hoa-don", "admin/invoice.html", "don cua_hang"),
    Ca("/quan-ly/khach-hang", "admin/customers.html", "khach_hang"),
    Ca("/quan-ly/ma-giam-gia", "admin/discounts.html", "ma_giam_gia"),
    Ca("/quan-ly/danh-gia", "admin/ratings.html", "danh_gia"),
    Ca("/quan-ly/review/moi", "admin/new_review.html", "form loi_truong sach_chua_co_review"),
)

LOI = (
    Ca("/dat-hang", "checkout.html", "gio giao_toi mo_form_giao mac_dinh ma_thao_tac loi loi_truong ma_giam_gia", 400),
    Ca("/tai-khoan/ho-so", "account/profile.html", "ho_so loi_truong so_don", 400),
    Ca("/gio/them", "error.html", "ma_loi tieu_de thong_bao", 400),
)
