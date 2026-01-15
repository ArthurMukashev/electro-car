from django import forms
from django.contrib import admin

from .models import *

# Register your models here.
admin.site.register(ProductPreference)
admin.site.register(GroundSystem)
admin.site.register(NetworkInterface)
admin.site.register(Connector)
admin.site.register(ChargeType)
admin.site.register(Version)
admin.site.register(ProductColor)
admin.site.register(ProductType)


@admin.register(TelegramNotification)
class TelegramNotificationAdmin(admin.ModelAdmin):
    list_display = ('name', 'phone', 'created_at')
    readonly_fields = ('created_at',)


class ProductImageInline(admin.TabularInline):
    model = ProductImage
    extra = 1
    fields = ('image', 'is_main')
    verbose_name = 'Изображение'
    verbose_name_plural = 'Изображения'


class ConnectedProductsInline(admin.TabularInline):
    model = ConnectedProducts
    fk_name = 'from_product'
    extra = 1
    verbose_name = 'Сопутствующий товар'
    verbose_name_plural = 'Сопутствующие товары'


@admin.register(Product)
class ProductAdmin(admin.ModelAdmin):
    search_fields = ['name', 'article']
    inlines = [ProductImageInline, ConnectedProductsInline]

    def get_form(self, request, obj=None, **kwargs):
        form = super().get_form(request, obj, **kwargs)

        for field_name in ['types', 'colors', 'connectors', 'preferences']:
            if field_name in form.base_fields:
                form.base_fields[field_name].help_text = ''
                form.base_fields[field_name].widget = forms.CheckboxSelectMultiple()
        return form
