import pytest
from coffee_machine_system import (
    CoffeeMachine, ScreenNotification, WhatsAppNotification, 
    CoffeeBean, OrderHistory, MilkIngredient, 
    MachineStateError, ResourceInsufficientError, LiquidIngredient
)

# ==========================================
# 1. UNIT TEST: FONDASI & EXCEPTION
# ==========================================
def test_machine_initial_state():
    mesin = CoffeeMachine(ScreenNotification())
    assert mesin.current_state_name == "OFF"

def test_power_on_changes_state_to_ready():
    mesin = CoffeeMachine(ScreenNotification())
    mesin.power_on()
    assert mesin.current_state_name == "READY"

def test_double_power_on_raises_error():
    mesin = CoffeeMachine(ScreenNotification())
    mesin.power_on()
    with pytest.raises(MachineStateError):
        mesin.power_on()

def test_brew_without_power_on_raises_error():
    mesin = CoffeeMachine(ScreenNotification())
    with pytest.raises(MachineStateError):
        mesin.start_brew("Espresso", 100, 20, 25000)

def test_water_insufficient_raises_error():
    mesin = CoffeeMachine(ScreenNotification())
    mesin.power_on()
    with pytest.raises(ResourceInsufficientError):
        mesin.start_brew("Kopi Ember", 2000, 10, 15000)

def test_bean_insufficient_raises_error():
    mesin = CoffeeMachine(ScreenNotification())
    mesin.power_on()
    with pytest.raises(ResourceInsufficientError):
        mesin.start_brew("Kopi Pekat", 50, 600, 15000)


# ==========================================
# 2. UNIT TEST: ENKAPSULASI & ABC
# ==========================================
def test_property_is_water_low_false():
    mesin = CoffeeMachine(ScreenNotification())
    assert mesin.is_water_low is False

def test_property_is_water_low_true():
    mesin = CoffeeMachine(ScreenNotification())
    mesin.power_on()
    # Mengurangi air agar di bawah 200 ml (Kapasitas awal 1000ml - 850ml = 150ml)
    mesin.start_brew("Espresso Jumbo", 850, 10, 30000)
    assert mesin.is_water_low is True

def test_abstract_base_class_instantiation():
    from coffee_machine_system import NotificationService
    with pytest.raises(TypeError):
        NotificationService()

def test_screen_notification_output(capsys):
    notifier = ScreenNotification()
    notifier.send_notification("Halo")
    captured = capsys.readouterr()
    assert "[Notifikasi LAYAR LCD]: Halo" in captured.out

def test_whatsapp_notification_output(capsys):
    notifier = WhatsAppNotification()
    notifier.send_notification("Halo")
    captured = capsys.readouterr()
    assert "[Notifikasi WA]: Halo" in captured.out


# ==========================================
# 3. UNIT TEST: PEWARISAN & MIXIN
# ==========================================
def test_milk_ingredient_inheritance():
    from coffee_machine_system import Ingredient
    susu = MilkIngredient("Susu Sapi", "ml", 4.0, 3.5)
    assert isinstance(susu, LiquidIngredient)
    assert isinstance(susu, Ingredient)

def test_milk_ingredient_mro():
    from coffee_machine_system import Ingredient
    mro_list = MilkIngredient.__mro__
    assert MilkIngredient in mro_list
    assert LiquidIngredient in mro_list
    assert Ingredient in mro_list

def test_cleanable_mixin_functionality(capsys):
    susu = MilkIngredient("Susu Sapi", "ml", 4.0, 3.5)
    susu.perform_cleaning()
    captured = capsys.readouterr()
    assert "Komponen berhasil dibersihkan." in captured.out
    assert susu._is_clean is True

def test_logging_mixin_functionality(capsys):
    susu = MilkIngredient("Susu Sapi", "ml", 4.0, 3.5)
    susu.log_action("Test Log")
    captured = capsys.readouterr()
    assert "[LOG - MilkIngredient]: Test Log" in captured.out

def test_ingredient_properties():
    susu = MilkIngredient("Susu Cokelat", "ml", 4.0, 3.5)
    assert susu.name == "Susu Cokelat"


# ==========================================
# 4. UNIT TEST: OPERATOR OVERLOADING
# ==========================================
def test_coffee_bean_equality():
    biji1 = CoffeeBean("Arabica", 100)
    biji2 = CoffeeBean("Robusta", 100)
    assert biji1 == biji2
    assert biji1 != "Bukan Objek CoffeeBean"

def test_coffee_bean_less_than():
    biji1 = CoffeeBean("Arabica", 50)
    biji2 = CoffeeBean("Robusta", 100)
    
    # 1. Pengujian perbandingan normal (Ini sukses)
    assert biji1 < biji2
    
    # 2. Pengujian perbandingan ilegal (Memastikan sistem melempar TypeError dengan benar)
    with pytest.raises(TypeError):
        _ = biji1 < "Bukan Objek CoffeeBean"

