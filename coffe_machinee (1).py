from abc import ABC, abstractmethod
from enum import Enum
from functools import total_ordering
from typing import List, Dict, Any, Optional

# BAGIAN 1: Fondasi OOP & Exception Kustom


class CoffeeMachineException(Exception):
    """Kelas dasar untuk semua exception kustom pada sistem mesin kopi."""
    pass

class ResourceInsufficientError(CoffeeMachineException):
    """Exception jika bahan baku di dalam mesin tidak mencukupi."""
    pass

class MachineStateError(CoffeeMachineException):
    """Exception jika aksi dilakukan pada State Machine yang tidak valid."""
    pass


# BAGIAN 2: Mixin (Minimal 2 Mixin Berfungsi)

class LoggingMixin:
    """Mixin untuk menyediakan fungsi pencatatan log otomatis pada komponen."""
    def log_action(self, message: str) -> None:
        print(f"[LOG - {self.__class__.__name__}]: {message}")

class CleanableMixin:
    """Mixin untuk komponen yang membutuhkan siklus pembersihan manual/otomatis."""
    def __init__(self, *args: Any, **kwargs: Any) -> None:
        super().__init__(*args, **kwargs)
        self._is_clean: bool = True

    def perform_cleaning(self) -> None:
        self._is_clean = True
        print(f"[{self.__class__.__name__}]: Komponen berhasil dibersihkan.")


# ==========================================
# BAGIAN 3: Abstract Base Class (ABC) & Polimorfisme
# ==========================================
# poliforisme itu adalah metod yang digunakan banyak bentuk atau perilaku
class NotificationService(ABC):
    """ABC sebagai kontrak utama untuk sistem notifikasi (Memenuhi OCP)."""
    @abstractmethod
    def send_notification(self, message: str) -> None:
        """Mengirimkan pesan notifikasi ke media tertentu."""
        pass

class WhatsAppNotification(NotificationService):
    """Layanan notifikasi melalui WhatsApp (Ekstensi OCP 1)."""
    def send_notification(self, message: str) -> None:
        print(f"[Notifikasi WA]: {message}")

class ScreenNotification(NotificationService):
    """Layanan notifikasi langsung ke Layar LCD Mesin (Ekstensi OCP 2)."""
    def send_notification(self, message: str) -> None:
        print(f"[Notifikasi LAYAR LCD]: {message}")


# ==========================================
# BAGIAN 4: Hierarki Pewarisan 3 Level
# ==========================================

class Ingredient(ABC):
    """Level 1: Representasi abstrak dari bahan baku dasar."""
    def __init__(self, name: str, unit: str, **kwargs: Any) -> None:
        super().__init__(**kwargs)
        self._name: str = name
        self._unit: str = unit

    @property
    def name(self) -> str:
        return self._name

class LiquidIngredient(Ingredient):
    """Level 2: Kategori bahan baku berbentuk cair."""
    def __init__(self, name: str, unit: str, temperature: float, **kwargs: Any) -> None:
        super().__init__(name=name, unit=unit, **kwargs)
        self._temperature: float = temperature

class MilkIngredient(LiquidIngredient, CleanableMixin, LoggingMixin):
    """Level 3: Bahan spesifik susu yang memanfaatkan Multiple Inheritance & Mixins.
    Memiliki verifikasi MRO yang kompleks.
    """
    def __init__(self, name: str, unit: str, temperature: float, fat_content: float) -> None:
        # Menggunakan super().__init__ dengan aman untuk multiple inheritance
        super().__init__(name=name, unit=unit, temperature=temperature)
        self._fat_content: float = fat_content
        self.log_action(f"Bahan {self.name} (Susu) berhasil diinisialisasi.")


# ==========================================
# BAGIAN 5: Komponen Pendukung & Dunder Methods
# ==========================================

