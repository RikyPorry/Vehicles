"""Unit tests for FleetRegistry CSV loading."""

import os
import unittest

from fleet.fleet_registry import Bus, FleetRegistry, Moto


class TestFleetRegistryCsvLoading(unittest.TestCase):
    """Tests for FleetRegistry and CSV loading."""

    def setUp(self):
        """Create temporary CSV files with known data."""
        self.moto_filename = "test_moto_temp.csv"
        self.bus_filename = "test_bus_temp.csv"

        with open(self.moto_filename, mode="w", encoding="utf-8") as file:
            file.write("AREA GEOGRAFICA , FASCIA , EURO 0 , EURO 5\n")
            file.write("AREA A,Fino a 125,100,300\n")
            file.write("AREA B,251 - 750,200,400\n")

        with open(self.bus_filename, mode="w", encoding="utf-8") as file:
            file.write("AREA GEOGRAFICA , USO , EURO 0 , EURO 5B , EURO 6B\n")
            file.write("AREA A,Pubblico,10,,30\n")
            file.write("AREA B,Privato,20,25,\n")

    def tearDown(self):
        """Remove temporary CSV files."""
        for filename in (self.moto_filename, self.bus_filename):
            if os.path.exists(filename):
                os.remove(filename)

    def test_registry_starts_empty_and_add_vehicle(self):
        """A new registry is empty and add_vehicle appends objects."""
        registry = FleetRegistry()
        self.assertEqual(registry.vehicles, [])

        moto = Moto("AREA A", "0", 100, "Fino a 125")
        registry.add_vehicle(moto)

        self.assertEqual(len(registry.vehicles), 1)
        self.assertIs(registry.vehicles[0], moto)

    def test_csv_loading_counts_types_and_empty_cells(self):
        """CSV loading creates Moto/Bus objects and skips empty cells."""
        registry = FleetRegistry.load_from_csv(
            self.moto_filename,
            self.bus_filename,
        )

        # Moto: 2 rows x 2 Euro columns = 4 objects.
        # Bus: 2 rows x 3 Euro columns - 2 empty cells = 4 objects.
        self.assertEqual(len(registry.vehicles), 8)

        motos = [v for v in registry.vehicles if isinstance(v, Moto)]
        buses = [v for v in registry.vehicles if isinstance(v, Bus)]
        self.assertEqual(len(motos), 4)
        self.assertEqual(len(buses), 4)

        first_moto = registry.vehicles[0]
        self.assertEqual(first_moto.get_area(), "AREA A")
        self.assertEqual(first_moto.get_euro_standard(), "0")
        self.assertEqual(first_moto.get_count(), 100)
        self.assertEqual(first_moto.get_engine_size(), "Fino a 125")

        first_bus = registry.vehicles[4]
        self.assertEqual(first_bus.get_area(), "AREA A")
        self.assertEqual(first_bus.get_euro_standard(), "0")
        self.assertEqual(first_bus.get_count(), 10)
        self.assertEqual(first_bus.get_use_type(), "Pubblico")

    def test_euro_standards_read_from_headers(self):
        """Euro standards come from CSV headers, including 5B and 6B."""
        registry = FleetRegistry.load_from_csv(
            self.moto_filename,
            self.bus_filename,
        )

        moto_standards = {
            v.get_euro_standard()
            for v in registry.vehicles
            if isinstance(v, Moto)
        }
        bus_standards = {
            v.get_euro_standard()
            for v in registry.vehicles
            if isinstance(v, Bus)
        }

        self.assertEqual(moto_standards, {"0", "5"})
        self.assertEqual(bus_standards, {"0", "5B", "6B"})

    def test_real_csv_files_load_expected_counts(self):
        """Real CSV files load 337 vehicles: 120 Moto and 217 Bus."""
        registry = FleetRegistry.load_from_csv()
        motos = [v for v in registry.vehicles if isinstance(v, Moto)]
        buses = [v for v in registry.vehicles if isinstance(v, Bus)]

        self.assertEqual(len(registry.vehicles), 337)
        self.assertEqual(len(motos), 120)
        self.assertEqual(len(buses), 217)


if __name__ == "__main__":
    unittest.main()