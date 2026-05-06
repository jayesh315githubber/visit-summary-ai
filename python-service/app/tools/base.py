import json
from pathlib import Path

MOCK_DATA_DIR = Path(__file__).parent.parent.parent / "mock_data"


async def load_mock_data(data_type: str, patient_id: str) -> dict | list | None:
    """Load mock patient data from JSON files. Replaces real API calls in POC."""
    file_path = MOCK_DATA_DIR / f"{data_type}_{patient_id}.json"
    if not file_path.exists():
        return None
    with open(file_path) as f:
        return json.load(f)
