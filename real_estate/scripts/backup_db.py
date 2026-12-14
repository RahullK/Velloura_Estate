import argparse
import os
import sqlite3
from datetime import datetime, timezone
from pathlib import Path


PROJECT_DIR = Path(__file__).resolve().parent.parent
DEFAULT_DB = PROJECT_DIR / 'db.sqlite3'
DEFAULT_BACKUP_DIR = PROJECT_DIR / 'backups'


def database_path():
    return Path(os.getenv('DATABASE_PATH', DEFAULT_DB)).resolve()


def backup_directory():
    return Path(os.getenv('BACKUP_DIR', DEFAULT_BACKUP_DIR)).resolve()


def create_backup():
    source = database_path()
    if not source.exists():
        raise FileNotFoundError(f'Database not found: {source}')

    destination_dir = backup_directory()
    destination_dir.mkdir(parents=True, exist_ok=True)
    timestamp = datetime.now(timezone.utc).strftime('%Y%m%d-%H%M%S')
    destination = destination_dir / f'database-{timestamp}.sqlite3'

    with sqlite3.connect(source) as source_connection:
        with sqlite3.connect(destination) as destination_connection:
            source_connection.backup(destination_connection)

    print(destination)


def restore_backup(backup_file):
    source = Path(backup_file).resolve()
    destination = database_path()
    if not source.exists():
        raise FileNotFoundError(f'Backup not found: {source}')

    destination.parent.mkdir(parents=True, exist_ok=True)
    with sqlite3.connect(source) as source_connection:
        with sqlite3.connect(destination) as destination_connection:
            source_connection.backup(destination_connection)

    print(f'Restored {source} to {destination}')


def main():
    parser = argparse.ArgumentParser(description='Back up or restore the Velloura SQLite database.')
    subparsers = parser.add_subparsers(dest='command', required=True)
    subparsers.add_parser('backup')

    restore_parser = subparsers.add_parser('restore')
    restore_parser.add_argument('backup_file')

    args = parser.parse_args()
    if args.command == 'backup':
        create_backup()
    else:
        restore_backup(args.backup_file)


if __name__ == '__main__':
    main()
