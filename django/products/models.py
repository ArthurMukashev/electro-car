from autoslug import AutoSlugField
from django.db import models
from transliterate import translit


# Create your models here.

# Типы (для дома/бизнеса/офиса)
class ProductType(models.Model):
    name = models.CharField(max_length=100, verbose_name='Название')

    def __str__(self):
        return self.name

    class Meta:
        verbose_name = 'Тип продукты'
        verbose_name_plural = 'Типы продукта'


# Цвет продукта
class ProductColor(models.Model):
    name = models.CharField(max_length=100, verbose_name='Название')

    def __str__(self):
        return self.name

    class Meta:
        verbose_name = 'Цвет продукта'
        verbose_name_plural = 'Цвета продукта'


# Исполнение (напольное/навесное)
class Version(models.Model):
    name = models.CharField(max_length=100, verbose_name='Название')

    def __str__(self):
        return self.name

    class Meta:
        verbose_name = 'Исполнение'
        verbose_name_plural = 'Исполнения'


# Тип зарядки
class ChargeType(models.Model):
    name = models.CharField(max_length=100, verbose_name='Название')

    def __str__(self):
        return self.name

    class Meta:
        verbose_name = 'Тип зарядки'
        verbose_name_plural = 'Типы зарядки'


# Коннектор
class Connector(models.Model):
    name = models.CharField(max_length=100, verbose_name='Название')

    def __str__(self):
        return self.name

    class Meta:
        verbose_name = 'Коннектор'
        verbose_name_plural = 'Коннекторы'


# Сетевой интерфейс
class NetworkInterface(models.Model):
    name = models.CharField(max_length=100, verbose_name='Название')

    def __str__(self):
        return self.name

    class Meta:
        verbose_name = 'Сетевой интерфейс'
        verbose_name_plural = 'Сетевые интерфейсы'


# Система заземления
class GroundSystem(models.Model):
    name = models.CharField(max_length=100, verbose_name='Название')

    def __str__(self):
        return self.name

    class Meta:
        verbose_name = 'Вид системы заземления'
        verbose_name_plural = 'Виды систем заземления'


# С этим товаром берут
class ConnectedProducts(models.Model):
    from_product = models.ForeignKey(
        to='product',
        related_name='connect_first',
        on_delete=models.CASCADE,
        verbose_name='Первый товар'
    )

    to_product = models.ForeignKey(
        to='product',
        related_name='connect_second',
        on_delete=models.CASCADE,
        verbose_name='С этим товаром берут'
    )

    def __str__(self):
        return f'{self.from_product.name} -> {self.to_product.name}'

    class Meta:
        verbose_name = 'С этим товаром берут'
        verbose_name_plural = 'С этими товарами берут'


# Изображения товара
class ProductImage(models.Model):
    image = models.ImageField(
        upload_to='product_images/',
        verbose_name='Изображение'
    )
    is_main = models.BooleanField(default=False, verbose_name='Главное изображение')
    product = models.ForeignKey(
        'Product',
        on_delete=models.CASCADE,
        related_name='images',
        verbose_name='Товар'
    )

    class Meta:
        verbose_name = 'Изображение товара'
        verbose_name_plural = 'Изображения товаров'

    def __str__(self):
        return f"Изображение {self.id} для товара {self.product.name}"

    def save(self, *args, **kwargs):
        if self.is_main:
            ProductImage.objects.filter(product=self.product).exclude(id=self.id).update(is_main=False)
        super().save(*args, **kwargs)


# Преимущества продукта
class ProductPreference(models.Model):
    name = models.CharField(max_length=100, verbose_name='Название', unique=True)

    def __str__(self):
        return self.name

    class Meta:
        verbose_name = 'Преимущество'
        verbose_name_plural = 'Преимущества'


