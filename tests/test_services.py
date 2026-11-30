from app import database
from app.database import initialize_database
from app.models import VehicleListing
from app.repositories import VehicleRepository
from app.services import VehicleService
import pytest

def test_add_and_get_vehicle_listing(tmp_path, monkeypatch):
    test_database_path = tmp_path / 'test_motorscope.db'
    monkeypatch.setattr(database, 'DATABASE_PATH', test_database_path)
    initialize_database()

    service = VehicleService(VehicleRepository())

    vehicle = VehicleListing(
        make="Honda",
        model="CR-V",
        year=2012,
        mileage=145000,
        asking_price=6200.00,
    )

    vehicle_id = service.add_vehicle_listing(vehicle)
    vehicles = service.get_all_vehicle_listings()

    assert vehicle_id == 1
    assert len(vehicles) == 1

    result = service.get_vehicle_listing_by_id(vehicle_id)

    assert result is not None
    assert result.id == vehicle_id
    assert result.mileage == 145000
    assert result.asking_price == 6200.00

def test_delete_vehicle(tmp_path, monkeypatch):
    test_database_path = tmp_path / 'test_motorscope.db'
    monkeypatch.setattr(database, 'DATABASE_PATH', test_database_path)
    initialize_database()
    
    service = VehicleService(VehicleRepository())
    
    vehicle=VehicleListing(
        make="Honda",
        model="CR-V",
        year=2012,
        mileage=145000,
        asking_price=6200.00,
    )

    vehicle_id = service.add_vehicle_listing(vehicle)

    assert service.delete_vehicle_listing(vehicle_id) is True
    assert service.get_vehicle_listing_by_id(vehicle_id) is None

def test__add_vehicle_rejects_negative_mileage(tmp_path, monkeypatch):
    test_database_path = tmp_path / 'test_motorscope.db'
    monkeypatch.setattr(database, 'DATABASE_PATH', test_database_path)
    initialize_database()
    
    service = VehicleService(VehicleRepository())

    vehicle = VehicleListing(
        make="Honda",
        model="CR-V",
        year=2015,
        mileage=-100,
        asking_price=12000,
    )

    with pytest.raises(ValueError, match='Mileage cannot be negative.'):
        service.add_vehicle_listing(vehicle)

def test__add_vehicle_empty_make(tmp_path, monkeypatch):
    test_database_path = tmp_path / 'test_motorscope.db'
    monkeypatch.setattr(database, 'DATABASE_PATH', test_database_path)
    initialize_database()
    
    service = VehicleService(VehicleRepository())

    vehicle = VehicleListing(
        make="",
        model="CR-V",
        year=2015,
        mileage=11000,
        asking_price=12000,
    )

    with pytest.raises(ValueError, match='Vehicle make cannot be empty.'):
        service.add_vehicle_listing(vehicle)

def test__add_vehicle_empty_model(tmp_path, monkeypatch):
    test_database_path = tmp_path / 'test_motorscope.db'
    monkeypatch.setattr(database, 'DATABASE_PATH', test_database_path)
    initialize_database()
    
    service = VehicleService(VehicleRepository())

    vehicle = VehicleListing(
        make="Honda",
        model="",
        year=2015,
        mileage=11000,
        asking_price=12000,
    )

    with pytest.raises(ValueError, match='Vehicle model cannot be empty.'):
        service.add_vehicle_listing(vehicle)

def test__add_vehicle_invalid_year(tmp_path, monkeypatch):
    test_database_path = tmp_path / 'test_motorscope.db'
    monkeypatch.setattr(database, 'DATABASE_PATH', test_database_path)
    initialize_database()
    
    service = VehicleService(VehicleRepository())

    vehicle = VehicleListing(
        make="Honda",
        model="CR-V",
        year=1885,
        mileage=11000,
        asking_price=12000,
    )

    with pytest.raises(ValueError, match='Vehicle year is invalid.'):
        service.add_vehicle_listing(vehicle)

