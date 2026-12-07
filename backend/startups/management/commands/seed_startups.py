import json
from datetime import date
from pathlib import Path
from django.core.management.base import BaseCommand
from startups.models import Startup, Founder

class Command(BaseCommand):
    help = 'Seed the verified Indian startup dataset'

    def handle(self, *args, **options):
        path = Path(__file__).resolve().parents[3] / 'data' / 'startups.json'
        with path.open(encoding='utf-8') as handle:
            records = json.load(handle)
        startup_count = founder_count = 0
        for record in records:
            startup, created = Startup.objects.update_or_create(
                name=record['name'],
                defaults={
                    'slug': record['slug'], 'website': record['website'], 'industry': record['industry'],
                    'headquarters': record['headquarters'], 'description': record['description'],
                    'technologies': record['technologies'], 'source_url': record['source_url'],
                    'source_checked_at': date.fromisoformat(record['source_checked_at']),
                })
            if created: startup_count += 1
            for founder_record in record.get('founders', []):
                _, created = Founder.objects.update_or_create(
                    startup=startup, name=founder_record['name'],
                    defaults={
                        'designation': founder_record['designation'], 'biography': founder_record['biography'],
                        'professional_profile_url': founder_record['professional_profile_url'],
                        'professional_email': founder_record['professional_email'],
                        'email_source': founder_record['email_source'],
                        'email_verification_status': founder_record['email_verification_status'],
                        'source_url': founder_record['source_url'],
                        'source_checked_at': date.fromisoformat(founder_record['source_checked_at']),
                    })
                if created: founder_count += 1
        self.stdout.write(self.style.SUCCESS(f'Seeded {startup_count} startups and {founder_count} founders'))
