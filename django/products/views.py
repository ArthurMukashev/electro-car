import requests
import phonenumbers

from django.conf import settings
from django.db.models import Max, Min
from django.http import HttpResponse
from django.shortcuts import render, redirect
from django.utils import timezone
from django.views import generic, View

from .models import *


# Create your views here.


class TelegramView(View):
    def get(self):
        return redirect('products:index')

    def post(self, request):
        username, phone = request.POST['username'], request.POST['phone']

        context = {
            'product': Product.objects.get(pk=request.POST['product_id'])
        }

        declared_fields = []
        excluded_fields = ['name', 'description', 'slug', 'power', 'article', 'price']
        for field in context['product']._meta.fields:
            if not field.auto_created and field.name not in excluded_fields:
                field_value = getattr(context['product'], field.name)

                if isinstance(field, models.BooleanField):
                    field_value = 'Да' if field_value else 'Нет'

                declared_fields.append({
                    'name': field.verbose_name,
                    'value': field_value
                })

        context['images'] = ProductImage.objects.filter(product=context['product'])
        context['connectors'] = Connector.objects.filter(product=context['product'])
        context['colors'] = ProductColor.objects.filter(product=context['product'])
        context['connected_products'] = context['product'].connected_products.all()
        context['preferences'] = context['product'].preferences.all()
        context['properties'] = declared_fields

        if not phonenumbers.is_valid_number(phonenumbers.parse(phone)):
            context['errors'] = ['Неправильно указан номер телефона']
            return render(request, 'products/detail.html', context=context)

        telegram_notification = TelegramNotification.objects.filter(phone=phone).first()

        if telegram_notification:
            current_time = timezone.now()
            time_difference = current_time - telegram_notification.created_at

            if time_difference.total_seconds() // 3600 <= 24:
                context['success'] = ['Уведомление успешно отправлено!']
                return render(request, 'products/detail.html', context=context)

            print(telegram_notification.created_at)
        else:
            telegram_notification = TelegramNotification(name=username, phone=phone)
            telegram_notification.save()

        bot_token = settings.TELEGRAM_BOT_TOKEN
        admin_chat_id = settings.TELEGRAM_ADMIN_CHAT_ID

        if not all([bot_token, admin_chat_id]):
            return HttpResponse(
                "Telegram credentials not configured",
                status=500,
            )

        # Формируем запрос к Telegram API
        api_url = f"https://api.telegram.org/bot{bot_token}/sendMessage"
        payload = {
            "chat_id": admin_chat_id,
            "text": f"&#128222;Поступила заявка на обратный звонок&#128222;\n"
                    f"Товар: {context['product'].name}\n"
                    f"Номер телефона: {phone}\n"
                    f"Клиент: {username}",
            "parse_mode": "HTML"
        }
        try:
            # Отправляем сообщение
            response = requests.post(
                api_url,
                json=payload,
                timeout=10
            )

            # Проверяем статус ответа
            response.raise_for_status()
            context['success'] = ['Уведомление успешно отправлено!']
            return render(request, 'products/detail.html', context=context)

        except requests.exceptions.RequestException as e:
            error_message = f"Telegram API error: {str(e)}"
            return HttpResponse(error_message, status=500)


def get_privacy(request):
    return render(request, 'privacy.html')


class IndexView(View):
    @staticmethod
    def get(request):
        products = Product.objects.select_related()

        max_min_power = Product.objects.aggregate(max=Max('power'), min=Min('power'))
        multicharge = Product.objects.distinct('multicharge').order_by('multicharge').values('multicharge')

        selected_filters = {}
        for param in ['productType', 'version', 'chargeType', 'connector', 'multicharge', 'networkInterface',
                      'groundSystem']:
            selected_filters[param] = request.GET.get(param, '').split(',')
            selected_filters[param] = [v for v in selected_filters[param] if v]
        # Обработка мощности
        selected_filters['power_min'] = request.GET.get('power_min', max_min_power['min'])
        selected_filters['power_max'] = request.GET.get('power_max', max_min_power['max'])

        if selected_filters['productType']:
            products = products.filter(types__in=selected_filters['productType'])

        if selected_filters['version']:
            products = products.filter(version__in=selected_filters['version'])

        if selected_filters['chargeType']:
            products = products.filter(charge_type__in=selected_filters['chargeType'])

        if selected_filters['connector']:
            products = products.filter(connectors__in=selected_filters['connector'])

        if selected_filters['multicharge']:
            products = products.filter(multicharge__in=selected_filters['multicharge'])

        if selected_filters['networkInterface']:
            products = products.filter(network_interface__in=selected_filters['networkInterface'])

        if selected_filters['groundSystem']:
            products = products.filter(ground_system__in=selected_filters['groundSystem'])

        if selected_filters['power_min'] and selected_filters['power_max']:
            products = products.filter(
                power__gte=selected_filters['power_min'],
                power__lte=selected_filters['power_max']
            )

        # products = products

        context = {
            'selected_filters': selected_filters,
            'filters': {
                'multicharge': multicharge,
                'productType': ProductType.objects.all(),
                'chargeType': ChargeType.objects.all(),
                'connector': Connector.objects.all(),
                'networkInterface': NetworkInterface.objects.all(),
                'groundSystem': GroundSystem.objects.all(),
                'version': Version.objects.all(),
                'power': {'max': max_min_power['max'], 'min': max_min_power['min']},
            },
            'products': products
        }
        return render(request, 'products/index.html', context)

    @staticmethod
    def post(self, request):
        pass


class DetailView(generic.DetailView):
    model = Product
    template_name = 'products/detail.html'

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        declared_fields = []
        excluded_fields = ['name', 'description', 'slug', 'power', 'article', 'price']

        for field in self.object._meta.fields:
            if not field.auto_created and field.name not in excluded_fields:
                field_value = getattr(self.object, field.name)

                if isinstance(field, models.BooleanField):
                    field_value = 'Да' if field_value else 'Нет'

                declared_fields.append({
                    'name': field.verbose_name,
                    'value': field_value
                })

        context['images'] = ProductImage.objects.filter(product=self.object)
        context['connectors'] = Connector.objects.filter(product=self.object)
        context['colors'] = ProductColor.objects.filter(product=self.object)
        context['connected_products'] = self.object.connected_products.all()
        context['preferences'] = self.object.preferences.all()
        context['properties'] = declared_fields
        return context
