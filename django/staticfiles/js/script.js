$(document).ready(function () {
    if ($('#carouselExample').innerHTML !== undefined) {
        const carousel = new bootstrap.Carousel('#carouselExample');
    }
    const slider1 = document.getElementById('doubleSlider1');
    const slider2 = document.getElementById('doubleSlider2');

    function updateUrl() {
        const params = new URLSearchParams();
        const checkboxes = document.querySelectorAll('input[type="checkbox"]:checked');
        const groupedParams = {};

        // Группируем значения по имени параметра
        checkboxes.forEach(checkbox => {
            if (!groupedParams[checkbox.name]) {
                groupedParams[checkbox.name] = [];
            }
            groupedParams[checkbox.name].push(checkbox.value);
        });

        // Добавляем параметры с значениями через запятую
        Object.entries(groupedParams).forEach(([key, values]) => {
            params.set(key, values.join(','));
        });

        // Добавляем диапазон мощности
        params.set('power_min', slider1.value);
        params.set('power_max', slider2.value);

        // Обновляем URL
        window.location.href = `?${params.toString()}`;
    }

    // Слушаем изменения чекбоксов
    document.querySelectorAll('input[type="checkbox"]').forEach(checkbox => {
        checkbox.addEventListener('change', updateUrl);
    });

    // Слушаем изменения слайдеров
    let sliderTimeout;
    if (slider1 && slider2) {
        [slider1, slider2].forEach(slider => {
            slider.addEventListener('input', () => {
                clearTimeout(sliderTimeout);
                sliderTimeout = setTimeout(updateUrl, 300);
            });
        });
    }

    const phoneInput = $('input[name="phone"]');
    if (phoneInput) {
        phoneInput.mask('+7(999)-999-99-99');
    }
});


