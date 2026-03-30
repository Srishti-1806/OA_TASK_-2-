"""
seed.py — Populate the database from bank_branches.csv

The CSV has these columns:
    ifsc, bank_id, branch, address, city, district, state, bank_name

Usage:
    python seed.py --csv bank_branches.csv

The script auto-extracts unique banks from the CSV, so no separate
banks file is needed.
"""

import argparse
import sys

try:
    import pandas as pd
except ImportError:
    print("pandas is required: pip install pandas", file=sys.stderr)
    sys.exit(1)

from app.database import SessionLocal, engine, Base
from app import models

# Allow overriding database URL
import os
db_url = os.getenv("DATABASE_URL", "sqlite:///./bank_branches.db")
from sqlalchemy import create_engine
engine = create_engine(db_url, connect_args={"check_same_thread": False})
SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)

Base.metadata.create_all(bind=engine)


def seed(filepath: str) -> None:
    print(f"Reading {filepath} ...")
    df = pd.read_csv(filepath)

    # validate required columns
    required = {"ifsc", "bank_id", "branch", "bank_name"}
    missing = required - set(df.columns)
    if missing:
        print(f"ERROR: CSV is missing columns: {missing}", file=sys.stderr)
        sys.exit(1)

    db = SessionLocal()
    try:
        # 1. seed banks (deduplicated)
        banks_df = df[["bank_id", "bank_name"]].drop_duplicates(subset="bank_id")
        bank_count = 0
        for _, row in banks_df.iterrows():
            if not db.query(models.Bank).filter_by(id=int(row["bank_id"])).first():
                db.add(models.Bank(id=int(row["bank_id"]), name=row["bank_name"].strip()))
                bank_count += 1
        db.commit()
        print(f"  Banks inserted : {bank_count}")

        # 2. seed branches
        branch_count = 0
        for _, row in df.iterrows():
            ifsc = str(row["ifsc"]).strip().upper()
            if not db.query(models.Branch).filter_by(ifsc=ifsc).first():
                db.add(
                    models.Branch(
                        ifsc=ifsc,
                        branch=str(row.get("branch", "")).strip(),
                        address=str(row.get("address", "")).strip() or None,
                        city=str(row.get("city", "")).strip() or None,
                        district=str(row.get("district", "")).strip() or None,
                        state=str(row.get("state", "")).strip() or None,
                        bank_id=int(row["bank_id"]),
                    )
                )
                branch_count += 1

            # commit in batches of 5000
            if branch_count % 5000 == 0 and branch_count > 0:
                db.commit()
                print(f"  ... {branch_count} branches committed so far")

        db.commit()
        print(f"  Branches inserted : {branch_count}")
        print("Done!")

    except Exception as exc:
        db.rollback()
        print(f"Error: {exc}", file=sys.stderr)
        sys.exit(1)
    finally:
        db.close()


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="Seed bank/branch data into the database.")
    parser.add_argument("--csv", required=True, help="Path to bank_branches.csv")
    args = parser.parse_args()
    seed(args.csv)