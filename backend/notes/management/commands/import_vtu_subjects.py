import csv
from pathlib import Path

from django.core.management.base import BaseCommand, CommandError
from django.db import transaction

from notes.models import Subject


class Command(BaseCommand):
    help = "Import VTU 2022 Scheme subjects from a CSV file"

    def add_arguments(self, parser):
        parser.add_argument(
            '--file',
            default='notes/data/vtu_2022_subjects.csv'
        )

    @transaction.atomic
    def handle(self, *args, **options):
        file_path = Path(options['file'])

        if not file_path.exists():
            raise CommandError(
                f"CSV file not found: {file_path}"
            )

        created_count = 0
        updated_count = 0

        with open(file_path, 'r', encoding='utf-8-sig', newline='') as csvfile:
            reader = csv.DictReader(csvfile)

            required = {
                'branch', 'year', 'semester',
                'code', 'name', 'subject_type', 'cycle'
            }

            if not required.issubset(set(reader.fieldnames or [])):
                raise CommandError(
                    "CSV must contain: branch, year, semester, "
                    "code, name, subject_type, cycle"
                )

            for row_number, row in enumerate(reader, start=2):
                branch = row['branch'].strip()
                code = row['code'].strip()
                name = row['name'].strip()
                subject_type = row['subject_type'].strip().lower()
                cycle = row['cycle'].strip()

                if not branch or not name:
                    raise CommandError(
                        f"Missing branch or subject name at row {row_number}"
                    )

                if subject_type not in ['theory', 'lab', 'practical', 'elective']:
                    raise CommandError(
                        f"Invalid subject_type at row {row_number}"
                    )

                if cycle not in ['', 'Physics', 'Chemistry', 'Both']:
                    raise CommandError(
                        f"Invalid cycle at row {row_number}"
                    )

                lookup = {
    'syllabus': 'VTU',
    'branch': branch,
    'semester': int(row['semester']),
    'cycle': cycle
}
                if code:
                    lookup['code'] = code
                else:
                    lookup['name'] = name

                subject, created = Subject.objects.update_or_create(
                    **lookup,
                    defaults={
                        'year': int(row['year']),
                        'name': name,
                        'subject_type': subject_type,
                        'cycle': cycle,
                    }
                )

                if created:
                    created_count += 1
                else:
                    updated_count += 1

        self.stdout.write(
            self.style.SUCCESS(
                f"Import completed! Created: {created_count}, "
                f"Updated: {updated_count}"
            )
        )