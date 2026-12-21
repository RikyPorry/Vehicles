import argparse

from fleet.fleet_registry import FleetRegistry



if __name__ == "__main__":
    registry = FleetRegistry.load_from_csv()
    parser = argparse.ArgumentParser(
        description="Query top vehicle counts by type and emission standard from the national fleet data set."
    )
    parser.add_argument(
        "--top",
        type=int,
        required=True,
        help="Number of top records to display (e.g., 3)",
    )
    parser.add_argument(
        "--type",
        choices=["moto", "bus"],
        required=True,
        help="Type of vehicle to query (choose from: moto, bus)",
    )
    parser.add_argument(
        "--max_euro_standard",
        type=str,
        required=True,
         help="Maximum Euro standard (e.g., 3 for moto or 6B for bus).",
        
    )

    args = parser.parse_args()
    if not registry.validate_euro(args.type, args.max_euro_standard):
        valid_euros = ", ".join(registry.get_valid_euros(args.type))
        parser.error(
            f"Invalid Euro standard '{args.max_euro_standard}' for {args.type}. "
            f"Valid standards: {valid_euros}."
        )    

   
