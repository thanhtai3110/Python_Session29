import logging
from abc import ABC, abstractmethod

# Cấu hình logging hệ thống
logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s - %(levelname)s - %(message)s"
)

# ==========================================
# 1. LỚP TRỪU TƯỢNG VÀ CÁC LỚP THIẾT BỊ
# ==========================================

class BaseDevice(ABC):
    factory_name = "Rikkei Smart Factory"
    base_maintenance_cost = 1000000

    def __init__(self, device_code: str, device_name: str):
        if not self.validate_device_code(device_code):
            raise ValueError("ERR-IOT-01")
        self._device_code = device_code
        self.device_name = device_name
        self.__operating_hours = 0.0  # Thuộc tính ẩn (Private)

    @property
    def device_code(self):
        return self._device_code

    @property
    def device_name(self):
        return self._device_name

    @device_name.setter
    def device_name(self, value: str):
        # Tự động chuẩn hóa Tên thiết bị (In hoa, xóa khoảng trắng thừa)
        self._device_name = " ".join(value.strip().split()).upper()

    @property
    def operating_hours(self):
        return self.__operating_hours

    def add_operating_hours(self, hours: float):
        if hours < 0:
            raise ValueError("ERR-IOT-03")
        self.__operating_hours += hours

    @abstractmethod
    def track_performance(self):
        pass

    @abstractmethod
    def run_diagnostic(self):
        pass

    # Nạp chồng toán tử cộng (+)
    def __add__(self, other):
        if not isinstance(other, BaseDevice):
            raise TypeError("ERR-IOT-04")
        return self.operating_hours + other.operating_hours

    # Nạp chồng toán tử so sánh nhỏ hơn (<)
    def __lt__(self, other):
        if not isinstance(other, BaseDevice):
            raise TypeError("ERR-IOT-04")
        return self.operating_hours < other.operating_hours

    @staticmethod
    def validate_device_code(device_code: str) -> bool:
        # Kiểm tra mã gồm đúng 10 ký tự và bắt đầu bằng chữ cái
        return len(device_code) == 10 and device_code[0].isalpha()

    @classmethod
    def update_maintenance_cost(cls, new_cost: float):
        if new_cost < 0:
            raise ValueError("ERR-IOT-03")
        cls.base_maintenance_cost = new_cost


class ProductionRobot(BaseDevice):
    def __init__(self, device_code: str, device_name: str):
        super().__init__(device_code, device_name)
        self.completed_products = 0

    def track_performance(self):
        # Giả lập công thức tính OEE dựa trên sản phẩm và số giờ chạy
        if self.operating_hours == 0:
            return 0.0
        # Ví dụ: Định mức lý thuyết là 50 sp/giờ
        ideal_products = self.operating_hours * 50
        oee = (self.completed_products / ideal_products) * 100
        return min(oee, 100.0)

    def run_diagnostic(self):
        status = "Bình thường"
        msg = "Hệ thống cơ khí ổn định."
        if self.completed_products > 10000:
            status = "Cảnh báo bảo dưỡng"
            msg = "Sản lượng vượt quá 10,000 sản phẩm! Cần tra dầu và kiểm tra tay gắp."
        return status, msg


class ThermalSensor(BaseDevice):
    def __init__(self, device_code: str, device_name: str, safety_threshold: float = 80.0):
        super().__init__(device_code, device_name)
        self.current_temperature = 25.0
        self.safety_threshold = safety_threshold

    def track_performance(self):
        # Tính biên độ nhiệt so với ngưỡng an toàn
        return self.safety_threshold - self.current_temperature

    def run_diagnostic(self):
        status = "Bình thường"
        msg = f"Nhiệt độ an toàn ({self.current_temperature}°C)."
        if self.current_temperature > self.safety_threshold:
            status = "Nguy hiểm: Vượt ngưỡng nhiệt!"
            msg = f"Nhiệt độ hiện tại: {self.current_temperature}°C / Ngưỡng an toàn: {self.safety_threshold}°C"
        return status, msg


