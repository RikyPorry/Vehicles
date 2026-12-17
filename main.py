import argparse

from fleet.fleet_module import get_top_vehicle_counts_by_euro_limit


if __name__ == "__main__":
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
        type=int,
        choices=[0, 1],
        required=True,
        help="Maximum Euro emission standard upper limit (e.g., 0, 1)",
    )

    args = parser.parse_args()

    get_top_vehicle_counts_by_euro_limit(
        args.type,
        args.max_euro_standard,
        args.top,
    )
