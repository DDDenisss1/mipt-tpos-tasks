# 🐳 ДЗ #02: Docker — Контейнеризация веб-приложения с БД

## 💡 Основная идея
Необходимо создать два образа и написать docker-compose файл, с помощью которых будут развернуты три связанных сервиса.

## 📋 Подробное описание
С помощью Docker Compose и Dockerfile необходимо создать 3 сервиса.
Все сервисы должны находиться в одной docker-сети типа user-defined bridge (не дефолтной!).

В сервисе-1 нужно использовать готовый образ, все сервисы должны называться так, как указано в графе Название сервиса.

### 🔹 Сервис-1. База данных
- Образ: mariadb
- Название сервиса: db
- Название базы данных: ServiceDB
- Название таблицы: data

В БД будут храниться данные для веб-приложения Сервиса-3.
Данные представляют собой два столбца:
- name (строковый)
- age (целочисленный)

### 🔹 Сервис-2. Скрипт для заполнения БД
- Образ: самодельный
- Название сервиса: filler

Сервис-2 дожидается, пока Сервис-1 запущен и готов принимать подключения, затем соединяется с ним по сети и заполняет БД набором данных.

**Примечания**
- Скрипт можно написать на любом языке — рекомендуется Python или Bash.
- Необходимо написать Dockerfile, с помощью которого можно собрать образ для контейнера Сервиса-2.
- Для проверки готовности Сервиса-1 рекомендуем использовать HealthCheck

**Требования**
- Набор данных представлен CSV-файлом data.csv с двумя колонками (name, age) и заголовком. Вы его создаёте сами
- Сервис-2 стартует после Сервиса-1, когда тот готов принимать запросы.
- Сервис-2 останавливается после заполнения БД.

### 🔹 Сервис-3. Управляющее приложение
- Образ: самодельный
- Название сервиса: web

Контейнер с веб-сервером, который может отдавать данные из Сервиса-1 по http-запросу.

**Примечания**
- Можете писать веб-сервер на любом языке и фреймворке, советуем Python и Flask.
- Нужно написать Dockerfile, с помощью которого можно собрать образ для контейнера Сервиса-3

**Требования**
- Веб-сервер должен запускаться после Сервиса-1 и Сервиса-2
- Веб-сервис соединяется с контейнером БД по сети, делает запрос, получает ответ и отдает данные в http ответе
- HTTP GET: `/`, `/data`, `/api/data`, `/get_data` — JSON со строками таблицы; `/health` — проверка доступности БД.
- Веб-сервер должен запускаться на порту 8000
- Контейнер с веб-сервером должен иметь проброшенный порт 8000:8000

## 🧪 Формат проверки
Проверяющий будет помещать рядом с вашим docker-compose.yaml собственный файл data.csv, собирать образы и запускать сервисы командой:

```bash
cp .env.example .env
# При необходимости измените значения для локального запуска.
docker compose up -d --build
```

После этого он:
- проверит логи контейнеров
- выполнит HTTP-запросы

В docker-compose.yaml должно быть прописано, что сервисы filler и web собираются при вызове команды проверки.

## 🧪 Локальная проверка

Выполняйте из каталога `02-docker`.

```bash
docker compose ps -a
docker compose logs filler
curl http://localhost:8000/data
curl http://localhost:8000/health
docker compose run --rm --no-deps filler
docker compose down
```

При повторном последовательном запуске filler для исходных пяти строк ожидается `5 rows, 0 new rows inserted`. Сценарий проверен в Docker Compose с MariaDB 11.4.

Шаблон `.env.example` содержит только демонстрационные значения.
Настоящий `.env` не добавляется в Git. Для повторного запуска данные
сохраняются в volume; для полного удаления учебной базы используйте
`docker compose down -v` (удаляет данные).


---

## 📕 Кэш docker registry
В исходном задании проверяющая инфраструктура использовала локальный кэширующий registry для обхода лимитов загрузки образов. Перед запуском тестов выполнялся pre-pull образов из Compose и Dockerfile. Ниже — исторический пример логики проверяющего, с условным именем registry; для локального запуска он не нужен.

```bash
# image pre-pull
if [ -f "docker-compose.yaml" ]; then
  DC_FILE="docker-compose.yaml"
else
  if [ -f "docker-compose.yml" ]; then
    DC_FILE="docker-compose.yml"
  else
    FAIL "Файл docker-compose.yaml(.yml) не найден в корне проекта"
    exit 1
  fi
fi

grep "image:" "${DC_FILE}" | grep -oE "[^ ]*" | tail -n1 > _images.txt || :
grep "dockerfile:" "${DC_FILE}" | grep -oE "[^ ]*" | tail -n1 > _dockerfiles_list.txt || :
find . -type f -name "Dockerfile" > _dockerfiles_list.txt

while read dockerfile; do
  grep "FROM" "${dockerfile}" | grep -oE "[^ ]*" | grep -v -e "FROM" -e "AS" -e -- | head -n1 >> _images.txt
done < _dockerfiles_list.txt
LOG "found images:"
cat _images.txt

while read image; do
  docker image pull registry-cache.example.invalid/${image} || :
done < _images.txt
```

**Исторический пример инициализации dind в изолированном CI-окружении** (не используйте Docker API без TLS вне изолированной учебной среды)
```yaml
image:
  name: docker:rc-dind
  entrypoint: [""]
  pull_policy: if-not-present

services:
  - name: docker:dind
    alias: dind

variables:
  DOCKER_TLS_CERTDIR: ""
  DOCKER_HOST: tcp://dind:2375
  DOCKER_DRIVER: overlay2
  CI_DEPENDENCY_PROXY_SERVER: registry-cache.example.invalid

  DOCKER_BUILDKIT: 1
  BUILDKIT_INLINE_CACHE: 1
  COMPOSE_DOCKER_CLI_BUILD: 1
```


[Подробное описание архитектуры](DESCRIPTION%20TASK.md) · [Чему я научился](LEARNINGS.md).
