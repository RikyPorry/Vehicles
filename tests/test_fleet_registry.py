"""Unit tests for FleetRegistry CSV loading."""

import os
import subprocess
import sys
import unittest

from fleet.fleet_registry import Bus, FleetRegistry, Moto, Vehicle


class TestFleetRegistryModule(unittest.TestCase):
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


class TestEuroValidationAndQuery(unittest.TestCase):
    """Tests for Euro validation and registry query."""

    def setUp(self):
        """Create a controlled registry with known records."""
        self.registry = FleetRegistry()
        self.registry.add_vehicle(Moto("AREA A", "0", 100, "Fino a 125"))
        self.registry.add_vehicle(Moto("AREA B", "1", 10, "Fino a 125"))
        self.registry.add_vehicle(Moto("AREA C", "2", 200, "251 - 750"))
        self.registry.add_vehicle(Moto("AREA D", "3", 300, "251 - 750"))
        self.registry.add_vehicle(Moto("AREA E", "4", 20, "251 - 750"))
        self.registry.add_vehicle(Moto("AREA F", "5", 999, "251 - 750"))
        self.registry.add_vehicle(Bus("AREA A", "0", 10, "Pubblico"))
        self.registry.add_vehicle(Bus("AREA B", "5B", 20, "Pubblico"))
        self.registry.add_vehicle(Bus("AREA C", "6B", 30, "Pubblico"))
        self.registry.add_vehicle(Bus("AREA D", "6E", 999, "Pubblico"))

    def test_get_valid_euros_from_real_data(self):
        """Valid Euro standards are read dynamically for each type."""
        registry = FleetRegistry.load_from_csv()

        self.assertEqual(
            registry.get_valid_euros("moto"),
            ["0", "1", "2", "3", "4", "5"],
        )
        self.assertEqual(
            registry.get_valid_euros("bus"),
            ["0", "1", "2", "3", "4", "5", "5B", "6", "6B", "6C", "6D", "6E"],
        )

    def test_validate_euro_accepts_and_rejects(self):
        """Validation accepts existing standards and rejects others."""
        registry = FleetRegistry.load_from_csv()

        self.assertTrue(registry.validate_euro("moto", "3"))
        self.assertTrue(registry.validate_euro("bus", "6B"))
        self.assertFalse(registry.validate_euro("moto", "6B"))
        self.assertFalse(registry.validate_euro("moto", "99"))

    def test_query_filters_sorts_and_limits(self):
        """Query filters by Euro limit, sorts descending, limits top N."""
        results = self.registry.get_top_vehicle_counts_by_euro_limit(
            "moto",
            3,
            "3",
        )

        self.assertEqual(
            [record.get_count() for record in results],
            [300, 200, 100],
        )

    def test_query_bus_euro_limit(self):
        """Bus query includes 6B records and excludes higher standards."""
        results = self.registry.get_top_vehicle_counts_by_euro_limit(
            "bus",
            2,
            "6B",
        )

        self.assertEqual(
            [record.get_count() for record in results],
            [30, 20],
        )

    def test_query_top_greater_than_available(self):
        """Asking for more records than available does not error."""
        results = self.registry.get_top_vehicle_counts_by_euro_limit(
            "moto",
            10,
            "0",
        )

        self.assertEqual(
            [record.get_count() for record in results],
            [100],
        )

    def test_query_invalid_euro_returns_empty_list(self):
        """Direct query with invalid Euro standard returns no records."""
        results = self.registry.get_top_vehicle_counts_by_euro_limit(
            "moto",
            3,
            "99",
        )

        self.assertEqual(results, [])

    def test_query_empty_registry_returns_empty_list(self):
        """Query on empty registry returns no records."""
        registry = FleetRegistry()

        results = registry.get_top_vehicle_counts_by_euro_limit(
            "moto",
            3,
            "3",
        )

        self.assertEqual(results, [])


