from app.models import VehicleListing
from app.repositories import VehicleRepository
from app.analysis import calculate_vehicle_age, calculate_average_annual_mileage, assess_annual_mileage
from app.maintenance import estimate_annual_maintenance_cost
from app.fuel import estimate_annual_fuel_cost
from app.ownership import calculate_annual_ownership_cost
from app.insurance import estimate_annual_insurance_cost
from datetime import date

'''Coordinate vehicle listing operations and business rules'''

class VehicleService:
    def __init__(self, repository: VehicleRepository) -> None:
        '''Constructor utilizing dependency injection'''
        self.repo = repository

    @staticmethod
    def _validate_vehicle(vehicle: VehicleListing) -> None:
        '''Validate vehicle listing data.'''
        if not vehicle.make.strip():
            raise ValueError('Vehicle make cannot be empty.')
        if not vehicle.model.strip():
            raise ValueError('Vehicle model cannot be empty.')
        if vehicle.year < 1886 or vehicle.year > date.today().year + 1:
            raise ValueError('Vehicle year is invalid.')
        if vehicle.mileage < 0:
            raise ValueError('Mileage cannot be negative.')
        if vehicle.asking_price < 0:
            raise ValueError('Asking price cannot be negative.')
        
    def add_vehicle_listing(self, vehicle: VehicleListing) -> int:
        '''Save a vehicle listing and return its ID.'''
        self._validate_vehicle(vehicle)
        return self.repo.add(vehicle)

    def get_all_vehicle_listings(self) -> list[VehicleListing]:
        '''Return all saved vehicle listings.'''
        return self.repo.get_all()

    def get_vehicle_listing_by_id(self, vehicle_id: int) -> VehicleListing | None:
        '''Return a specific listing, if it exists.'''
        return self.repo.get_vehicle_by_id(vehicle_id)

    def update_vehicle_listing(self, listing_id: int, vehicle: VehicleListing) -> bool:
        '''Update an existing listing.'''
        self._validate_vehicle(vehicle)
        return self.repo.update(listing_id, vehicle)

    def delete_vehicle_listing(self, listing_id: int) -> bool:
        '''Delete an existing listing.'''
        return self.repo.delete(listing_id)

    def analyze_vehicle_listing(self, listing_id: int, current_year: int | None = None) -> dict[str, int | float| str | None] | None:
        '''Analyze a vehicle listing using its age and mileage.'''
        vehicle = self.get_vehicle_listing_by_id(listing_id)

        if vehicle is None:
            return None

        if current_year is None:
            current_year = date.today().year

        vehicle_age = calculate_vehicle_age(vehicle, current_year)
        average_annual_mileage = calculate_average_annual_mileage(vehicle, current_year)
        mileage_assessment = assess_annual_mileage(average_annual_mileage)

        return {
            'vehicle_age': vehicle_age,
            'average_annual_mileage': average_annual_mileage,
            'mileage_assessment': mileage_assessment,
        }

    def estimate_annual_maintenance(self, listing_id: int, current_year: int | None = None) -> dict[str, float | int] | None:
        '''Estimate annual maintenance costs for a vehicle listing.'''
        analysis = self.analyze_vehicle_listing(listing_id, current_year)

        if analysis is None:
            return None

        average_annual_mileage = analysis['average_annual_mileage']

        if average_annual_mileage is None:
            return None

        estimated_cost = estimate_annual_maintenance_cost(analysis['vehicle_age'], average_annual_mileage)

        return {
            'vehicle_age': analysis['vehicle_age'],
            'average_annual_mileage': average_annual_mileage,
            'estimated_annual_maintenance': estimated_cost,
        } 

    def estimate_annual_fuel_cost(self, listing_id: int, mpg: float, fuel_price: float = 3.0, current_year: int | None = None) -> dict | None:
        '''Estimate annual fuel expenses for a vehicle listing.'''
        analysis = self.analyze_vehicle_listing(listing_id, current_year)

        if analysis is None:
            return None

        annual_mileage = analysis['average_annual_mileage']

        if annual_mileage is None:
            return None

        estimated_annual_fuel = estimate_annual_fuel_cost(annual_mileage, mpg, fuel_price)

        return {
            'vehicle_age': analysis['vehicle_age'],
            'average_annual_mileage': annual_mileage,
            'estimated_annual_fuel': estimated_annual_fuel
        }

    def estimate_annual_ownership_cost(self, listing_id: int, mpg: float, fuel_price: float = 3.0, current_year: int | None = None) -> dict | None:
        '''Estimate annual and monthly vehicle ownership expenses.'''
        maintenance = self.estimate_annual_maintenance(listing_id, current_year)

        if maintenance is None:
            return None

        fuel_cost = self.estimate_annual_fuel_cost(listing_id, mpg, fuel_price, current_year)

        if fuel_cost is None:
            return None

        ownership_cost = calculate_annual_ownership_cost(annual_maintenance = maintenance['estimated_annual_maintenance'], annual_fuel = fuel_cost['estimated_annual_fuel'])

        return {
            'vehicle_age': maintenance['vehicle_age'],
            'average_annual_mileage': maintenance['average_annual_mileage'],
            **ownership_cost,
        }

    def estimate_annual_insurance(self, monthly_premium: float,) -> dict:
        '''Estimate annual vehicle insurance expenses.'''
        annual_insurance = estimate_annual_insurance_cost(monthly_premium)

        return {
            'monthly_insurance': round(monthly_premium, 2),
            'annual_insurance': annual_insurance,
        }