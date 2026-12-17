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