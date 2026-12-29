"""Tra số hiệu bưu gửi EMS của Bưu điện Việt Nam (VNPost): list xếp sẵn + tìm kiếm nhị phân và set; đo thời gian, bộ nhớ."""
from bisect import bisect_left
import random
import re
import sys
import timeit


def make_codes():
    """Có sẵn. Dữ liệu mẫu: các số hiệu đang lưu kho, đã xếp tăng dần."""
    return ["EE100200301VN", "EE100200315VN", "EE100200342VN", "EE100200388VN", "EE100200410VN",
            "EE100200457VN", "EE100200493VN", "EE100200520VN"]


def check_code(text):
    """Số hiệu dạng EE + 9 chữ số + VN (không phân biệt hoa thường); trả chuỗi viết hoa."""
    code = text.strip().upper()
    if not re.fullmatch(r"EE[0-9]{9}VN", code):
        raise ValueError("Số hiệu phải có dạng EE, 9 chữ số, VN")
    return code


class Tracker:
    """Kho bưu gửi: codes là list luôn xếp tăng dần, code_set là set cùng nội dung (hai cấu trúc luôn khớp)."""

    def __init__(self, codes=()):
        self.codes = sorted(codes)
        self.code_set = set(self.codes)

    def has_list(self, code):
        """Có số hiệu trong list không: tìm vị trí bằng bisect rồi so một phần tử; không dùng in trên list."""
        i = bisect_left(self.codes, code)
        # i có thể bằng len nên phải kiểm tra trước khi truy cập
        return i < len(self.codes) and self.codes[i] == code

    def has_set(self, code):
        """Có số hiệu trong set không."""
        return code in self.code_set

    def add(self, text):
        """Nhận bưu gửi vào kho; trả (số hiệu, vị trí trong list)."""
        code = check_code(text)
        if self.has_set(code):
            raise ValueError(f"Số hiệu đã có: {code}")
        i = bisect_left(self.codes, code)
        self.codes.insert(i, code)  # chèn đúng chỗ nên list vẫn tăng dần
        self.code_set.add(code)
        return code, i

    def deliver(self, text):
        """Phát xong: bỏ số hiệu khỏi cả list và set; trả số hiệu."""
        code = check_code(text)
        if not self.has_list(code):
            raise ValueError(f"Không có số hiệu: {code}")
        self.codes.pop(bisect_left(self.codes, code))
        self.code_set.remove(code)
        return code

    def batch(self, text):
        """Kiểm tra nhiều số hiệu (cách nhau bởi khoảng trắng hoặc dấu phẩy); trả (list có, list không có) theo thứ tự nhập."""
        parts = text.replace(",", " ").split()
        if not parts:
            raise ValueError("Chưa nhập số hiệu nào")

        # kiểm tra hết định dạng trước, một số sai thì cả lượt báo lỗi
        codes = [check_code(part) for part in parts]
        found = []
        missing = []
        for code in codes:
            if self.has_list(code):
                found.append(code)
            else:
                missing.append(code)
        return found, missing


def benchmark(sizes=(100000, 200000, 400000), queries=20000):
    """Mỗi n một dòng (n, ms list nhị phân, ms set, KB list, KB set) cho cùng queries số hiệu ngẫu nhiên; hạt giống 20."""
    random.seed(20)
    rows = []
    for n in sizes:
        # kho chỉ chứa số chẵn nên khoảng một nửa lượt tra là không có
        tracker = Tracker([f"EE{i:09d}VN" for i in range(0, 2 * n, 2)])
        targets = [f"EE{random.randrange(2 * n):09d}VN" for _ in range(queries)]

        list_time = timeit.timeit(lambda: [tracker.has_list(code) for code in targets], number=1)
        set_time = timeit.timeit(lambda: [tracker.has_set(code) for code in targets], number=1)

        list_kb = round(sys.getsizeof(tracker.codes) / 1024)
        set_kb = round(sys.getsizeof(tracker.code_set) / 1024)
        rows.append((n, list_time * 1000, set_time * 1000, list_kb, set_kb))
    return rows