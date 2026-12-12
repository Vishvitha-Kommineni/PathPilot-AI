"""Curated official recruitment portals, not individual vacancy records.

These records intentionally point to the employer/recruiting body's own portal.
They are not presented as currently open jobs. Individual vacancies must be
imported with their specific official notification/application URL.
"""
from datetime import date
from sqlalchemy import select
from ..models import CareerSource

VERIFIED_ON = date(2026, 12, 10).isoformat()

OFFICIAL_SOURCES = [
    {
        "name": "National Career Service (NCS)", "sector": "Government",
        "category": "Government jobs and employment services", "location": "India",
        "description": "Government of India employment portal. Browse vacancies and links to official ministry and department recruitment pages.",
        "tags": ["graduate", "fresher", "all disciplines", "employment", "jobs"],
        "official_url": "https://www.ncs.gov.in/", "source_name": "Ministry of Labour & Employment, Government of India",
    },
    {
        "name": "Staff Selection Commission (SSC)", "sector": "Government",
        "category": "Central government examinations and recruitment", "location": "India",
        "description": "Official SSC portal for examination notices, applications, schedules and results. Check each notification for degree, age and other eligibility rules.",
        "tags": ["graduate", "12th", "10th", "government", "central government", "cgl", "chsl", "je"],
        "official_url": "https://ssc.gov.in/", "source_name": "Staff Selection Commission",
    },
    {
        "name": "Union Public Service Commission (UPSC)", "sector": "Government",
        "category": "Civil services and central recruitment", "location": "India",
        "description": "Official UPSC active examinations and recruitment notices. Read the relevant official notification before applying.",
        "tags": ["graduate", "engineering", "civil services", "government", "central government"],
        "official_url": "https://upsc.gov.in/examinations/active-exams", "source_name": "Union Public Service Commission",
    },
    {
        "name": "ISRO Careers", "sector": "Government",
        "category": "Space, engineering and technical recruitment", "location": "India",
        "description": "Official Indian Space Research Organisation careers page for current recruitment notices and opportunities.",
        "tags": ["btech", "engineering", "computer science", "electronics", "mechanical", "science", "graduate"],
        "official_url": "https://www.isro.gov.in/Careers.html", "source_name": "Indian Space Research Organisation",
    },
    {
        "name": "DRDO Careers", "sector": "Government",
        "category": "Defence research and technical recruitment", "location": "India",
        "description": "Official Defence Research and Development Organisation website. Use its recruitment/career notices and the specific notification for applications.",
        "tags": ["btech", "engineering", "computer science", "electronics", "research", "graduate"],
        "official_url": "https://www.drdo.gov.in/", "source_name": "Defence Research and Development Organisation",
    },
    {
        "name": "TCS India Careers", "sector": "Private",
        "category": "IT services, graduate roles and internships", "location": "India",
        "description": "Tata Consultancy Services official India careers page. Explore entry-level, internship and experienced opportunities.",
        "tags": ["btech", "computer science", "python", "java", "software", "developer", "it", "fresher", "internship"],
        "official_url": "https://www.tcs.com/careers/india", "source_name": "Tata Consultancy Services",
    },
    {
        "name": "Infosys Careers", "sector": "Private",
        "category": "IT services, graduates and internships", "location": "India",
        "description": "Infosys official careers portal with opportunity search for graduates, experienced professionals and students/interns.",
        "tags": ["btech", "computer science", "python", "java", "software", "developer", "it", "fresher", "internship"],
        "official_url": "https://www.infosys.com/careers/apply/", "source_name": "Infosys Limited",
    },
    {
        "name": "Microsoft Careers — India", "sector": "Private",
        "category": "Software engineering, cloud, data and technology", "location": "India",
        "description": "Microsoft's official India careers listings. Open each role to review its current location, experience and qualification requirements.",
        "tags": ["btech", "computer science", "python", "java", "software", "developer", "cloud", "data", "ai", "it"],
        "official_url": "https://careers.microsoft.com/v2/global/en/locations/india.html", "source_name": "Microsoft Careers",
    },
]


def seed_official_sources(db):
    """Insert/update the small trusted directory without duplicating rows."""
    for item in OFFICIAL_SOURCES:
        row = db.scalar(select(CareerSource).where(CareerSource.name == item["name"]))
        if row is None:
            row = CareerSource(name=item["name"], **{k: v for k, v in item.items() if k != "name"}, verified_at=VERIFIED_ON, active=True)
            db.add(row)
        else:
            for key, value in item.items():
                setattr(row, key, value)
            row.verified_at = VERIFIED_ON
            row.active = True
    db.commit()
