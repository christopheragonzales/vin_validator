import requests
import re

INVALID_VALUES = {None, "", "0"}

INVALID_VIN_CHARS = {"I", "O", "P"}

_ASSIGNED_VALUES: dict[str, int] = {
    "A": 1,
    "B": 2,
    "C": 3,
    "D": 4,
    "E": 5,
    "F": 6,
    "G": 7,
    "H": 8,
    "J": 1,
    "K": 2,
    "L": 3,
    "M": 4,
    "N": 5,
    "P": 7,
    "R": 9,
    "S": 2,
    "T": 3,
    "U": 4,
    "V": 5,
    "W": 6,
    "X": 7,
    "Y": 8,
    "Z": 9,
}

_POSITION_AND_WEIGHT: tuple[int, ...] = (
    8,
    7,
    6,
    5,
    4,
    3,
    2,
    10,
    0,
    9,
    8,
    7,
    6,
    5,
    4,
    3,
    2,
)


# Helper function to normalize VIN inputs
def _normalize_vin(vin: str) -> str:
    return vin.strip().upper()


def _validate_vin_length(standardized_vin: str) -> None:
    if len(standardized_vin) != 17:
        raise ValueError("VIN must be 17 characters")


def _validate_characters(standardized_vin: str) -> None:
    if any(char in INVALID_VIN_CHARS for char in standardized_vin):
        raise ValueError("VIN contains invalid characters")


def _vin_transformation(standardized_vin: str) -> list[tuple[int, int]]:
    vin_transformation = []

    for idx, vin_char in enumerate(standardized_vin):
        value = int(vin_char) if vin_char.isdigit() else _ASSIGNED_VALUES[vin_char]
        vin_transformation.append((value, _POSITION_AND_WEIGHT[idx]))

    return vin_transformation


def _calculate_checksum(vin_transformation: list[tuple[int, int]]) -> str:
    checksum_digit = sum(value * weight for value, weight in vin_transformation) % 11

    checksum_result = "X" if checksum_digit == 10 else str(checksum_digit)

    return checksum_result


def _validate_checksum(vin: str, checksum_result: str) -> bool:
    return vin[8] == checksum_result


def validate_vin(vin: str) -> str:
    standardized_vin = _normalize_vin(vin)

    _validate_vin_length(standardized_vin)
    _validate_characters(standardized_vin)

    vin_transformation = _vin_transformation(standardized_vin)
    checksum_result = _calculate_checksum(vin_transformation)
    checksum_bool = _validate_checksum(standardized_vin, checksum_result)

    if checksum_bool:
        return standardized_vin

    raise ValueError(f"Not a valid VIN: {vin}")


def fetch_vin_data(vin: str) -> dict:
    url = f"https://vpic.nhtsa.dot.gov/api/vehicles/DecodeVin/{vin}"
    response = requests.get(url, params={"format": "json"}, timeout=10)

    response.raise_for_status()

    return response.json()


def _clean_key(text: str) -> str:
    text = text.strip().lower()
    text = re.sub(r"[^a-z0-9\s]", "", text)
    text = re.sub(r"\s+", "_", text)

    return text


def _clean_value(text: str) -> str:
    text = str(text).strip().upper()
    return re.sub(r"\s+", " ", text)


def transform_response(response: dict) -> dict:
    results = response.get("Results", [])

    if not results:
        raise ValueError("Results is empty")

    transformed_results = {}

    for item in results:
        if "Variable" not in item or "Value" not in item:
            raise ValueError(f"Malformed VPIC result item: {item}")

        value = item["Value"]

        if value in INVALID_VALUES:
            continue

        key = _clean_key(item["Variable"])
        transformed_results[key] = _clean_value(value)

    return transformed_results


def query_vpic_for_vin(vin: str) -> tuple[str, dict[str, str]]:
    standardized_vin = validate_vin(vin)
    response = fetch_vin_data(standardized_vin)
    transformed_results = transform_response(response)

    return standardized_vin, transformed_results
