from django.conf import settings


def project_settings(request):
    return {
        'CONTACT_PHONE_TEL': settings.CONTACT_PHONE.replace('+', '').replace('-', '').replace('(', '').replace(')', ''),
        'CONTACT_PHONE': settings.CONTACT_PHONE,
        'CONTACT_EMAIL': settings.CONTACT_EMAIL,
        'APP_NAME': settings.APP_NAME,
    }