# Thiết kế Đa kế thừa chuẩn MRO: HybridSmartActuator -> ProductionRobot -> ThermalSensor
class HybridSmartActuator(ProductionRobot, ThermalSensor):
    def __init__(self, device_code: str, device_name: str):
        # Khởi tạo qua cây kế thừa
        ProductionRobot.__init__(self, device_code, device_name)
        ThermalSensor.__init__(self, device_code, device_name)

    def track_performance(self):
        # Sử dụng đa hình kết hợp cả 2 chỉ số
        oee = ProductionRobot.track_performance(self)
        margin = ThermalSensor.track_performance(self)
        return f"OEE: {oee:.1f}% | Biên nhiệt: {margin:.1f}°C"

    def run_diagnostic(self):
        # Ưu tiên kiểm tra cảnh báo nhiệt trước, robot sau
        t_status, t_msg = ThermalSensor.run_diagnostic(self)
        r_status, r_msg = ProductionRobot.run_diagnostic(self)

        if "Nguy hiểm" in t_status:
            return t_status, t_msg
        elif "Cảnh báo" in r_status:
            return r_status, r_msg
        return "Bình thường", "Tất cả các trục truyền động và cảm biến hoạt động tốt."


# ==========================================
# 2. CỔNG NGOẠI VI (DUCK TYPING)
# ==========================================

class MQTTEngineGateway:
    def process_stream(self, device: BaseDevice):
        print("[Hệ thống MQTT Engine]: Đang khởi tạo băng thông kết nối dữ liệu IoT...")
        print(f"Xác thực cổng ngoại vi bằng Duck Typing thành công!")
        print(f"Dữ liệu của thiết bị {device.device_code} đã được đóng gói và xuất chuỗi luồng thành công.")

class ERPReportGateway:
    def process_stream(self, device: BaseDevice):
        print("[Hệ thống ERP Gateway]: Đang kết nối tới máy chủ quản trị trung tâm...")
        print(f"Xác thực cổng ngoại vi bằng Duck Typing thành công!")
        print(f"Số liệu của thiết bị {device.device_code} đã được đồng bộ vào hệ thống ERP.")

def export_telemetry_data(data_gateway, device_object):
    # Kiểm tra tính tương thích Duck Typing qua phương thức `process_stream`
    if not hasattr(data_gateway, "process_stream") or not callable(getattr(data_gateway, "process_stream")):
        raise TypeError("ERR-IOT-05")
    data_gateway.process_stream(device_object)


# ==========================================
# 3. QUẢN LÝ MÃ LỖI VÀ CLI MENU
# ==========================================

ERROR_MESSAGES = {
    "ERR-IOT-01": "[Lỗi] (ERR-IOT-01): Mã thiết bị không hợp lệ! Phải gồm đúng 10 ký tự và bắt đầu bằng tiền tố quy định.",
    "ERR-IOT-02": "[Lỗi] (ERR-IOT-02): Thao tác bị từ chối! Hệ thống chưa có thông tin thiết bị hoạt động.",
    "ERR-IOT-03": "[Lỗi] (ERR-IOT-03): Định dạng dữ liệu sai! Giá trị nhập vào phải là số lớn hơn 0.",
    "ERR-IOT-04": "[Lỗi] (ERR-IOT-04): Lỗi kiểu dữ liệu! Không thể thực hiện toán tử với đối tượng ngoài hệ thống.",
    "ERR-IOT-05": "[Lỗi] (ERR-IOT-05): Xung đột kiến trúc! Không thể xuất dữ liệu do cấu hình cổng ngoại vi không tương thích.",
    "ERR-IOT-06": "[Lỗi] (ERR-IOT-06): Lựa chọn không hợp lệ! Vui lòng nhập đúng số thứ tự chức năng từ 1 đến 7."
}

def print_error(code):
    print(ERROR_MESSAGES.get(code, f"[Lỗi] Mã lỗi không xác định: {code}"))
    logging.error(f"Hệ thống phát sinh mã lỗi: {code}")