def test_coffee_bean_greater_than():
    biji1 = CoffeeBean("Arabica", 150)
    biji2 = CoffeeBean("Robusta", 100)
    assert biji1 > biji2

def test_coffee_bean_less_than_or_equal():
    biji1 = CoffeeBean("Arabica", 100)
    biji2 = CoffeeBean("Robusta", 100)
    assert biji1 <= biji2

def test_coffee_bean_addition():
    biji1 = CoffeeBean("Arabica", 100)
    biji2 = CoffeeBean("Arabica", 200)
    hasil = biji1 + biji2
    assert hasil.weight == 300
    with pytest.raises(TypeError):
        biji1 + 50

def test_coffee_bean_hash():
    biji = CoffeeBean("Arabica", 100)
    assert isinstance(hash(biji), int)


# ==========================================
# 5. UNIT TEST: DUNDER KOLEKSI, CRUD & FORMAT
# ==========================================
def test_order_history_crud_dan_koleksi():
    riwayat = OrderHistory()
    
    # 1. Test Create
    assert len(riwayat) == 0
    riwayat.add_order("Espresso", 25000)
    assert len(riwayat) == 1
    
    # 2. Test Read (__getitem__ & __contains__)
    assert riwayat[0]["item"] == "Espresso"
    assert riwayat[0]["price"] == 25000
    assert "Espresso" in riwayat
    assert "Capuccino" not in riwayat

    # 3. Test Update
    riwayat.update_order(0, "Espresso Machiato", 28000)
    assert riwayat[0]["item"] == "Espresso Machiato"
    assert riwayat[0]["price"] == 28000

    # 4. Test Delete
    riwayat.delete_order(0)
    assert len(riwayat) == 0

def test_order_history_iteration():
    riwayat = OrderHistory()
    riwayat.add_order("Kopi A", 10000)
    riwayat.add_order("Kopi B", 20000)
    items = [order["item"] for order in riwayat]
    assert items == ["Kopi A", "Kopi B"]

def test_format_specifier_summary():
    riwayat = OrderHistory()
    riwayat.add_order("Espresso", 25000)
    assert format(riwayat, "summary") == "Total Pesanan: 1 cangkir."

def test_format_specifier_revenue():
    riwayat = OrderHistory()
    riwayat.add_order("Espresso", 25000)
    riwayat.add_order("Latte", 35000)
    assert format(riwayat, "revenue") == "Total Pendapatan: Rp60000"

def test_format_specifier_detailed():
    riwayat = OrderHistory()
    riwayat.add_order("Espresso", 25000)
    assert format(riwayat, "detailed") == "[{'item': 'Espresso', 'price': 25000}]"

def test_format_specifier_fallback():
    riwayat = OrderHistory()
    assert "RiwayatPesanan" in format(riwayat, "")


# ==========================================
# 6. INTEGRATION TEST: ALUR SKENARIO
# ==========================================
def test_integration_flow_success_brew():
    mesin = CoffeeMachine(ScreenNotification())
    mesin.power_on()
    mesin.start_brew("Americano", 150, 15, 20000)
    assert len(mesin._history) == 1
    assert mesin.current_state_name == "READY"

def test_integration_flow_out_of_resource_then_refill():
    mesin = CoffeeMachine(ScreenNotification())
    mesin.power_on()
    with pytest.raises(ResourceInsufficientError):
        mesin.start_brew("Kopi Raksasa", 1100, 10, 50000)
    assert mesin.current_state_name == "MAINTENANCE"
    
    # Refill menggunakan objek CoffeeBean yang valid
    mesin.refill_resources(500, CoffeeBean("Arabica", 100))
    assert mesin.current_state_name == "READY"

def test_integration_change_notifier_strategy_on_the_fly():
    mesin = CoffeeMachine(ScreenNotification())
    assert isinstance(mesin._notifier, ScreenNotification)
    mesin._notifier = WhatsAppNotification()
    assert isinstance(mesin._notifier, WhatsAppNotification)

def test_integration_report_generation(capsys):
    mesin = CoffeeMachine(ScreenNotification())
    mesin.power_on()
    mesin.start_brew("Mochacino", 200, 20, 30000)
    mesin.show_report()
    captured = capsys.readouterr()
    assert "Total Pesanan: 1 cangkir." in captured.out
    assert "Total Pendapatan: Rp30000" in captured.out

def test_integration_invalid_state_transition():
    mesin = CoffeeMachine(ScreenNotification())
    with pytest.raises(MachineStateError):
        mesin.start_brew("Espresso", 100, 10, 20000)

def test_integration_refill_from_ready():
    mesin = CoffeeMachine(ScreenNotification())
    mesin.power_on()
    mesin.refill_resources(200, CoffeeBean("Arabica", 50))
    assert mesin._water_ml == 1200