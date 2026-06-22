from abc import ABC, abstractmethod


class BaseVehicle(ABC):
    def __init__(self, plate):
        self.plate = plate
        self.__odometer = 0

    @property
    def odometer(self):
        return self.__odometer

    @staticmethod
    def validate_license_plate(plate):
        plate = plate.strip()
        return len(plate) == 9 and plate.startswith("29")

    def drive(self, distance):
        if distance <= 0:
            raise ValueError("Số km phải lớn hơn 0!")
        self.__odometer += distance

    @abstractmethod
    def calculate_efficiency(self):
        pass

    def __lt__(self, other):
        return self.odometer < other.odometer


class AutonomousFeature:
    def calculate_efficiency(self):
        return 95.0


class ElectricBus(BaseVehicle):
    def calculate_efficiency(self):
        efficiency = 100 - self.odometer * 0.05
        return max(efficiency, 50.0)


class RoboBus(ElectricBus, AutonomousFeature):
    def calculate_efficiency(self):
        electric = ElectricBus.calculate_efficiency(self)
        auto = AutonomousFeature.calculate_efficiency(self)
        return (electric + auto) / 2


current_vehicle = None

while True:
    print("\nChọn chức năng (1-2):")
    print("1. Khởi tạo xe")
    print("2. Giả lập vận hành")
    print("3.Thoát")

    choice = input("Nhập lựa chọn: ")

    match choice:

        case "1":
            print("--- KHỞI TẠO XE LAI ROBOBUS ---")

            while True:
                plate = input(
                    "Nhập biển số xe (9 ký tự, bắt đầu bằng 29): ")

                if BaseVehicle.validate_license_plate(plate):
                    current_vehicle = RoboBus(plate)

                    print("\n[Thành công]: Khởi tạo phương tiện RoboBus thành công!")

                    print("\n[MRO Architecture]: ", end="")
                    print(" → ".join(cls.__name__ for cls in RoboBus.__mro__))

                    break

                print("Biển số không hợp lệ!")

        case "2":
            print("\n--- GIẢ LẬP VẬN HÀNH PHƯƠNG TIỆN ---")

            if current_vehicle is None:
                print("Chưa khởi tạo xe!")
                continue

            try:
                distance = float(
                    input("Nhập số km di chuyển mới phát sinh: "))

                current_vehicle.drive(distance)

                print("\n[Thành công]: Cập nhật lộ trình xe chạy thành công.")
                print(
                    f"Tổng quãng đường tích lũy (Odometer): {current_vehicle.odometer:.1f} km")
                print(
                    f"Hiệu suất tiêu thụ năng lượng tích hợp: {current_vehicle.calculate_efficiency():.1f}%")

            except ValueError:
                print("Dữ liệu không hợp lệ!")

        case "3":
            print("Đã thoát chương trình....")
            break
        
        case _:
            print("Lựa chọn không hợp lệ!")