def main():
    devices_list = []
    current_device = None

    while True:
        print("\n--- RIKKEI SMART FACTORY IOT SIMULATOR ---")
        print("1. Đăng ký & Khởi tạo thiết bị IoT mới")
        print("2. Xem thông tin thiết bị & Thứ tự kế thừa (MRO)")
        print("3. Check-in giờ vận hành & Cập nhật chỉ số hiệu suất")
        print("4. Thực thi quy trình tự chẩn đoán kỹ thuật (Diagnostic)")
        print("5. Cộng gộp thời gian tải & So sánh hao mòn")
        print("6. Xuất dữ liệu vận hành ra Cổng ngoại vi")
        print("7. Thoát chương trình")

        choice = input("Chọn chức năng (1-7): ").strip()

        if choice == '1':
            print("\n--- ĐĂNG KÝ THIẾT BỊ IOT MỚI ---")
            print("1. Production Robot (Robot sản xuất lắp ráp)")
            print("2. Thermal Sensor (Cảm biến nhiệt độ)")
            print("3. Hybrid Smart Actuator (Thiết bị truyền động lai)")
            type_choice = input("Chọn phân loại thiết bị (1-3): ").strip()

            if type_choice not in ['1', '2', '3']:
                print_error("ERR-IOT-06")
                continue

            code = input("Nhập mã thiết bị 10 ký tự: ").strip()
            name = input("Nhập tên thiết bị: ")

            try:
                if type_choice == '1':
                    new_device = ProductionRobot(code, name)
                elif type_choice == '2':
                    new_device = ThermalSensor(code, name)
                else:
                    new_device = HybridSmartActuator(code, name)

                # Cập nhật setter tự động format tên
                new_device.device_name = name
                devices_list.append(new_device)
                current_device = new_device
                print(f"[Thành công]: Đăng ký thiết bị thành công!")
                print(f"Tên thiết bị: {current_device.device_name}")

            except ValueError as e:
                if str(e) == "ERR-IOT-01":
                    print_error("ERR-IOT-01")
                else:
                    print(f"[Lỗi hệ thống]: {e}")

        elif choice in ['2', '3', '4', '5', '6']:
            if current_device is None:
                print_error("ERR-IOT-02")
                continue

            if choice == '2':
                print("\n--- THÔNG TIN THIẾT BỊ HIỆN TẠI ---")
                print(f"Loại thiết bị: {type(current_device).__name__}")
                print(f"Nhà máy: {current_device.factory_name}")
                print(f"Mã thiết bị: {current_device.device_code}")
                print(f"Tên thiết bị: {current_device.device_name}")
                print(f"Số giờ vận hành: {current_device.operating_hours} giờ")

                if isinstance(current_device, ProductionRobot):
                    print(f"Sản phẩm hoàn thành: {current_device.completed_products} sản phẩm")
                if isinstance(current_device, ThermalSensor):
                    print(f"Nhiệt độ hiện tại: {current_device.current_temperature} độ C")

                # Hiển thị chuỗi MRO
                mro_chain = " -> ".join([cls.__name__ for cls in type(current_device).__mro__])
                print(f"[Hệ thống MRO]: {mro_chain}")

            elif choice == '3':
                print("\n--- GHI NHẬN SỐ LIỆU VẬN HÀNH ---")
                try:
                    hours_input = input("Nhập số giờ chạy mới phát sinh: ").strip()
                    hours = float(hours_input)
                    if hours <= 0: raise ValueError

                    current_device.add_operating_hours(hours)

                    if isinstance(current_device, ProductionRobot):
                        prod_input = input("Nhập số lượng sản phẩm hoàn thành mới bổ sung: ").strip()
                        prod = int(prod_input)
                        if prod < 0: raise ValueError
                        current_device.completed_products += prod

                    if isinstance(current_device, ThermalSensor):
                        temp_input = input("Nhập cập nhật nhiệt độ hiện tại mới: ").strip()
                        temp = float(temp_input)
                        current_device.current_temperature = temp

                    print("[Thành công]: Đã cập nhật số liệu vận hành.")
                    print(f"Tổng số giờ chạy tích lũy: {current_device.operating_hours} giờ.")

                    perf = current_device.track_performance()
                    if isinstance(current_device, HybridSmartActuator):
                        print(f"Chỉ số hiệu suất: {perf}")
                    elif isinstance(current_device, ProductionRobot):
                        print(f"Chỉ số hiệu suất thiết bị tổng thể (OEE): {perf:.1f}%")
                    elif isinstance(current_device, ThermalSensor):
                        print(f"Biên độ nhiệt an toàn còn lại: {perf:.1f} độ C")

                except ValueError:
                    print_error("ERR-IOT-03")

            elif choice == '4':
                print("\n--- QUY TRÌNH TỰ CHẨN ĐOÁN LỖI KỸ THUẬT ---")
                status, msg = current_device.run_diagnostic()
                if "Bình thường" not in status:
                    print(f"[Cảnh báo hệ thống]: Thiết bị phát hiện trạng thái bất thường!")
                print(f"Kết quả chẩn đoán: {status} ({msg})")
                print(f"Định mức chi phí bảo trì hệ thống dự kiến: {current_device.base_maintenance_cost:,} VND")

            elif choice == '5':
                print("\n--- KIỂM KÊ & SO SÁNH TẢI (OPERATOR OVERLOADING) ---")
                print(f"Thiết bị hiện tại (A): {current_device.device_code} (Số giờ chạy: {current_device.operating_hours} giờ)")

                # Lọc danh sách thiết bị đối ứng khác thiết bị hiện tại
                other_devices = [d for d in devices_list if d.device_code != current_device.device_code]
                if not other_devices:
                    print("[Thông báo]: Không có thiết bị khác trong hệ thống để so sánh. Vui lòng đăng ký thêm!")
                    continue

                print("Danh sách thiết bị đối ứng khả dụng:")
                for idx, d in enumerate(other_devices):
                    print(f"{idx + 1}. {d.device_code} ({d.device_name} - Số giờ chạy: {d.operating_hours} giờ)")

                target_choice = input("Chọn số thứ tự thiết bị đối ứng (B): ").strip()
                try:
                    t_idx = int(target_choice) - 1
                    if t_idx < 0 or t_idx >= len(other_devices): raise ValueError
                    device_b = other_devices[t_idx]

                    # Thực hiện so sánh (__lt__)
                    if current_device < device_b:
                        cmp_res = "ÍT HƠN"
                    else:
                        cmp_res = "NHIỀU HƠN HOẶC BẰNG"

                    # Thực hiện cộng dồn (__add__)
                    total_hours = current_device + device_b

                    print(f"[Kết quả So sánh (__lt__)]: Hao mòn (số giờ chạy) của thiết bị A {cmp_res} thiết bị B.")
                    print(f"[Kết quả Tổng hợp (__add__)]: Tổng thời gian tải vận hành của cả 2 thiết bị là: {total_hours} giờ.")
                except (ValueError, IndexError):
                    print_error("ERR-IOT-03")
                except TypeError:
                    print_error("ERR-IOT-04")

            elif choice == '6':
                print("\n--- XUẤT DỮ LIỆU VẬN HÀNH RA CỔNG NGOẠI VI ---")
                print("1. Xuất dữ liệu qua cổng MQTT (Cloud Stream)")
                print("2. Đồng bộ số liệu vào hệ thống quản trị ERP")
                print("3. Giả lập cổng lỗi (Kiểm tra kiến trúc)")
                gt_choice = input("Chọn cổng kết nối ngoại vi (1-3): ").strip()

                if gt_choice == '1':
                    gateway = MQTTEngineGateway()
                elif gt_choice == '2':
                    gateway = ERPReportGateway()
                elif gt_choice == '3':
                    gateway = object() # Không có phương thức process_stream
                else:
                    print_error("ERR-IOT-06")
                    continue

                try:
                    export_telemetry_data(gateway, current_device)
                except TypeError:
                    print_error("ERR-IOT-05")

        elif choice == '7':
            print("\nCảm ơn bạn đã sử dụng hệ thống Quản lý Thiết bị Rikkei Smart Factory IoT Pro!")
            break
        else:
            print_error("ERR-IOT-06")

if __name__ == "__main__":
    main()