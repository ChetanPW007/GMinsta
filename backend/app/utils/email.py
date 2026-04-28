from app.config import ALLOWED_EMAIL_DOMAIN


def validate_university_email(email: str) -> bool:
    """Check if email ends with the university domain or gmail.com."""
    allowed_domains = [ALLOWED_EMAIL_DOMAIN.lower(), "gmail.com"]
    domain = email.lower().split("@")[-1]
    return domain in allowed_domains

