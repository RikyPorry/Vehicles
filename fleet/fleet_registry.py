"""Object-oriented fleet registry for CSV vehicle data."""

import csv


class Vehicle:
    """Represent a vehicle record from the fleet data set."""

    def __init__(self, area, euro_standard, count):
        """Initialize a vehicle record."""
        self.set_area(area)
        self.set_euro_standard(euro_standard)
        self.set_count(count)

    def get_area(self):
        """Return the geographical area."""
        return self._area

    def set_area(self, area):
        """Set the geographical area."""
        self._area = area

    def get_euro_standard(self):
        """Return the Euro emission standard."""
        return self._euro_standard

    def set_euro_standard(self, euro_standard):
        """Set the Euro emission standard."""
        self._euro_standard = euro_standard

    def get_count(self):
        """Return the number of vehicles."""
        return self._count

    def set_count(self, count):
        """Set the number of vehicles."""
        self._count = count


class Moto(Vehicle):
    """Represent a motorcycle record from the fleet data set."""

    def __init__(self, area, euro_standard, count, engine_size):
        """Initialize a motorcycle record."""
        super().__init__(area, euro_standard, count)
        self.set_engine_size(engine_size)

    def get_engine_size(self):
        """Return the engine size category."""
        return self._engine_size

    def set_engine_size(self, engine_size):
        """Set the engine size category."""
        self._engine_size = engine_size

    def __str__(self):
        """Return a readable description of the motorcycle record."""
        return (
            f"Count: {self.get_count()}, Type: Moto, "
            f"Area: {self.get_area()}, "
            f"Engine Size: {self.get_engine_size()}, "
            f"Euro Std: {self.get_euro_standard()}"
        )


class Bus(Vehicle):
    """Represent a bus record from the fleet data set."""

    def __init__(self, area, euro_standard, count, use_type):
        """Initialize a bus record."""
        super().__init__(area, euro_standard, count)
        self.set_use_type(use_type)

    def get_use_type(self):
        """Return the use type category."""
        return self._use_type

    def set_use_type(self, use_type):
        """Set the use type category."""
        self._use_type = use_type

    def __str__(self):
        """Return a readable description of the bus record."""
        return (
            f"Count: {self.get_count()}, Type: Bus, "
            f"Area: {self.get_area()}, "
            f"Use Type: {self.get_use_type()}, "
            f"Euro Std: {self.get_euro_standard()}"
        )


class FleetRegistry:
    """Store and load vehicle records from CSV files."""

    def __init__(self):
        """Initialize an empty vehicle registry."""
        self.vehicles = []

    def add_vehicle(self, vehicle):
        """Add a vehicle record to the registry."""
        self.vehicles.append(vehicle)

    @classmethod
    def load_from_csv(cls, moto_path="moto.csv", bus_path="bus.csv"):
        """Load motorcycle and bus records from CSV files."""
        registry = cls()
        files = [
            (moto_path, "FASCIA", Moto),
            (bus_path, "USO", Bus),
        ]

        for path, category_column, vehicle_class in files:
            with open(path, newline="", encoding="utf-8") as csv_file:
                reader = csv.DictReader(csv_file)

                for row in reader:
                    clean_row = {
                        key.strip(): value.strip()
                        for key, value in row.items()
                        if key is not None and value is not None
                    }

                    area = clean_row["AREA GEOGRAFICA"]
                    category = clean_row[category_column]

                    for column, value in clean_row.items():
                        if not column.startswith("EURO "):
                            continue
                        if value == "":
                            continue

                        euro_standard = column.removeprefix("EURO ").strip()
                        vehicle = vehicle_class(
                            area,
                            euro_standard,
                            int(value),
                            category,
                        )
                        registry.add_vehicle(vehicle)

        return registry

    def get_valid_euros(self, vehicle_type):
        """Return the sorted Euro standards for the selected vehicle type."""
        if vehicle_type == "moto":
            vehicle_class = Moto
        elif vehicle_type == "bus":
            vehicle_class = Bus
        else:
            return []

        valid_euros = set()
        for vehicle in self.vehicles:
            if isinstance(vehicle, vehicle_class):
                valid_euros.add(vehicle.get_euro_standard())

        return sorted(valid_euros)

    def validate_euro(self, vehicle_type, euro_str):
        """Return whether the Euro standard is valid for this vehicle type."""
        return euro_str in self.get_valid_euros(vehicle_type)

    def get_top_vehicle_counts_by_euro_limit(
        self, vehicle_type, top_n, max_euro_standard
    ):
        """Return top vehicle records by type and maximum Euro standard."""
        if vehicle_type == "moto":
            vehicle_class = Moto
        elif vehicle_type == "bus":
            vehicle_class = Bus
        else:
            return []

        valid_euros = self.get_valid_euros(vehicle_type)
        if max_euro_standard not in valid_euros:
            return []

        max_index = valid_euros.index(max_euro_standard)

        matching_vehicles = []
        for vehicle in self.vehicles:
            if not isinstance(vehicle, vehicle_class):
                continue

            euro_index = valid_euros.index(vehicle.get_euro_standard())
            if euro_index <= max_index:
                matching_vehicles.append(vehicle)

        matching_vehicles.sort(
            key=lambda vehicle: vehicle.get_count(),
            reverse=True,
        )

        return matching_vehicles[:top_n]
