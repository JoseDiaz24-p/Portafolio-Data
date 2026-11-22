import pandas as pd

from src.extract import extract_data


def test_extract_data(tmp_path):
    csv_path = tmp_path / "test.csv"

    pd.DataFrame({
        "transaction_id": ["tx_001", "tx_002"],
        "amount": [100, 200],
        "is_fraud": [0, 1],
        "merchant_category": [
            "Food",
            "Travel",
        ],
    }).to_csv(
        csv_path,
        index=False,
    )

    df = extract_data(
        str(csv_path)
    )

    assert isinstance(df, pd.DataFrame)
    assert len(df) == 2
    assert list(df.columns) == [
        "transaction_id",
        "amount",
        "is_fraud",
        "merchant_category",
    ]