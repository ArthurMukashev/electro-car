

.PHONY: build

build:
        @echo "Копируем ебучий блять .env в папочки блядские"
        cp .env django/.env.django
        cp .env bot/.env
        docker-compose build
        @echo "Очищаем нахуй эти файлы"
        rm -f django/.env.django bot/.env

up: build
        docker-compose up -d