def test__add_vehicle_negative_mileage(tmp_path, monkeypatch):
    test_database_path = tmp_path / 'test_motorscope.db'
    monkeypatch.setattr(database, 'DATABASE_PATH', test_database_path)
    initialize_database()
    
    service = VehicleService(VehicleRepository())

    vehicle = VehicleListing(
        make="Honda",
        model="CR-V",
        year=2015,
        mileage=-11000,
        asking_price=12000,
    )

    with pytest.raises(ValueError, match='Mileage cannot be negative.'):
        service.add_vehicle_listing(vehicle)

def test__add_vehicle_negative_asking_price(tmp_path, monkeypatch):
    test_database_path = tmp_path / 'test_motorscope.db'
    monkeypatch.setattr(database, 'DATABASE_PATH', test_database_path)
    initialize_database()
    
    service = VehicleService(VehicleRepository())

    vehicle = VehicleListing(
        make="Honda",
        model="CR-V",
        year=2015,
        mileage=11000,
        asking_price=-12000,
    )

    with pytest.raises(ValueError, match='Asking price cannot be negative.'):
        service.add_vehicle_listing(vehicle)

def test__update_vehicle_invalid_data(tmp_path, monkeypatch):
    test_database_path = tmp_path / 'test_motorscope.db'
    monkeypatch.setattr(database, 'DATABASE_PATH', test_database_path)
    initialize_database()
    
    service = VehicleService(VehicleRepository())

    existing = VehicleListing(
        make="Honda",
        model="CR-V",
        year=2015,
        mileage=11000,
        asking_price=12000,
    )

    existing_id = service.add_vehicle_listing(existing)

    updated = VehicleListing(
            make="Honda",
            model="CR-V",
            year=2015,
            mileage=11000,
            asking_price=-12000,
            id=existing_id,
        )

    with pytest.raises(ValueError, match='Asking price cannot be negative.'):
        service.update_vehicle_listing(existing_id, updated)

def test__invalid_data_never_reaches_repo(tmp_path, monkeypatch):
    test_database_path = tmp_path / 'test_motorscope.db'
    monkeypatch.setattr(database, 'DATABASE_PATH', test_database_path)
    initialize_database()
    
    service = VehicleService(VehicleRepository())

    invalid_vehicle = VehicleListing(
        make="Honda",
        model="CR-V",
        year=2015,
        mileage=11000,
        asking_price=-12000,
    )

    with pytest.raises(ValueError, match='Asking price cannot be negative.'):
            service.add_vehicle_listing(invalid_vehicle)
    
    assert len(service.get_all_vehicle_listings()) == 0
    assert service.get_vehicle_listing_by_id(1) is None

def test_analyze_existing_vehicle_listing(tmp_path, monkeypatch):
    test_database_path = tmp_path / 'test_motorscope.db'
    monkeypatch.setattr(database, 'DATABASE_PATH', test_database_path)
    initialize_database()

    service = VehicleService(VehicleRepository())

    vehicle = VehicleListing(
        make="Honda",
        model="CR-V",
        year=2012,
        mileage=145000,
        asking_price=6200.00,
    )

    vehicle_id = service.add_vehicle_listing(vehicle)

    analyzed_vehicle = service.analyze_vehicle_listing(vehicle_id, 2026)

    assert analyzed_vehicle is not None
    assert analyzed_vehicle['vehicle_age'] == 14
    assert analyzed_vehicle['average_annual_mileage'] == 10_357.14
    assert analyzed_vehicle['mileage_assessment'] == 'Around average.'

def test_analyze_vehicle_listing_returns_none_id_not_exist(tmp_path, monkeypatch):
    test_database_path = tmp_path / 'test_motorscope.db'
    monkeypatch.setattr(database, 'DATABASE_PATH', test_database_path)
    initialize_database()

    service = VehicleService(VehicleRepository())

    analyzed_vehicle = service.analyze_vehicle_listing(99)

    assert analyzed_vehicle is None

