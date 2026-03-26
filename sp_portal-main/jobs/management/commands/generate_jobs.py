import random
from datetime import date, timedelta
from django.core.management.base import BaseCommand
from django.utils.text import slugify
from django.contrib.auth import get_user_model
from jobs.models import JobCategory, Job
from company.models import CompanyProfile

User = get_user_model()

class Command(BaseCommand):
    help = 'Generate 15 jobs per category (225 total)'

    def handle(self, *args, **kwargs):
        # --- Create sample companies if none exist ---
        if CompanyProfile.objects.count() == 0:
            comp_data = [
                {"name": "TechCorp", "city": "Mumbai", "industry": "Technology"},
                {"name": "GlobalSoft", "city": "Bangalore", "industry": "IT Services"},
                {"name": "MarketMasters", "city": "Delhi", "industry": "Marketing"},
                {"name": "FinanceHub", "city": "Pune", "industry": "Finance"},
                {"name": "DesignStudio", "city": "Hyderabad", "industry": "Design"},
            ]
            for d in comp_data:
                username = d["name"].lower().replace(" ", "")
                user, _ = User.objects.get_or_create(
                    username=username,
                    defaults={"email": f"{username}@example.com"}
                )
                CompanyProfile.objects.create(
                    user=user,
                    company_name=d["name"],
                    company_description=f"We are a leading {d['industry']} company.",
                    website=f"https://{username}.com",
                    industry=d["industry"],
                    company_size="51-200",
                    contact_person="HR Manager",
                    contact_email=f"hr@{username}.com",
                    contact_phone="+911234567890",
                    address="123 Main St",
                    city=d["city"],
                    state="Maharashtra",
                    country="India",
                    pincode="400001"
                )
                self.stdout.write(self.style.SUCCESS(f'Created company: {d["name"]}'))

        companies = list(CompanyProfile.objects.all())
        categories = JobCategory.objects.all()

        if not categories:
            self.stdout.write(self.style.ERROR('No categories found. Run create_categories first.'))
            return

        # --- Titles for each category ---
        title_templates = {
            "Information Technology": ["Software Developer", "Web Developer", "Full Stack Engineer", "DevOps Engineer", "System Analyst"],
            "Marketing": ["Digital Marketing Specialist", "SEO Analyst", "Content Writer", "Social Media Manager", "Brand Manager"],
            "Finance": ["Financial Analyst", "Accountant", "Investment Advisor", "Tax Consultant", "Risk Analyst"],
            "Human Resources": ["HR Recruiter", "Training Coordinator", "Payroll Specialist", "Employee Relations", "HR Generalist"],
            "Sales": ["Sales Executive", "Business Development Manager", "Account Manager", "Sales Representative", "Key Account Manager"],
            "Design": ["UI/UX Designer", "Graphic Designer", "Product Designer", "Web Designer", "Motion Graphics Designer"],
            "Data Science": ["Data Scientist", "Data Analyst", "Machine Learning Engineer", "BI Analyst", "Data Engineer"],
            "Engineering": ["Mechanical Engineer", "Electrical Engineer", "Civil Engineer", "Chemical Engineer", "Automation Engineer"],
            "Healthcare": ["Medical Assistant", "Lab Technician", "Healthcare Administrator", "Nurse", "Pharmacist"],
            "Education": ["Teacher", "Curriculum Developer", "Educational Consultant", "Academic Coordinator", "Online Tutor"],
            "Consulting": ["Business Consultant", "Strategy Analyst", "Management Consultant", "IT Consultant", "HR Consultant"],
            "Operations": ["Operations Manager", "Supply Chain Analyst", "Logistics Coordinator", "Project Manager", "Process Improvement"],
            "Customer Service": ["Customer Support Executive", "Help Desk Technician", "Client Relations", "Call Center Agent", "Service Coordinator"],
            "Legal": ["Legal Assistant", "Paralegal", "Compliance Officer", "Contract Analyst", "Corporate Lawyer"],
            "Manufacturing": ["Production Supervisor", "Quality Control", "Manufacturing Engineer", "Plant Manager", "Supply Chain Manager"],
        }

        job_types = ['full_time', 'part_time', 'internship', 'contract']
        exp_levels = ['fresher', '1-2_years', '2-5_years', '5+_years']
        locations = ['Mumbai', 'Bangalore', 'Delhi', 'Pune', 'Hyderabad', 'Chennai', 'Kolkata', 'Ahmedabad']

        total_created = 0
        for cat in categories:
            titles = title_templates.get(cat.name, ["Professional"])
            for i in range(1, 16):
                company = random.choice(companies)
                title = random.choice(titles)
                min_sal = random.randint(200000, 800000)
                max_sal = min_sal + random.randint(50000, 400000)
                last_date = date.today() + timedelta(days=random.randint(15, 60))

                base_slug = slugify(f"{title}-{company.company_name}")
                slug = base_slug
                counter = 1
                while Job.objects.filter(slug=slug).exists():
                    slug = f"{base_slug}-{counter}"
                    counter += 1

                Job.objects.create(
                    company=company,
                    category=cat,
                    title=title,
                    slug=slug,
                    description=f"We are looking for a talented {title} to join our team.",
                    responsibilities="• Handle daily tasks\n• Collaborate with team",
                    requirements="• Relevant degree\n• Strong communication",
                    job_type=random.choice(job_types),
                    experience_level=random.choice(exp_levels),
                    location=random.choice(locations),
                    salary_min=min_sal,
                    salary_max=max_sal,
                    vacancies=random.randint(1, 5),
                    last_date=last_date,
                    is_active=True
                )
                total_created += 1

        self.stdout.write(self.style.SUCCESS(f'✅ Created {total_created} jobs!'))