@total_ordering
class CoffeeBean:
    """Kelas representasi biji kopi dengan operator overloading (Aritmatika & Komparasi)."""
    def __init__(self, variant: str, weight_gram: int) -> None:
        self._variant: str = variant
        self._weight_gram: int = weight_gram

    @property
    def weight(self) -> int:
        return self._weight_gram

    # Operator Overloading: Komparasi (total_ordering)
    def __eq__(self, other: Any) -> bool:
        if not isinstance(other, CoffeeBean):
            return NotImplemented
        return self._weight_gram == other._weight_gram

    def __lt__(self, other: Any) -> bool:
        if not isinstance(other, CoffeeBean):
            return NotImplemented
        return self._weight_gram < other._weight_gram

    # Operator Overloading: Aritmatika (+)
    def __add__(self, other: Any) -> 'CoffeeBean':
        if not isinstance(other, CoffeeBean):
            raise TypeError("Hanya bisa menambahkan dengan sesama objek CoffeeBean")
        return CoffeeBean(self._variant, self._weight_gram + other._weight_gram)

    # __hash__ diimplementasikan karena __eq__ didefinisikan
    def __hash__(self) -> int:
        return hash((self._variant, self._weight_gram))


class OrderHistory:
    """Kelas Koleksi (DaftarXxx) untuk menyimpan riwayat pesanan (Relasi Komposisi).
    Mengimplementasikan dunder methods untuk koleksi, formatting, dan iterasi.
    """
    def __init__(self) -> None:
        self._orders: List[Dict[str, Any]] = []
# ini create ( crud )
    def add_order(self, coffee_name: str, price: int) -> None:
        self._orders.append({"item": coffee_name, "price": price})

    # Dunder methods untuk tipe koleksi
    def __len__(self) -> int:
        return len(self._orders)
# ini read ( crud )
    def __getitem__(self, index: int) -> Dict[str, Any]:
        return self._orders[index]

    def __iter__(self):
        return iter(self._orders)

    def __contains__(self, item: str) -> bool:
        return any(order["item"].lower() == item.lower() for order in self._orders)
# ini update ( crud )
    def update_order(self, index, coffee_name, price):
        self._orders[index] = {"item": coffee_name, "price": price}

# ini delete ( crud )
    def delete_order(self, index):
        del self._orders[index]

    # Dunder format dengan minimal 3 spesifikasi format berbeda
    def __format__(self, format_spec: str) -> str:
        if format_spec == "summary":
            return f"Total Pesanan: {len(self._orders)} cangkir."
        elif format_spec == "revenue":
            total = sum(order["price"] for order in self._orders)
            return f"Total Pendapatan: Rp{total}"
        elif format_spec == "detailed":
            return str(self._orders)
        return f"RiwayatPesanan({len(self._orders)} item)"


# ==========================================
# BAGIAN 6: State Machine untuk Objek Utama
# ==========================================

class MachineState(Enum):
    OFF = 1
    READY = 2
    BREWING = 3
    DISPENSING = 4
    MAINTENANCE = 5


# ==========================================
# BAGIAN 7: Kelas Utama (Orchestrator / Facade)
# ==========================================