def test_analyze_vehicle_listing_model_year_is_current_year(tmp_path, monkeypatch):
    test_database_path = tmp_path / 'test_motorscope.db'
    monkeypatch.setattr(database, 'DATABASE_PATH', test_database_path)
    initialize_database()
    
    service = VehicleService(VehicleRepository())

    vehicle = VehicleListing(
        make="Honda",
        model="CR-V",
        year=2026,
        mileage=145000,
        asking_price=26_000.00,
    )
    
    vehicle_id = service.add_vehicle_listing(vehicle)
    
    analyzed_vehicle = service.analyze_vehicle_listing(vehicle_id, 2026)

    assert analyzed_vehicle is not None
    assert analyzed_vehicle['vehicle_age'] == 0
    assert  analyzed_vehicle['average_annual_mileage'] is None
    assert analyzed_vehicle['mileage_assessment'] == 'Insufficient vehicle age for assessment.'


def test_analyze_vehicle_listing_assess_annual_mileage(tmp_path, monkeypatch):
    test_database_path = tmp_path / 'test_motorscope.db'
    monkeypatch.setattr(database, 'DATABASE_PATH', test_database_path)
    initialize_database()
    
    service = VehicleService(VehicleRepository())
    
    vehicle = VehicleListing(
        make="Honda",
        model="CR-V",
        year=2012,
        mileage=315_000,
        asking_price=6200.00,
    )
    
    vehicle_id = service.add_vehicle_listing(vehicle)
    
    analyzed_vehicle = service.analyze_vehicle_listing(vehicle_id, 2026)

    assert analyzed_vehicle['mileage_assessment'] == 'Above average.'

def test_estimate_annual_vehicle_maintenance(tmp_path, monkeypatch):
    test_database_path = tmp_path / 'test_motorscope.db'
    monkeypatch.setattr(database, 'DATABASE_PATH', test_database_path)
    initialize_database()
    
    service = VehicleService(VehicleRepository())
    
    vehicle = VehicleListing(
        make="Honda",
        model="CR-V",
        year=2012,
        mileage=315_000,
        asking_price=6200.00,
    )

    vehicle_id = service.add_vehicle_listing(vehicle)

    estimate = service.estimate_annual_maintenance(vehicle_id, 2026)

    assert estimate is not None
    assert estimate['vehicle_age'] == 14
    assert estimate['average_annual_mileage'] == 22_500
    assert estimate['estimated_annual_maintenance'] == 1575 # 600 + 450 + 525  

def test_estimate_annual_vehicle_maintenance_nonexisting_id(tmp_path, monkeypatch):
    test_database_path = tmp_path / 'test_motorscope.db'
    monkeypatch.setattr(database, 'DATABASE_PATH', test_database_path)
    initialize_database()
    
    service = VehicleService(VehicleRepository())

    estimate = service.estimate_annual_maintenance(999, 2026)

    assert estimate is None

def test_estimate_annual_vehicle_maintenance_insufficient_mileage(tmp_path, monkeypatch):
    test_database_path = tmp_path / 'test_motorscope.db'
    monkeypatch.setattr(database, 'DATABASE_PATH', test_database_path)
    initialize_database()
    
    service = VehicleService(VehicleRepository())

    vehicle = VehicleListing(
        make="Honda",
        model="CR-V",
        year=2026,
        mileage=10_000,
        asking_price=2600.00,
    )
    
    vehicle_id = service.add_vehicle_listing(vehicle)
    
    estimate = service.estimate_annual_maintenance(vehicle_id, 2026)

    assert estimate is None

def test_estimate_annual_vehicle_maintenance_older_higher_mileage(tmp_path, monkeypatch):
    test_database_path = tmp_path / 'test_motorscope.db'
    monkeypatch.setattr(database, 'DATABASE_PATH', test_database_path)
    initialize_database()
    
    service = VehicleService(VehicleRepository())
    
    vehicle = VehicleListing(
        make="Honda",
        model="CR-V",
        year=2010,
        mileage=415_000,
        asking_price=6200.00,
    )

    vehicle_id = service.add_vehicle_listing(vehicle)

    estimate = service.estimate_annual_maintenance(vehicle_id, 2026)

    assert estimate is not None
    assert estimate['vehicle_age'] == 16
    assert estimate['average_annual_mileage'] == 25_937.5
    assert estimate['estimated_annual_maintenance'] == 1846.88 # 600 + 550 + 696.88  

