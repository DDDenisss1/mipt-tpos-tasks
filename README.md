# 🎓 mipt-tpos-tasks

> **Учебные задачи МФТИ по курсу «Технологии программирования и операционные системы»: Linux & Tmux, Docker, Ansible, CI/CD**
>
> ФПМИ МФТИ, 2026 | ДПО «Разработчик Big Data»

## 📚 О репозитории

Репозиторий содержит практические работы, выполненные
в рамках обучения в МФТИ.

Основные направления: Linux, контейнеризация,
автоматизация инфраструктуры, CI/CD и DevOps. Kubernetes — отдельная тема курса, решение пока не опубликовано.

## 📂 Выполненные задания

| № | Задание | Технологии |
|---|---|---|
| 01 | [Linux & Tmux](./01-linux%26tmux/) | Linux, Python, Bash, Tmux |
| 02 | [Docker](./02-docker/) | Docker, контейнеризация |
| 03 | [Ansible](./03-ansible/) | Ansible, Jinja2, nginx, cron, Docker |
| 04 | [GitLab CI/CD](./04-ci-cd/) | GitLab CI/CD, Docker, pytest, PySpark, DEB, RPM, Terraform, VirtualBox, Ansible |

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