class Product(models.Model):
    name = models.CharField(max_length=100, verbose_name='Название')
    slug = AutoSlugField(
        max_length=100, unique=True, verbose_name='Ссылка',
        populate_from=lambda instance: translit(instance.name, 'ru', reversed=True), unique_with=['article'],
        slugify=lambda value: value.replace(' ', '-').replace('\'', ''),
        always_update=True
    )
    description = models.TextField(verbose_name='Описание')
    article = models.CharField(verbose_name='Артикул')
    price = models.DecimalField(decimal_places=2, max_digits=10, verbose_name='Стоимость')
    power = models.IntegerField(verbose_name='Мощность')
    multicharge = models.IntegerField(verbose_name='Заряжает одновременно автомобилей', blank=True, null=True)
    nominal_power = models.IntegerField(verbose_name='Номинальное напряжение', null=True, blank=True)
    positive_using = models.IntegerField(verbose_name='Срок полезного использования (лет)', null=True, blank=True)
    creator = models.CharField(verbose_name='Производитель', null=True, blank=True)
    country_creator = models.CharField(verbose_name='Страна-производитель', null=True, blank=True)
    defence_class = models.CharField(verbose_name='Класс защиты корпуса', null=True, blank=True)
    cable_length = models.IntegerField(verbose_name='Длина кабеля', null=True, blank=True)
    phase_count = models.IntegerField(verbose_name='Количество фаз', null=True, blank=True)

    version = models.ForeignKey(
        Version,
        on_delete=models.CASCADE,
        verbose_name='Исполнение',
        blank=True,
        null=True
    )
    charge_type = models.ForeignKey(
        ChargeType,
        on_delete=models.CASCADE,
        verbose_name='Тип зарядки',
        blank=True,
        null=True
    )
    network_interface = models.ForeignKey(
        NetworkInterface,
        on_delete=models.CASCADE,
        verbose_name='Сетевой интерфейс',
        blank=True,
        null=True
    )
    ground_system = models.ForeignKey(
        GroundSystem,
        on_delete=models.CASCADE,
        verbose_name='Система заземления',
        blank=True,
        null=True
    )

    connected_products = models.ManyToManyField(
        'self',
        through=ConnectedProducts,
        symmetrical=False,
        verbose_name='Сопутствующие товары',
        blank=True
    )
    connectors = models.ManyToManyField(Connector, verbose_name='Коннекторы', blank=True)
    colors = models.ManyToManyField(ProductColor, verbose_name='Цвета', blank=True)
    preferences = models.ManyToManyField(ProductPreference, verbose_name='Преимущества', blank=True)
    types = models.ManyToManyField(ProductType, verbose_name='Типы', blank=True)

    is_builtin_electorate = models.BooleanField(
        verbose_name='Встроенные счетчики электроэнергии',
        choices=[(None, '-'), (True, 'Да'), (False, 'Нет')],
        null=True,
        blank=True
    )
    is_custom_connector = models.BooleanField(
        verbose_name='Возможность выбрать тип коннектора по желанию',
        choices=[(None, '-'), (True, 'Да'), (False, 'Нет')],
        null=True,
        blank=True
    )
    is_dynamic_power_balance = models.BooleanField(
        verbose_name='Динамическая балансировка мощности',
        choices=[(None, '-'), (True, 'Да'), (False, 'Нет')],
        null=True,
        blank=True
    )
    is_emergency_stop_button = models.BooleanField(
        verbose_name='Кнопка аварийного отключения',
        choices=[(None, '-'), (True, 'Да'), (False, 'Нет')],
        null=True,
        blank=True
    )
    is_fire_alarm_sensor = models.BooleanField(
        verbose_name='Датчик пожарной сигнализации',
        choices=[(None, '-'), (True, 'Да'), (False, 'Нет')],
        null=True,
        blank=True
    )
    is_flood_sensor = models.BooleanField(
        verbose_name='Датчик затопления',
        choices=[(None, '-'), (True, 'Да'), (False, 'Нет')],
        null=True,
        blank=True
    )
    is_gsm_counter = models.BooleanField(
        verbose_name='Счетчик энергии с GSM-модемом',
        choices=[(None, '-'), (True, 'Да'), (False, 'Нет')],
        null=True,
        blank=True
    )
    is_heatable = models.BooleanField(
        verbose_name='Обогрев',
        choices=[(None, '-'), (True, 'Да'), (False, 'Нет')],
        null=True,
        blank=True
    )
    is_input_fire_alarm_control_unit = models.BooleanField(
        verbose_name='Вход для подключения приемо-контрольного охранно-пожарного блока',
        choices=[(None, '-'), (True, 'Да'), (False, 'Нет')],
        null=True,
        blank=True
    )
    is_mobile_payment = models.BooleanField(
        verbose_name='Оплата через мобильное приложение',
        choices=[(None, '-'), (True, 'Да'), (False, 'Нет')],
        null=True,
        blank=True
    )
    is_protected_from_power_overcurrent = models.BooleanField(
        verbose_name='Защита силовых выходов от перегрузки по току',
        choices=[(None, '-'), (True, 'Да'), (False, 'Нет')],
        null=True,
        blank=True
    )
    is_tilt_sensor = models.BooleanField(
        verbose_name='Датчик наклона',
        choices=[(None, '-'), (True, 'Да'), (False, 'Нет')],
        null=True,
        blank=True
    )
    is_year_assurance = models.BooleanField(
        verbose_name='Cтраховка станции на полную стоимость сроком на 1 год',
        choices=[(None, '-'), (True, 'Да'), (False, 'Нет')],
        null=True,
        blank=True
    )

    def __str__(self):
        return self.name

    @property
    def main_image(self):
        return self.images.filter(is_main=True).first() or self.images.first()

    class Meta:
        verbose_name = 'Товар'
        verbose_name_plural = 'Товары'
        ordering = ['name']


# Обратные звонки
class TelegramNotification(models.Model):
    name = models.CharField(verbose_name='Имя', max_length=255)
    phone = models.CharField(verbose_name='Телефон', max_length=255)
    created_at = models.DateTimeField(verbose_name='Создана', auto_now_add=True)

    class Meta:
        verbose_name = 'Заявка на обратный звонок'
        verbose_name_plural = 'Заявки на обратный звонок'
        ordering = ['created_at']

    def __str__(self):
        return f'{self.phone} - {self.name}'