def test_estimate_annual_fuel_cost(tmp_path, monkeypatch):
    test_database_path = tmp_path / 'test_motorscope.db'
    monkeypatch.setattr(database, 'DATABASE_PATH', test_database_path)
    initialize_database()
    
    service = VehicleService(VehicleRepository())

    vehicle = VehicleListing(
        make="Honda",
        model="CR-V",
        year=2012,
        mileage=315_000,
        asking_price=6200.00,
    )
    
    vehicle_id = service.add_vehicle_listing(vehicle)

    estimate = service.estimate_annual_fuel_cost(vehicle_id, mpg = 28, fuel_price = 3.0, current_year = 2026)

    assert estimate is not None
    assert estimate['estimated_annual_fuel'] == 2410.71


def test_estimate_annual_fuel_cost_non_existing_id(tmp_path, monkeypatch):
    test_database_path = tmp_path / 'test_motorscope.db'
    monkeypatch.setattr(database, 'DATABASE_PATH', test_database_path)
    initialize_database()
    
    service = VehicleService(VehicleRepository())

    estimate = service.estimate_annual_fuel_cost(listing_id = 99, mpg = 28)

    assert estimate is None

def test_estimate_annual_fuel_cost_insufficient_age(tmp_path, monkeypatch):
    test_database_path = tmp_path / 'test_motorscope.db'
    monkeypatch.setattr(database, 'DATABASE_PATH', test_database_path)
    initialize_database()
    
    service = VehicleService(VehicleRepository())

    vehicle = VehicleListing(
        make="Honda",
        model="CR-V",
        year=2026,
        mileage=10,
        asking_price=25000.00,
    )
    
    vehicle_id = service.add_vehicle_listing(vehicle)
    
    estimate = service.estimate_annual_fuel_cost(vehicle_id, mpg = 28, fuel_price = 3.0, current_year = 2026)

    assert estimate is None


def test_estimate_annual_fuel_cost_higher_mpg(tmp_path, monkeypatch):
    test_database_path = tmp_path / 'test_motorscope.db'
    monkeypatch.setattr(database, 'DATABASE_PATH', test_database_path)
    initialize_database()
    
    service = VehicleService(VehicleRepository())

    vehicle = VehicleListing(
        make="Honda",
        model="CR-V",
        year=2012,
        mileage=315_000,
        asking_price=6200.00,
    )
    
    vehicle_id = service.add_vehicle_listing(vehicle)
    
    estimate = service.estimate_annual_fuel_cost(vehicle_id, mpg = 32, fuel_price = 3.0, current_year = 2026)

    assert estimate is not None
    assert estimate['estimated_annual_fuel'] == 2109.38 # 22500 / 32 = 703.13 * 3

def test_estimate_annual_fuel_cost_higher_fuel_price(tmp_path, monkeypatch):
    test_database_path = tmp_path / 'test_motorscope.db'
    monkeypatch.setattr(database, 'DATABASE_PATH', test_database_path)
    initialize_database()
    
    service = VehicleService(VehicleRepository())

    vehicle = VehicleListing(
        make="Honda",
        model="CR-V",
        year=2012,
        mileage=315_000,
        asking_price=6200.00,
    )
    
    vehicle_id = service.add_vehicle_listing(vehicle)
    
    estimate = service.estimate_annual_fuel_cost(vehicle_id, mpg = 28, fuel_price = 5.0, current_year = 2026)

    assert estimate is not None
    assert estimate['estimated_annual_fuel'] == 4017.86 # 22500 / 28 = 703.13 * 5

def test_estimate_annual_fuel_cost_invalid_mpg(tmp_path, monkeypatch):
    test_database_path = tmp_path / 'test_motorscope.db'
    monkeypatch.setattr(database, 'DATABASE_PATH', test_database_path)
    initialize_database()
    
    service = VehicleService(VehicleRepository())

    vehicle = VehicleListing(
        make="Honda",
        model="CR-V",
        year=2012,
        mileage=315_000,
        asking_price=6200.00,
    )
    
    vehicle_id = service.add_vehicle_listing(vehicle)

    with pytest.raises(ValueError, match = 'MPG must be greater than zero.'):
        service.estimate_annual_fuel_cost(
            vehicle_id, mpg = 0, fuel_price = 5.0, current_year = 2026
        )

