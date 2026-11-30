import pytest

from src.manager import Manager
from src.models import ApartmentEvent, ApartmentSettlement, Parameters


def test_apartment_events_loading_and_report():
    """Testuje wczytywanie zdarzeń z pliku JSON oraz filtrowanie raportu zdarzeń."""
    manager = Manager(Parameters())

    manager.load_additional_data()
    assert isinstance(manager.apartment_events, list)
    for event in manager.apartment_events:
        assert isinstance(event, ApartmentEvent)

    manager.apartment_events = [
        ApartmentEvent(
            date='2025-01-10',
            apartment='apart-polanka',
            description='Leaking tap',
            solved=False,
        ),
        ApartmentEvent(
            date='2025-01-12',
            apartment='apart-polanka',
            description='Replaced light bulb',
            solved=True,
        ),
    ]

    unsolved_events = manager.generate_apartment_events_report('apart-polanka', only_unsolved=True)
    assert len(unsolved_events) == 1
    assert unsolved_events[0].description == 'Leaking tap'

    all_events = manager.generate_apartment_events_report('apart-polanka', only_unsolved=False)
    assert len(all_events) == 2

    with pytest.raises(ValueError):
        manager.generate_apartment_events_report('non-existent-apartment')


def test_manager_validation_edge_cases():
    """Pokrywa nieprzetestowane ścieżki walidacji (błędny miesiąc i nieistniejące mieszkanie)."""
    manager = Manager(Parameters())

    # get_settlement
    with pytest.raises(ValueError):
        manager.get_settlement('apart-polanka', 2025, 13)
    assert manager.get_settlement('non-existent-apartment', 2025, 1) is None

    # create_tenants_settlements
    invalid_month_settlement = ApartmentSettlement(
        key='apart-polanka-2025-13',
        apartment='apart-polanka',
        month=13,
        year=2025,
        total_due_pln=100.0,
    )
    with pytest.raises(ValueError):
        manager.create_tenants_settlements(invalid_month_settlement)

    invalid_apt_settlement = ApartmentSettlement(
        key='non-existent-2025-1',
        apartment='non-existent-apartment',
        month=1,
        year=2025,
        total_due_pln=100.0,
    )
    assert manager.create_tenants_settlements(invalid_apt_settlement) is None

    # get_debtors
    with pytest.raises(ValueError):
        manager.get_debtors('apart-polanka', 2025, 0)

    # has_any_bills
    with pytest.raises(ValueError):
        manager.has_any_bills('apart-polanka', 2025, 13)
    with pytest.raises(ValueError):
        manager.has_any_bills('non-existent-apartment', 2025, 1)