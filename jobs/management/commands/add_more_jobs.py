import random
from datetime import date, timedelta
from django.core.management.base import BaseCommand
from django.utils.text import slugify
from django.contrib.auth import get_user_model
from jobs.models import JobCategory, Job
from company.models import CompanyProfile

User = get_user_model()

class Command(BaseCommand):
    help = 'Add extra jobs (e.g., 5 per category) with new companies'

    def handle(self, *args, **kwargs):
        categories = JobCategory.objects.all()
        if not categories:
            self.stdout.write(self.style.ERROR('No categories found. Run create_categories first.'))
            return

        # --- Create a few new companies if they don't exist ---
        new_company_names = [
    # Information Technology / Software
    {"name": "InnovateTech", "city": "Pune", "industry": "Information Technology"},
    {"name": "CodeCrafters", "city": "Bangalore", "industry": "Information Technology"},
    {"name": "ByteWorks", "city": "Hyderabad", "industry": "Information Technology"},
    {"name": "NextGen Systems", "city": "Chennai", "industry": "Information Technology"},

    # Marketing / Digital Media
    {"name": "CreativeMinds", "city": "Mumbai", "industry": "Marketing"},
    {"name": "BrandPulse", "city": "Delhi", "industry": "Marketing"},
    {"name": "SocialSpark", "city": "Bangalore", "industry": "Marketing"},

    # Finance / Banking
    {"name": "FinanceHub", "city": "Mumbai", "industry": "Finance"},
    {"name": "WealthWise", "city": "Pune", "industry": "Finance"},
    {"name": "CapitalTrust", "city": "Chennai", "industry": "Finance"},

    # Human Resources / Recruitment
    {"name": "TalentForge", "city": "Bangalore", "industry": "Human Resources"},
    {"name": "PeopleFirst", "city": "Hyderabad", "industry": "Human Resources"},

    # Sales / Business Development
    {"name": "SalesForceIndia", "city": "Delhi", "industry": "Sales"},
    {"name": "BizGrowth", "city": "Mumbai", "industry": "Sales"},

    # Design / UI/UX
    {"name": "DesignStudio", "city": "Hyderabad", "industry": "Design"},
    {"name": "PixelPerfect", "city": "Pune", "industry": "Design"},

    # Data Science / Analytics
    {"name": "DataWorks", "city": "Bangalore", "industry": "Data Science"},
    {"name": "AnalyticsEdge", "city": "Mumbai", "industry": "Data Science"},

    # Engineering (Mechanical, Civil, etc.)
    {"name": "GreenEnergy", "city": "Ahmedabad", "industry": "Engineering"},
    {"name": "Structura", "city": "Pune", "industry": "Engineering"},

    # Healthcare / Pharma
    {"name": "HealthFirst", "city": "Bangalore", "industry": "Healthcare"},
    {"name": "MediCare", "city": "Mumbai", "industry": "Healthcare"},

    # Education / EdTech
    {"name": "EduSmart", "city": "Delhi", "industry": "Education"},
    {"name": "LearnSphere", "city": "Pune", "industry": "Education"},

    # Consulting
    {"name": "ConsultPro", "city": "Mumbai", "industry": "Consulting"},
    {"name": "StratEdge", "city": "Bangalore", "industry": "Consulting"},

    # Operations / Supply Chain
    {"name": "LogiCore", "city": "Chennai", "industry": "Operations"},
    {"name": "SupplyChainPro", "city": "Pune", "industry": "Operations"},

    # Customer Service
    {"name": "SupportHub", "city": "Hyderabad", "industry": "Customer Service"},
    {"name": "CareConnect", "city": "Bangalore", "industry": "Customer Service"},

    # Legal / Compliance
    {"name": "LegalEagle", "city": "Delhi", "industry": "Legal"},
    {"name": "ComplyRight", "city": "Mumbai", "industry": "Legal"},

    # Manufacturing
    {"name": "AutoTech", "city": "Pune", "industry": "Manufacturing"},
    {"name": "PrecisionMfg", "city": "Chennai", "industry": "Manufacturing"},
]
        for comp in new_company_names:
            username = comp["name"].lower().replace(" ", "")
            user, _ = User.objects.get_or_create(
                username=username,
                defaults={"email": f"{username}@example.com"}
            )
            company, created = CompanyProfile.objects.get_or_create(
                user=user,
                defaults={
                    "company_name": comp["name"],
                    "company_description": f"We are a leading {comp['industry']} company.",
                    "website": f"https://{username}.com",
                    "industry": comp["industry"],
                    "company_size": "51-200",
                    "contact_person": "HR Manager",
                    "contact_email": f"hr@{username}.com",
                    "contact_phone": "+911234567890",
                    "address": "123 Main St",
                    "city": comp["city"],
                    "state": "Maharashtra",
                    "country": "India",
                    "pincode": "400001",
                }
            )
            if created:
                self.stdout.write(self.style.SUCCESS(f'Created company: {comp["name"]}'))

        all_companies = list(CompanyProfile.objects.all())
        extra_per_category = 35
        total_added = 0

        job_types = ['full_time', 'part_time', 'internship', 'contract']
        exp_levels = ['fresher', '1-2_years', '2-5_years', '5+_years']
        locations = ['Mumbai', 'Bangalore', 'Delhi', 'Pune', 'Hyderabad', 'Chennai', 'Kolkata', 'Ahmedabad']

        title_variants = [
            "Senior Developer", "Junior Developer", "Lead Engineer", "Technical Lead",
            "Marketing Associate", "Brand Manager", "Content Strategist",
            "Finance Controller", "Accounts Executive", "Investment Analyst",
            "HR Coordinator", "Talent Acquisition Specialist",
            "Sales Manager", "Business Analyst", "Product Manager",
            "Graphic Designer", "UX Researcher", "Frontend Developer",
            "Data Analyst", "ML Engineer", "DevOps Specialist"
        ]

        for cat in categories:
            for _ in range(extra_per_category):
                company = random.choice(all_companies)
                title = random.choice(title_variants)
                # --- Build slug safely under 50 chars ---
                base_slug = slugify(f"{title}-{company.company_name}")
                slug = base_slug[:50]   # truncate to max 50
                counter = 1
                while Job.objects.filter(slug=slug).exists():
                    slug = f"{base_slug[:45]}-{counter}"[:50]
                    counter += 1

                min_sal = random.randint(200000, 1200000)
                max_sal = min_sal + random.randint(50000, 500000)
                last_date = date.today() + timedelta(days=random.randint(15, 60))

                Job.objects.create(
                    company=company,
                    category=cat,
                    title=title,
                    slug=slug,
                    description=f"We are looking for a talented {title} to join our team.",
                    responsibilities="• Handle responsibilities\n• Collaborate with teams",
                    requirements="• Relevant degree\n• Good communication",
                    job_type=random.choice(job_types),
                    experience_level=random.choice(exp_levels),
                    location=random.choice(locations),
                    salary_min=min_sal,
                    salary_max=max_sal,
                    vacancies=random.randint(1, 5),
                    last_date=last_date,
                    is_active=True
                )
                total_added += 1

        self.stdout.write(self.style.SUCCESS(f'✅ Added {total_added} extra jobs!'))