class CoffeeMachine(LoggingMixin):
    """Kelas Utama sebagai Orchestrator sistem mesin kopi otomatis.
    Memiliki State Machine 5 state, Relasi Komposisi, Agregasi, dan Enkapsulasi Ketat.
    """
    def __init__(self, notifier: NotificationService) -> None:
        # Enkapsulasi: Atribut private/protected tidak boleh diubah langsung
        self.__state: MachineState = MachineState.OFF
        self._water_ml: int = 1000
        self._bean_storage: CoffeeBean = CoffeeBean("Arabica", 500)  # Relasi Komposisi
        
        # Relasi Agregasi (komponen luar disuntikkan/independent)
        self._notifier: NotificationService = notifier
        
        # Relasi Komposisi dengan kelas koleksi Riwayat Pesanan
        self._history: OrderHistory = OrderHistory()

    # Properti Berkomputasi menggunakan @property (Tanpa business logic di dalamnya)
    @property
    def current_state_name(self) -> str:
        return self.__state.name

    @property
    def is_water_low(self) -> bool:
        return self._water_ml < 200

    # --- Implementasi Alur State Machine ---
    def power_on(self) -> None:
        if self.__state != MachineState.OFF:
            raise MachineStateError("Mesin sudah menyala!")
        self.__state = MachineState.READY
        self.log_action("Mesin dinyalakan. Status: READY.")
        self._notifier.send_notification("Mesin siap digunakan.")

    def start_brew(self, coffee_name: str, water_needed: int, bean_needed: int, cost: int) -> None:
        if self.__state != MachineState.READY:
            raise MachineStateError("Mesin tidak dalam kondisi READY untuk membuat kopi.")
        
        # Validasi Kecukupan Bahan Baku
        if self._water_ml < water_needed:
            self.__state = MachineState.MAINTENANCE
            self._notifier.send_notification("PERINGATAN: Air habis! Masuk ke mode MAINTENANCE.")
            raise ResourceInsufficientError("Air tidak cukup!")
            
        if self._bean_storage.weight < bean_needed:
            self.__state = MachineState.MAINTENANCE
            self._notifier.send_notification("PERINGATAN: Biji kopi habis! Masuk ke mode MAINTENANCE.")
            raise ResourceInsufficientError("Biji kopi tidak cukup!")

        # Transisi State: READY -> BREWING
        self.__state = MachineState.BREWING
        self.log_action(f"Memproses pembuatan {coffee_name}...")

        # Simulasi Pengurangan Bahan baku
        self._water_ml -= water_needed
        # Menggunakan pengurangan manual karena operator __add__ mengembalikan objek baru
        self._bean_storage = CoffeeBean("Arabica", self._bean_storage.weight - bean_needed)

        # Transisi State: BREWING -> DISPENSING
        self.__state = MachineState.DISPENSING
        self.log_action(f"Menuangkan {coffee_name} ke cangkir...")

        # Catat ke Riwayat Pesanan (Komposisi)
        self._history.add_order(coffee_name, cost)

        # Kembali ke State: READY
        self.__state = MachineState.READY
        self.log_action(f"{coffee_name} Selesai disajikan!")
        self._notifier.send_notification(f"Silakan nikmati {coffee_name} Anda!")

    def refill_resources(self, water_ml: int, bean_amount: CoffeeBean) -> None:
        """Mengisi ulang bahan baku dan menyetel kembali status mesin."""
        self._water_ml += water_ml
        self._bean_storage = self._bean_storage + bean_amount  # Menggunakan Operator Overloading __add__
        self.__state = MachineState.READY
        self.log_action("Bahan baku berhasil diisi ulang. Status kembali READY.")

    def show_report(self) -> None:
        """Menampilkan laporan performa menggunakan beragam format spesifikasi dunder."""
        print("\n=== LAPORAN PERFORMA MESIN KOPI ===")
        print(format(self._history, "summary"))
        print(format(self._history, "revenue"))
        print(f"Sisa Air: {self._water_ml} ml")
        print(f"Sisa Biji Kopi: {self._bean_storage.weight} gram")
        print("===================================\n")


