"""Object-oriented fleet registry for CSV vehicle data."""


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