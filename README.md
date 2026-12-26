# 🎓 mipt-tpos-tasks

> **Учебные задачи МФТИ по курсу «Технологии программирования и операционные системы»: Linux & Tmux, Docker, Ansible, CI/CD**
>
> ФПМИ МФТИ, 2026 | ДПО «Разработчик Big Data»

[![Linux](https://img.shields.io/badge/Platform-Linux-blue)](https://www.kernel.org/)
[![Docker](https://img.shields.io/badge/Docker-Compose-2496ED)](https://www.docker.com/)
[![Ansible core](https://img.shields.io/badge/Ansible--core-2.16.14-red)](https://docs.ansible.com/)
[![Terraform](https://img.shields.io/badge/Terraform-IaC-844FBA)](https://www.terraform.io/)
[![GitLab CI](https://img.shields.io/badge/GitLab-CI%2FCD-FC6D26)](https://docs.gitlab.com/ci/)
[![PySpark](https://img.shields.io/badge/PySpark-3.5.3-orange)](https://spark.apache.org/)
[![pytest](https://img.shields.io/badge/pytest-8.3.4-green)](https://docs.pytest.org/)

## 📚 О репозитории

Репозиторий содержит практические работы, выполненные
в рамках обучения в МФТИ.

Основные направления: Linux, контейнеризация,
автоматизация инфраструктуры, CI/CD и DevOps. Kubernetes — отдельная тема курса, решение пока не опубликовано.

Версии Ansible Core, PySpark и pytest сверены с файлами зависимостей. Docker, Terraform и GitLab CI/CD обозначены как используемые технологии, без утверждения о текущем статусе пайплайна.

## 📂 Выполненные задания

| № | Задание | Технологии и результат |
|---|---|---|
| 01 | [Linux & Tmux](./01-linux%26tmux/) | Linux, Python, Bash, Tmux — CLI для управления HTTP-серверами, сбора и архивации логов |
| 02 | [Docker](./02-docker/) | Docker Compose, MariaDB, Flask — импорт CSV и HTTP API в трёх контейнерах |
| 03 | [Ansible](./03-ansible/) | Ansible, Jinja2, nginx, cron — идемпотентная настройка HTTP-сервиса на Ubuntu и CentOS |
| 04 | [GitLab CI/CD](./04-ci-cd/) | GitLab CI/CD, Docker, pytest, PySpark, DEB/RPM, Terraform, VirtualBox, Ansible — полный цикл доставки приложения |

## 🛠 Технологический стек

- Linux: Ubuntu, CentOS
- Bash, PowerShell
- Python, PySpark, pytest
- Git, GitLab, GitHub
- Docker, Docker Hub
- Ansible, Jinja2
- Terraform, HCL
- VirtualBox, SSH
- nginx, cron
- DEB, RPM
- CI/CD, Infrastructure as Code

## 🚀 Практические навыки

- Работа с Linux и командной строкой.
- Контейнеризация приложений.
- Автоматизация настройки Linux-сервисов.
- Разработка идемпотентных Ansible playbook и ролей.
- Автоматизированное тестирование приложений.
- Настройка GitLab CI/CD.
- Сборка установочных пакетов DEB и RPM.
- Управление инфраструктурой через Terraform.
- Автоматизация развёртывания приложений.

## 🔗 Другие учебные проекты

- [mipt-big-data-tasks](https://github.com/DDDenisss1/mipt-big-data-tasks) —
  практические работы по хранению и обработке больших данных.
- [mipt-ML-tasks](https://github.com/DDDenisss1/mipt-ML-tasks) —
  практические работы по машинному обучению.

## 🧪 Проверка решений

Для локальных тестов первых трёх заданий на Linux:

```bash
python -m pip install -r requirements-dev.txt
python -m pytest tests -q
```

Для Spark-тестов нужны Java и зависимости из `04-ci-cd/requirements.txt`.
Команды запуска и ограничения окружения описаны в [04-ci-cd](./04-ci-cd/)
и [tests](./tests/README.md).

## 📄 Использование материалов

Репозиторий содержит учебные решения и документацию для ознакомления. Отдельная открытая лицензия не заявлена; права на сторонние материалы принадлежат их правообладателям. Не выдавайте решения за собственные при сдаче учебных работ.
