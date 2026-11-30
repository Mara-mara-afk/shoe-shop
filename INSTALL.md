# Установка ShoeStore

## Требования

Для готовой сборки нужен компьютер с 64-разрядной Windows 10 или 11, Docker Desktop в режиме Linux containers и Docker Compose v2. Python и IDE нужны только для сборки из исходников. PostgreSQL 14 работает отдельно в Docker.

Распакуйте ZIP в доступную для записи папку. Держите вместе `application/ShoeStore/ShoeStore.exe` и `application/ShoeStore/_internal/`. Внутри `_internal/` находятся библиотеки, формы и исходные изображения. Новые фотографии сохраняются в `pics/` рядом с EXE.

## Запуск базы

В PowerShell из корня распакованного комплекта перейдите в `deployment`. Создайте `.env` из шаблона и задайте свой `POSTGRES_PASSWORD`. Для уже существующего файла `.env` сохраните его параметры.

```powershell
Set-Location deployment
Copy-Item .env.example .env
```

После настройки пароля запустите инфраструктуру и проверьте состояние.

```powershell
docker compose config --quiet
docker compose up -d
docker compose ps -a
docker compose run --rm db-check
docker compose port db 5432
```

Для базы магазина обычно выводится `127.0.0.1:5433`. Для новой базы `db-check` выводит `таблиц=0`. Сообщение `Exited (0)` означает, что одноразовая проверка прошла.

## Загрузка каталога в новую пустую базу

Если таблиц пока нет, загрузите схему и учебный каталог. Для заполненной базы этот шаг пропустите. В архив входит каталог товаров для гостевого режима. Учебные учётные записи и заказы остаются в исходном проекте.

```powershell
docker compose exec db mkdir -p /tmp/shoe-shop-import
docker compose cp database/shoe_store.sql db:/tmp/shoe-shop-import/shoe_store.sql
docker compose cp database/catalog_seed.sql db:/tmp/shoe-shop-import/catalog_seed.sql
docker compose cp tables db:/tmp/shoe-shop-import/
docker compose exec -w /tmp/shoe-shop-import db psql --single-transaction -v ON_ERROR_STOP=1 -U shoe_user -d shoe_store -f shoe_store.sql -f catalog_seed.sql
docker compose run --rm db-check
```

При других имени БД или пользователе подставьте значения из вашего `.env`. Для проверки по умолчанию ожидаются пять таблиц.

## Настройка и запуск программы

Из `deployment` вернитесь в корень комплекта. Скопируйте шаблон в папку исполняемого файла.

```powershell
Set-Location ..
Copy-Item config.ini.example application/ShoeStore/config.ini
```

В `application/ShoeStore/config.ini` укажите пароль из `deployment/.env`. Параметры по умолчанию: хост `127.0.0.1`, порт `5433`, БД `shoe_store`, пользователь `shoe_user`. Если меняли `POSTGRES_HOST_PORT`, используйте тот же порт в `config.ini`.

```powershell
& ".\application\ShoeStore\ShoeStore.exe"
```

При исходной загрузке каталога выберите гостевой вход. Для готовой базы можете войти под своей учётной записью.

## Остановка и диагностика

Из папки `deployment` выполните `docker compose stop`. Для продолжения работы используйте `docker compose start`. Именованный том сохраняет данные. Команда `docker compose down -v` удаляет том с базой.

Если появляется «Ошибка БД», проверьте `docker compose ps`, `docker compose port db 5432` и `docker compose run --rm db-check`. Затем сверьте порт и расположение `config.ini`. Используйте `docker compose config --quiet`, чтобы проверить Compose без вывода настроек с паролем. Если окно не открывается, запустите EXE из PowerShell и проверьте диагностическое сообщение и наличие `_internal`.
