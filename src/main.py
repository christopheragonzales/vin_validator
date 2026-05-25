import sys
from api_call import query_vpic_for_vin


def main():
    if len(sys.argv) < 2:
        print("Please Provide a VIN")
        sys.exit(1)

    vin_input = sys.argv[1]

    vin, transformed_results = query_vpic_for_vin(vin_input)

    print(vin)
    print(transformed_results)


if __name__ == "__main__":
    main()
