# 🚀 ДЗ #04: GitLab CI/CD — автоматизация доставки PySpark-приложения

## 📋 Описание проекта

В качестве основы для данного домашнего задания использовано
моё решение задачи №2 по Apache Spark из курса
«Хранилища и обработка больших данных» (ХОБОД), МФТИ.

Исходный код: https://github.com/DDDenisss1/mipt-big-data-tasks/tree/main/03-spark/task2

Проект адаптирован для автоматизированного тестирования,
сборки установочных пакетов и развёртывания средствами CI/CD.

Проект предназначен для поиска коллокаций в текстах
с использованием PySpark и метрики NPMI.

Программа выполняет:
- чтение статей в формате TSV;
- нормализацию текста;
- удаление стоп-слов;
- построение биграмм;
- подсчёт частот;
- расчёт NPMI;
- вывод до 39 биграмм с наибольшим значением NPMI.

## 🛠️ Технологический стек

- Python
- Apache Spark / PySpark
- pytest
- Git / GitLab CI/CD
- Docker / Docker Hub
- Bash / PowerShell
- DEB / RPM
- Terraform
- VirtualBox
- Ansible
- Linux: Ubuntu 24.04 и CentOS 7
- WSL Ubuntu 22.04

## 💡 Архитектура CI/CD

```mermaid
flowchart TD
    A[Push в dev] --> B[Unit-тесты Ubuntu и CentOS]
    C[MR dev → staging] --> D[Полное тестирование]
    E[MR staging → main] --> D
    F[Push в main] --> D
    D --> G[Сборка DEB]
    D --> H[Сборка RPM]
    G --> I[GitLab Artifacts]
    H --> I
    J[Terraform] --> K[Ubuntu VM]
    J --> L[CentOS VM]
    J --> M[Ansible Inventory]
    I --> N[Ansible]
    M --> N
    N --> K
    N --> L
```

## 📦 Структура проекта

```text
04-ci-cd/
├── ansible/
│   └── playbook.yml
├── docker/
│   ├── Dockerfile.ubuntu
│   └── Dockerfile.centos
├── packaging/
│   ├── build_deb.sh
│   └── build_rpm.sh
├── project/
│   ├── task2_df.py
│   ├── articles.tsv
│   └── stop_words.txt
├── terraform/
│   ├── main.tf
│   ├── apply.ps1
│   └── configure-ubuntu-network.sh
├── tests/
│   └── test_collocations.py
├── .ci.yml
├── .gitattributes
├── .gitignore
├── requirements.txt
├── README.md
└── LEARNINGS.md
```

## 📚 Зависимости

- Python 3.8 или 3.12 (проверенные версии)
- Java 11 или 17
- PySpark 3.5.3
- pytest 8.3.4

Установка Python-зависимостей:

```bash
python -m pip install -r requirements.txt
```

Все команды запуска приложения, тестирования и сборки
выполняются из директории `04-ci-cd`, если не указано иное.

## 🐳 Docker-образы

Подготовлены и опубликованы два Docker-образа:

