"""
Compatibility entrypoint for CSV -> Mongo migration.

Use this file if existing scripts/tools call:
    python backend/migrate_csv_to_mongodb.py
"""

from scripts.migrate_csv_to_mongodb import CSVToMongoMigrator, main

__all__ = ["CSVToMongoMigrator", "main"]


if __name__ == "__main__":
    main()