def test_estimate_annual_ownership_cost(tmp_path, monkeypatch):
    test_database_path = tmp_path / "test_motorscope.db"
    monkeypatch.setattr(database, "DATABASE_PATH", test_database_path)
    initialize_database()

    service = VehicleService(VehicleRepository())

    vehicle = VehicleListing(
        make="Honda",
        model="CR-V",
        year=2012,
        mileage=315_000,
        asking_price=6200.00,
    )

    vehicle_id = service.add_vehicle_listing(vehicle)

    estimate = service.estimate_annual_ownership_cost(
        vehicle_id,
        mpg=28,
        fuel_price=3.00,
        current_year=2026,
    )

    assert estimate is not None
    assert estimate["vehicle_age"] == 14
    assert estimate["average_annual_mileage"] == 22500
    assert estimate["annual_maintenance"] == 1575.00
    assert estimate["annual_fuel"] == 2410.71
    assert estimate["total_annual_cost"] == 3985.71
    assert estimate["average_monthly_cost"] == 332.14


def test_estimate_annual_ownership_cost_non_existent_listing(tmp_path, monkeypatch):
    test_database_path = tmp_path / "test_motorscope.db"
    monkeypatch.setattr(database, "DATABASE_PATH", test_database_path)
    initialize_database()

    service = VehicleService(VehicleRepository())

    estimate = service.estimate_annual_ownership_cost(
        999,
        mpg=28,
        fuel_price=3.00,
        current_year=2026,
    )

    assert estimate is None


def test_estimate_annual_ownership_cost_insufficient_age(tmp_path, monkeypatch):
    test_database_path = tmp_path / "test_motorscope.db"
    monkeypatch.setattr(database, "DATABASE_PATH", test_database_path)
    initialize_database()

    service = VehicleService(VehicleRepository())

    vehicle = VehicleListing(
        make="Honda",
        model="CR-V",
        year=2026,
        mileage=1000,
        asking_price=26_000.00,
    )

    vehicle_id = service.add_vehicle_listing(vehicle)

    estimate = service.estimate_annual_ownership_cost(
        vehicle_id,
        mpg=28,
        fuel_price=3.00,
        current_year=2026,
    )

    assert estimate is None

def test_estimate_annual_ownership_cost_zero_mpg(tmp_path, monkeypatch):
    '''tesing how errors propagate through multiple layers of the app
    since the value error would come from the annual_fuel_cost()'''
    test_database_path = tmp_path / "test_motorscope.db"
    monkeypatch.setattr(database, "DATABASE_PATH", test_database_path)
    initialize_database()

    service = VehicleService(VehicleRepository())

    vehicle = VehicleListing(
        make="Honda",
        model="CR-V",
        year=2016,
        mileage=1000,
        asking_price=16_000.00,
    )

    vehicle_id = service.add_vehicle_listing(vehicle)

    with pytest.raises(ValueError, match = 'MPG must be greater than zero.'):
        service.estimate_annual_ownership_cost(
        vehicle_id,
        mpg=0,
        fuel_price=3.00,
        current_year=2026,
    )

def test_estimate_annual_insurance():
    service = VehicleService(VehicleRepository())

    estimate = service.estimate_annual_insurance(150)

    assert estimate['monthly_insurance'] == 150
    assert estimate['annual_insurance'] == 1800


def test_estimate_annual_insurance_high_premium():
    service = VehicleService(VehicleRepository())

    estimate = service.estimate_annual_insurance(225)

    assert estimate['monthly_insurance'] == 225
    assert estimate['annual_insurance'] == 2700

def test_estimate_annual_insurance_zero_premium():
    service = VehicleService(VehicleRepository())

    estimate = service.estimate_annual_insurance(0)

    assert estimate['monthly_insurance'] == 0
    assert estimate['annual_insurance'] == 0

def test_estimate_annual_insurance_negative_premium():
    service = VehicleService(VehicleRepository())

    with pytest.raises(ValueError, match = 'Monthly insurance premium cannot be negative.'):
        service.estimate_annual_insurance(-150)

    