- [wiki-spark-ubuntu:1.0](https://hub.docker.com/r/dddenisss111/wiki-spark-ubuntu)
- [wiki-spark-centos:1.0](https://hub.docker.com/r/dddenisss111/wiki-spark-centos)

Образы содержат Python, Java, PySpark, pytest
и необходимые инструменты сборки пакетов.

### Сборка Docker-образов

```bash
docker build -f docker/Dockerfile.ubuntu \
    -t wiki-spark-ubuntu:1.0 .

docker build -f docker/Dockerfile.centos \
    -t wiki-spark-centos:1.0 .
```

## 🚀 Запуск проекта

```bash
python project/task2_df.py \
    --articles project/articles.tsv \
    --stop-words project/stop_words.txt \
    --min-count 3
```

По умолчанию минимальная частота биграммы равна 500.
Для небольшого демонстрационного датасета используется значение 3.

## 🧪 Тестирование

```bash
python -m pytest tests/ -v
```

Тесты проверяют:
- построение и сортировку биграмм;
- фильтрацию по минимальной частоте;
- удаление стоп-слов;
- обработку отсутствия биграмм.

В публичной версии также проверяются границы статей, нормализация, некорректный порог и случай единственной различной биграммы (`P(a,b)=1`). Все **7 тестов** прошли на Ubuntu (Python 3.12) и CentOS 7 (Python 3.8) при повторной проверке портфолио. В исходной учебной версии успешно прошли 4 теста.

## 📦 Сборка пакетов

### Ubuntu — DEB

```bash
bash packaging/build_deb.sh
```

Результат:

```text
dist/wiki-collocations_1.0_all.deb
```

### CentOS — RPM

```bash
bash packaging/build_rpm.sh
```

Результат:

```text
dist/wiki-collocations-1.0-1.noarch.rpm
```

Сборка выполняется в соответствующих Linux-окружениях
с установленными инструментами пакетирования.

Готовые пакеты сохраняются в директории `dist/`.
Сборка выполняется во временном каталоге на файловой системе Linux,
чтобы права файлов в Windows/WSL bind mount не влияли на содержимое пакета.
Временный каталог автоматически удаляется после сборки.

## 🔄 GitLab CI/CD

Конфигурация пайплайна находится в файле `.ci.yml`.

### Правила запуска

| Событие | Тестирование | Сборка DEB и RPM |
|---|---|---|
| Push в dev | Да | Нет |
| MR из dev в staging | Да | Да |
| MR из staging в main | Да | Да |
| Push в main | Да | Да |

Собственные задачи пайплайна выполняются
в заранее подготовленных Docker-образах.

Пакеты DEB и RPM сохраняются в виде артефактов GitLab.

Компиляция приложения не требуется, поскольку оно написано на Python. Пайплайн не создаёт виртуальные машины: Terraform и Ansible запускаются отдельно на локальной инфраструктуре.

В ходе выполнения задания проверены сценарии:
- успешное прохождение unit-тестов;
- намеренное падение unit-теста;
- исправление ошибки и повторный запуск pipeline;
- тестирование и сборка пакетов при Merge Request;
- получение установочных пакетов из артефактов GitLab.

### Использование конфигурации CI/CD

Данный GitHub-репозиторий представляет собой публичную
портфолио-версию решения, выполненного в GitLab.

Для запуска пайплайна необходимо перенести содержимое
директории `04-ci-cd` в отдельный GitLab-проект
и указать `.ci.yml` в настройках CI/CD
как файл конфигурации пайплайна.

Конфигурация `.ci.yml` не является GitHub Actions workflow
и автоматически не запускается на GitHub.

## 🏗️ Terraform

Конфигурация Terraform находится в директории `terraform/`.

Для развёртывания используются:
- Terraform 1.12.2;
- VirtualBox;
- провайдер shekeriev/virtualbox 0.0.4;
- провайдер hashicorp/local;
- совместимые образы Ubuntu 24.04 и CentOS 7
  с VirtualBox Guest Additions.

Образы виртуальных машин не входят в репозиторий. Используйте изолированное учебное окружение, не создавайте VM с именами, которые уже заняты существующими машинами. При необходимости укажите параметры образов и Host-only адаптера.

Terraform создаёт две виртуальные машины:

| Машина | ОС | CPU | RAM |
|---|---|---|---|
| wiki-ubuntu | Ubuntu 24.04 | 1 | 2 ГБ |
| wiki-centos | CentOS 7 | 2 | 2 ГБ |

Для каждой машины используются два сетевых адаптера:
- NAT — доступ в интернет;
- Host-only — подключение через SSH.

Для Host-only сети должен быть включён DHCP.

### Настройка параметров Terraform

Пути к образам и название сетевого адаптера
вынесены в переменные:

| Переменная | Назначение |
|---|---|
| ubuntu_image | Путь к образу Ubuntu |
| centos_image | Путь к образу CentOS |
| host_interface | Название Host-only адаптера |

При необходимости параметры можно переопределить
через переменные окружения PowerShell.

Пример для образов, расположенных на один уровень выше
директории, предусмотренной настройками по умолчанию:

```powershell
cd terraform

$env:TF_VAR_ubuntu_image = "../../../../terraform-images/Ubuntu 24.04.box"
$env:TF_VAR_centos_image = "../../../../terraform-images/CentOS7.box"
$env:TF_VAR_host_interface = "VirtualBox Host-Only Ethernet Adapter"
```

Относительные пути необходимо адаптировать
под расположение образов на конкретном компьютере.

### Создание виртуальных машин

Из директории `terraform/` в PowerShell:

```powershell
terraform init
terraform validate
terraform plan
powershell -ExecutionPolicy Bypass -File .\apply.ps1
```

Скрипт `apply.ps1` запускает Terraform и автоматически
настраивает сетевой интерфейс Ubuntu через VirtualBox Guest Control.

После создания виртуальных машин Terraform получает их IP-адреса
и автоматически генерирует файл `ansible/inventory.ini`.

### Проверка инфраструктуры

```powershell
terraform output
terraform plan
```

### Удаление виртуальных машин

Перед удалением необходимо выключить виртуальные машины.

```powershell
VBoxManage controlvm wiki-ubuntu acpipowerbutton
VBoxManage controlvm wiki-centos acpipowerbutton
VBoxManage list runningvms
```

После завершения работы обеих машин:

```powershell
terraform destroy -parallelism=1
```

## ⚙️ Ansible

Конфигурация Ansible находится в директории `ansible/`.

Для запуска используется WSL Ubuntu 22.04 с установленными:
- ansible-core 2.16.14;
- sshpass.

Подключение к виртуальным машинам осуществляется через SSH
с использованием автоматически сгенерированного `inventory.ini`.

Учётные данные учебных виртуальных машин:
- пользователь: vagrant;
- пароль: vagrant.

Данные учётные записи предназначены исключительно
для изолированного учебного окружения.

Перед первым запуском Ansible необходимо подключиться
к каждой виртуальной машине через SSH и проверить ключ хоста.

### Проверка подключения

Из директории `04-ci-cd`:

```bash
ansible-inventory -i ansible/inventory.ini --graph

ansible all -i ansible/inventory.ini \
    -m raw -a "hostname" --ask-pass
```

### Развёртывание приложения

Playbook выполняет:
- настройку репозиториев CentOS Vault;
- установку системных зависимостей;
- установку Python и Java;
- скачивание пакетов DEB и RPM из артефактов GitLab;
- установку соответствующего пакета на каждую виртуальную машину;
- создание виртуального окружения Python;
- установку зависимостей Python;
- запуск приложения и вывод результата.

Для скачивания артефактов необходимо использовать
GitLab Access Token с доступом к API проекта.

```bash
export GITLAB_URL="https://gitlab.com"
export GITLAB_PROJECT="namespace/project"

read -rs -p "GitLab token: " GITLAB_TOKEN
export GITLAB_TOKEN
echo

ansible-playbook -i ansible/inventory.ini \
    ansible/playbook.yml --ask-pass

unset GITLAB_TOKEN GITLAB_URL GITLAB_PROJECT
```

Значение `namespace/project` необходимо заменить
путём к собственному GitLab-проекту.

По умолчанию артефакты скачиваются из ветки `main`.
При необходимости GitLab ref можно переопределить
через переменную `gitlab_ref`.

Приложение устанавливается в директорию `/opt/wiki-collocations`.

### Локальное тестирование Ansible

Для развёртывания без скачивания артефактов из GitLab
предусмотрена установка предварительно собранных
локальных пакетов из `dist/`.

```bash
ansible-playbook -i ansible/inventory.ini \
    ansible/playbook.yml --ask-pass \
    -e use_local_packages=true
```

## 💡 Особенности реализации

- Использование предварительно подготовленных Docker-образов.
- Разделение тестирования и сборки пакетов.
- Управление запуском pipeline через workflow и rules.
- Кроссплатформенная сборка DEB и RPM.
- Автоматическое создание инфраструктуры через Terraform.
- Автоматическая генерация Ansible inventory.
- Автоматическая настройка сети Ubuntu.
- Установка Python 3.8 на CentOS без замены системного Python.
- Проверка идемпотентности повторного развёртывания.
- Передача токена GitLab через переменную окружения.
- Исключение локальных файлов Terraform и Ansible из Git.

CentOS 7 используется для совместимости с учебным окружением.
Дистрибутив больше не поддерживается и не рекомендуется
для новых production-систем.

## ✅ Результаты

- Успешно пройдены unit-тесты на Ubuntu и CentOS.
- Собраны установочные пакеты DEB и RPM.
- Docker-образы опубликованы на Docker Hub.
- Проверены успешные и неуспешные сценарии GitLab CI/CD.
- Созданы две виртуальные машины через Terraform.
- Автоматизировано формирование Ansible inventory.
- Проверено развёртывание локальных пакетов и артефактов GitLab MR.
- Проверен повторный запуск Ansible без лишних изменений.
- Получена максимальная оценка за домашнее задание.

Публичная версия адаптирована для независимого использования.
При повторной проверке публичной версии успешно выполнены:

- `terraform validate` и `terraform plan`; изолированная копия конфигурации с отдельными именами VM создала две машины и inventory.
- По 7 unit-тестов в каждом Docker-образе, сборка DEB/RPM (включая Windows/WSL bind mount) и запуск установленных приложений.
- Развёртывание локальных пакетов на Ubuntu 24.04 и CentOS 7, одинаковый результат NPMI на обеих системах.
- Переустановка изменённых пакетов той же версии по SHA-256 и повторный запуск с `changed=0`, `failed=0`.

Скачивание артефактов текущей публичной версии из собственного GitLab-проекта отдельно не повторялось; в исходной учебной версии этот сценарий проверен. Инициализация Terraform с удалённым registry при повторной проверке не прошла из-за доступа к registry; использовались ранее установленные совместимые провайдеры.

## 🎓 Чему я научился

Подробное описание приобретённых навыков:
[LEARNINGS.md](LEARNINGS.md).

### 🔹 Обновление пакетов

Ansible сравнивает SHA-256 скачанного пакета с контрольной суммой последней
успешной установки. Это позволяет обновлять содержимое DEB/RPM даже без
изменения номера версии учебного пакета. Для RPM 4.11 в CentOS 7
при переустановке используются `--replacepkgs` и `--replacefiles`.
При неизменном пакете установка
пропускается.
