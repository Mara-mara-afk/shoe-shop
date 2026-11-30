# ShoeShop — система оформления заказов обуви
Учебный проект: десктопное приложение для просмотра каталога обуви
и оформления заказов.
## Возможности
- просмотр каталога моделей обуви с ценой, скидкой и наличием;
- сортировка, фильтрация и поиск товаров;
- оформление заказа авторизованным пользователем;
- управление заказами (менеджер и администратор).
## Требования
- Python 3.10
- PostgreSQL 14
- библиотеки из файла requirements.txt
## Установка и запуск
1. Клонировать репозиторий: `git clone <адрес репозитория>`
2. Создать окружение и установить зависимости:
 `python -m venv venv`, `venv\Scripts\activate`, `pip install -r requirements.txt`
3. Создать пустую БД PostgreSQL, выполнить `database/shoe_store.sql` и импортировать данные из корня проекта через `psql -v ON_ERROR_STOP=1 -f import.sql`. Для запуска БД в контейнере используйте раздел ниже.
4. Скопировать `config.ini.example` в `config.ini` и указать параметры подключения.
5. Запустить приложение: `python main.py`
## Запуск PostgreSQL через Docker Compose

Требуются Docker Desktop в режиме Linux containers и Docker Compose v2. Выполняйте команды из корня проекта. Приложение запускается на компьютере из Python с установленными зависимостями из `requirements.txt`.

1. В PowerShell скопируйте `.env.example` в локальный `.env` и задайте в нём свой `POSTGRES_PASSWORD`.

   ```powershell
   Copy-Item .env.example .env
   docker compose config --quiet
   docker compose up --build -d
   docker compose ps -a
   ```

2. Для **новой пустой базы** создайте таблицы и загрузите исходные CSV. `import.sql` очищает таблицы перед загрузкой. Для базы с внесёнными изменениями повторный импорт заменит данные.

   ```powershell
   docker compose exec db mkdir -p /tmp/shoe-shop-import
   docker compose cp database/shoe_store.sql db:/tmp/shoe-shop-import/shoe_store.sql
   docker compose cp import.sql db:/tmp/shoe-shop-import/import.sql
   docker compose cp tables db:/tmp/shoe-shop-import/
   docker compose exec -w /tmp/shoe-shop-import db psql --single-transaction -v ON_ERROR_STOP=1 -U shoe_user -d shoe_store -f shoe_store.sql -f import.sql
   docker compose run --rm db-check
   ```

   Ожидаемый результат проверки после импорта — `OK: база=shoe_store; таблиц=5`. У сервиса `db` статус `healthy`. Статус `Exited (0)` у `db-check` означает успешное завершение одноразовой проверки. Журналы доступны через `docker compose logs db db-check`. Если в `.env` изменены имена пользователя и базы, подставьте их в команду `psql`.

3. Скопируйте `config.ini.example` в локальный `config.ini`. В секции `[database]` установите `host = localhost`, `port = 5433`, `name = shoe_store`, `user = shoe_user` и пароль из `.env`. При изменении `POSTGRES_HOST_PORT` используйте тот же порт в `config.ini`. Сервис внутри Compose подключается к `db:5432`.

   ```powershell
   python main.py
   ```

4. Остановите сервисы командой `docker compose stop` и возобновите через `docker compose start`. Данные PostgreSQL хранятся в именованном томе `db_data`. Для переноса базы из практики № 12 используйте инструкцию ниже.

## Постоянное хранение и сети

Compose монтирует именованный том `db_data` в `/var/lib/postgresql/data`. Команда `docker compose stop` останавливает контейнеры. `docker compose down` удаляет контейнеры и сеть проекта, сохраняя именованный том. **При `docker compose down -v` том с данными удаляется.**

### Перенос базы из практики № 12

Снимите резервную копию, пока запущен контейнер со старой базой, до применения новой конфигурации Compose. Команды ниже рассчитаны на параметры по умолчанию. Если вы меняли имя базы или пользователя в `.env`, подставьте свои значения. Используйте свободное имя файла, если копия с таким именем уже существует.

```powershell
New-Item -ItemType Directory -Force backups
docker compose exec db pg_dump -U shoe_user -d shoe_store -f /tmp/shoe_store_before_volume.sql
docker compose cp db:/tmp/shoe_store_before_volume.sql ./backups/shoe_store_before_volume.sql
Get-Item ./backups/shoe_store_before_volume.sql | Select-Object Name, Length
Select-String -Path ./backups/shoe_store_before_volume.sql -Pattern '^-- PostgreSQL database dump complete$' -Quiet
```

Прежде чем отключать старый контейнер, убедитесь, что дамп имеет ненулевой размер, а проверка вернула `True`. Каталог `backups/` исключён из Git. После проверки резервной копии запустите Compose с новым томом.

```powershell
docker compose config --quiet
docker compose down
docker compose up --build -d
docker compose run --rm db-check
```

Перед восстановлением проверьте, что целевая база пуста (`таблиц=0`). Если таблицы уже есть, сохраните их и выясните, какой том подключён. Восстановление выполняется одной транзакцией.

```powershell
docker compose cp ./backups/shoe_store_before_volume.sql db:/tmp/restore.sql
docker compose exec db psql -X --single-transaction -v ON_ERROR_STOP=1 -U shoe_user -d shoe_store -f /tmp/restore.sql
docker compose run --rm db-check
```

### Проверка доступа

`db-check` обращается к `db:5432` по имени сервиса в сети `shoe-backend`. Приложение на хосте использует `localhost:5433`. Опубликованный порт привязан к `127.0.0.1`. Если меняли `POSTGRES_HOST_PORT`, укажите соответствующий порт в локальном `config.ini`.

```powershell
docker compose ps -a
docker compose port db 5432
docker compose run --rm db-check
docker volume ls
docker network ls
```

## Сборка ShoeStore.exe для Windows x64

Откройте PowerShell в корне проекта. Для Windows-сборки используется Windows-интерпретатор Python 3.10 с PyQt6 и PyInstaller.

```powershell
py -3.10 -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements-build.txt
.\.venv\Scripts\python.exe -m PyInstaller --noconfirm --clean ShoeStore.spec
.\.venv\Scripts\python.exe tools/package_release.py
```

Готовый каталог `dist/ShoeStore/` содержит `ShoeStore.exe` и `_internal/`. Файл `config.ini` хранится рядом с исполняемым файлом. Для установки из архива следуйте [INSTALL.md](INSTALL.md). Каталог PostgreSQL и порядок работы с Docker описаны выше.

## Структура репозитория
- `pics/` — изображения, логотип, иконка
- `tables/` — таблицы базы данных
- `ui/` — файлы настройки интерфейса
6. ER-диаграмма базы данных
    Таблицы:
    - товар
    - пользователи
    - заказы
    - пункты выдачи
## Автор
Леонова Марина, ПКС-42
