from fleet.fleet_module import print_vehicle_types, get_vehicle_count, get_top_vehicle_counts_by_euro_limit

if __name__ == "__main__":
    print("-" * 50)
    print_vehicle_types()

    print("-" * 50)
    get_vehicle_count("moto", "ITALIA NORD-OCCIDENTALE", "Fino a 125", "0")
    get_vehicle_count("bus", "ITALIA NORD-ORIENTALE", "Privato", "1")
    get_vehicle_count("moto", "ITALIA NORD-ORIENTALE", "Privato", "0")

    print("-" * 50)
    get_top_vehicle_counts_by_euro_limit("moto", 0, 3)