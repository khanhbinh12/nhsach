"""Lớp controller gốc: mỗi route là một phương thức, đăng ký vào Blueprint khi khởi tạo ứng dụng."""
def route(duong_dan, **tuy_chon):
    """Gắn một URL cho phương thức; một phương thức có thể có nhiều URL."""
    def gan(ham):
        ham.__dict__.setdefault("_cac_route", []).append((duong_dan, tuy_chon))
        return ham
    return gan


class Controller:
    def dang_ky_vao(self, blueprint):
        # Tên endpoint được lấy từ tên phương thức.
        for ten in dir(type(self)):
            cac_route = getattr(getattr(type(self), ten), "_cac_route", ())
            ham = getattr(self, ten)
            for duong_dan, tuy_chon in cac_route:
                blueprint.add_url_rule(duong_dan, endpoint=ten, view_func=ham, **tuy_chon)
        return blueprint