# ==========================================
# Skenario Demonstrasi Alur Kerja Utama (End-to-End)
# ==========================================
if __name__ == "__main__":
    print("=== SIMULASI MESIN KOPI OTOMATIS BERBASIS OOP ===\n")

    # =====================================================
    # 1. POLYMORPHISM & AGGREGATION
    # =====================================================
    print("=== INISIALISASI SISTEM ===")

    screen_notifier = ScreenNotification()
    wa_notifier = WhatsAppNotification()

    mesin_kopi = CoffeeMachine(notifier=screen_notifier)

    print("Mesin kopi berhasil dibuat\n")

    # =====================================================
    # 2. MULTIPLE INHERITANCE & MRO
    # =====================================================
    print("=== DEMO MULTIPLE INHERITANCE & MRO ===")

    print("MRO MilkIngredient:")
    print(MilkIngredient.__mro__)
    print()

    susu_fresh = MilkIngredient(
        name="Susu Ultra",
        unit="ml",
        temperature=4.0,
        fat_content=3.5
    )

    susu_fresh.perform_cleaning()

    print(
        f"Apakah objek susu merupakan Ingredient? "
        f"{isinstance(susu_fresh, Ingredient)}"
    )

    print(
        f"Apakah objek susu merupakan LiquidIngredient? "
        f"{isinstance(susu_fresh, LiquidIngredient)}"
    )

    print()

    # =====================================================
    # 3. STATE MACHINE
    # =====================================================
    print("=== MENYALAKAN MESIN ===")

    mesin_kopi.power_on()

    print(f"State saat ini : {mesin_kopi.current_state_name}")
    print()

    # =====================================================
    # 4. DEMO PEMBUATAN KOPI
    # =====================================================
    print("=== MEMPROSES PESANAN ===")

    mesin_kopi.start_brew(
        coffee_name="Espresso",
        water_needed=100,
        bean_needed=20,
        cost=25000
    )

    print()

    # =====================================================
    # 5. POLYMORPHISM
    # =====================================================
    print("=== GANTI NOTIFIKASI KE WHATSAPP ===")

    mesin_kopi._notifier = wa_notifier

    mesin_kopi.start_brew(
        coffee_name="Cappuccino",
        water_needed=250,
        bean_needed=25,
        cost=35000
    )

    print()

    # =====================================================
    # 6. OPERATOR OVERLOADING
    # =====================================================
    print("=== DEMO OPERATOR OVERLOADING ===")

    stok_tambahan = CoffeeBean("Arabica", 100)

    print(
        f"Apakah stok baru ({stok_tambahan.weight}g) "
        f"lebih kecil dari stok mesin?"
    )

    print(stok_tambahan < mesin_kopi._bean_storage)

    hasil_gabungan = mesin_kopi._bean_storage + stok_tambahan

    print(
        f"Total stok setelah digabung : "
        f"{hasil_gabungan.weight} gram"
    )

    print()

    # =====================================================
    # 7. DUNDER COLLECTION
    # =====================================================
    print("=== DEMO DUNDER METHOD COLLECTION ===")

    print(f"Jumlah pesanan : {len(mesin_kopi._history)}")

    print("\nPesanan pertama:")
    print(mesin_kopi._history[0])

    print("\nCek contains:")
    print("Espresso" in mesin_kopi._history)

    print("\nIterasi history:")

    for order in mesin_kopi._history:
        print(order)

    print()

    # =====================================================
    # 8. CRUD
    # =====================================================
    print("=== DEMO CRUD ORDER HISTORY ===")

    print("\nCREATE")
    mesin_kopi._history.add_order("Latte", 30000)

    for order in mesin_kopi._history:
        print(order)

    print("\nUPDATE")

    mesin_kopi._history.update_order(
        0,
        "Espresso Double",
        28000
    )

    print(mesin_kopi._history[0])

    print("\nDELETE")

    mesin_kopi._history.delete_order(
        len(mesin_kopi._history) - 1
    )

    for order in mesin_kopi._history:
        print(order)

    print()

    # =====================================================
    # 9. DUNDER FORMAT
    # =====================================================
    print("=== DEMO DUNDER FORMAT ===")

    print(format(mesin_kopi._history, "summary"))
    print(format(mesin_kopi._history, "revenue"))
    print(format(mesin_kopi._history, "detailed"))

    print()

    # =====================================================
    # 10. DEMO STATE ERROR
    # =====================================================
    print("=== DEMO MACHINE STATE ERROR ===")

    try:
        mesin_kopi.power_on()

    except MachineStateError as e:
        print(f"Error berhasil ditangkap : {e}")

    print()

    # =====================================================
    # 11. DEMO RESOURCE ERROR
    # =====================================================
    print("=== DEMO RESOURCE INSUFFICIENT ERROR ===")

    try:
        mesin_kopi.start_brew(
            coffee_name="Kopi Ember Premium",
            water_needed=5000,
            bean_needed=500,
            cost=60000
        )

    except ResourceInsufficientError as e:
        print(f"Error berhasil ditangkap : {e}")
        print(f"State mesin : {mesin_kopi.current_state_name}")

    print()

    # =====================================================
    # 12. RECOVERY
    # =====================================================
    print("=== RECOVERY & REFILL ===")

    mesin_kopi.refill_resources(
        water_ml=1000,
        bean_amount=CoffeeBean("Arabica", 300)
    )

    print(
        f"State setelah refill : "
        f"{mesin_kopi.current_state_name}"
    )

    print()

    # =====================================================
    # 13. REPORT
    # =====================================================
    print("=== LAPORAN AKHIR ===")

    mesin_kopi.show_report()

    print("=== DEMO SELESAI ===")