class TestVehicleClasses(unittest.TestCase):
    """Smoke tests for Vehicle, Moto and Bus classes."""

    def test_vehicle_getters_and_setters(self):
        """Vehicle stores attributes and setters update them."""
        vehicle = Vehicle("AREA A", "0", 100)

        self.assertEqual(vehicle.get_area(), "AREA A")
        self.assertEqual(vehicle.get_euro_standard(), "0")
        self.assertEqual(vehicle.get_count(), 100)

        vehicle.set_area("AREA B")
        vehicle.set_euro_standard("3")
        vehicle.set_count(200)

        self.assertEqual(vehicle.get_area(), "AREA B")
        self.assertEqual(vehicle.get_euro_standard(), "3")
        self.assertEqual(vehicle.get_count(), 200)

    def test_moto_smoke_and_str(self):
        """Moto inherits from Vehicle and prints guide format."""
        moto = Moto(
            "ITALIA NORD-OCCIDENTALE",
            "0",
            198580,
            "Fino a 125",
        )

        self.assertIsInstance(moto, Vehicle)
        self.assertEqual(moto.get_engine_size(), "Fino a 125")
        self.assertEqual(
            str(moto),
            "Count: 198580, Type: Moto, Area: ITALIA NORD-OCCIDENTALE, "
            "Engine Size: Fino a 125, Euro Std: 0",
        )

    def test_bus_smoke_and_str(self):
        """Bus inherits from Vehicle and prints guide format."""
        bus = Bus(
            "ITALIA NORD-OCCIDENTALE",
            "5",
            3047,
            "Pubblico",
        )

        self.assertIsInstance(bus, Vehicle)
        self.assertEqual(bus.get_use_type(), "Pubblico")
        self.assertEqual(
            str(bus),
            "Count: 3047, Type: Bus, Area: ITALIA NORD-OCCIDENTALE, "
            "Use Type: Pubblico, Euro Std: 5",
        )


class TestCommandLineInterface(unittest.TestCase):
    """Tests for main.py command-line interface."""

    def run_cli(self, *args):
        """Run main.py with given arguments and capture output."""
        return subprocess.run(
            [sys.executable, "main.py", *args],
            capture_output=True,
            text=True,
            check=False,
        )

    def test_cli_moto_example(self):
        """Moto CLI example prints expected top records."""
        result = self.run_cli(
            "--top", "3",
            "--type", "moto",
            "--max_euro_standard", "3",
        )

        self.assertEqual(result.returncode, 0)
        self.assertIn("Count: 209070", result.stdout)
        self.assertIn("Count: 198580", result.stdout)
        self.assertIn("Count: 178233", result.stdout)

    def test_cli_bus_example(self):
        """Bus CLI example prints expected top records."""
        result = self.run_cli(
            "--top", "3",
            "--type", "bus",
            "--max_euro_standard", "6B",
        )

        self.assertEqual(result.returncode, 0)
        self.assertIn("Count: 3047", result.stdout)
        self.assertIn("Count: 2719", result.stdout)
        self.assertIn("Count: 2505", result.stdout)

    def test_cli_missing_required_argument(self):
        """Missing required CLI argument gives clean error."""
        result = self.run_cli(
            "--type", "moto",
            "--max_euro_standard", "3",
        )

        self.assertNotEqual(result.returncode, 0)
        self.assertIn("--top", result.stderr)
        self.assertNotIn("Traceback", result.stderr)

    def test_cli_invalid_type(self):
        """Invalid vehicle type gives clean argparse error."""
        result = self.run_cli(
            "--top", "3",
            "--type", "auto",
            "--max_euro_standard", "3",
        )

        self.assertNotEqual(result.returncode, 0)
        self.assertIn("invalid choice", result.stderr)
        self.assertNotIn("Traceback", result.stderr)

    def test_cli_top_must_be_positive(self):
        """CLI rejects zero top value with clean error."""
        result = self.run_cli(
            "--top", "0",
            "--type", "moto",
            "--max_euro_standard", "3",
        )

        self.assertNotEqual(result.returncode, 0)
        self.assertIn("--top must be a positive integer", result.stderr)
        self.assertNotIn("Traceback", result.stderr)

    def test_cli_invalid_euro_standard(self):
        """Invalid Euro standard gives clean error with valid values."""
        result = self.run_cli(
            "--top", "3",
            "--type", "moto",
            "--max_euro_standard", "99",
        )

        self.assertNotEqual(result.returncode, 0)
        self.assertIn("Invalid Euro standard '99'", result.stderr)
        self.assertIn("Valid standards:", result.stderr)
        self.assertNotIn("Traceback", result.stderr)


if __name__ == "__main__":
    unittest.main()