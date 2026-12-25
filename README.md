# Лабораторные работы и домашние задания

Репозиторий для лабораторных работ (ЛР) и домашних заданий (ДЗ). Здесь лежат
исходники, отчёты и **исходники диаграмм** - чтобы к любой работе можно было
вернуться и понять, что, зачем, куда и как делалось.

**Студент:** Мороз Н.В.  
**Группа:** ИСП11-51  
**Учебное заведение:** РИИ АлтГТУ  
**GitHub:** [@AqManos](https://github.com/AqManos)

> **Git ≠ GitHub.** Git - программа контроля версий, которая работает локально
> и не требует интернета. GitHub / GitLab / Bitbucket / GitVerse - веб-сервисы,
> где хранится удалённая копия репозитория. Git нужно устанавливать отдельно:
> <https://git-scm.com/downloads>

## Состав репозитория

```text
.
├── README.md                  # этот файл: что, зачем и как
├── .gitignore                 # что не попадает в репозиторий
├── .gitattributes             # нормализация переводов строк
├── .editorconfig              # единые настройки отступов и кодировки
├── docs/
│   ├── git-workflow.md        # как работать с Git, ветками и PR
│   └── code-style.md          # принципы чистого кода
├── labs/                      # лабораторные работы
│   ├── README.md              # оглавление лабораторных
│   ├── lab-01/
│   │   ├── README.md          # описание работы
│   │   ├── report/            # отчёт (docx / pdf / md)
│   │   ├── diagrams/          # исходники диаграмм (.drawio, .puml, .mmd)
│   │   └── src/               # код, если он есть в работе
│   ├── lab-02/
│   │   ├── README.md
│   │   ├── report/
│   │   ├── diagrams/
│   │   └── src/
│   ├── lab-03/
│   │   ├── README.md
│   │   ├── src/
│   │   └── data/
│   └── lab-04/
│       ├── README.md
│       └── tests/
├── homework/                  # домашние задания (сдаются через PR)
│   └── README.md
└── .github/
    └── pull_request_template.md
```

## Лабораторные работы

Оглавление и статусы ведутся в [`labs/README.md`](labs/README.md).
Краткая версия:

| №   | Папка                          | Тема     | Отчёт | Статус |
|-----|--------------------------------|----------|-------|--------|
| ЛР1 | [`labs/lab-01`](labs/lab-01)   | _тема_   | _ссылка_ |  |
| ЛР2 | [`labs/lab-02`](labs/lab-02)   | _тема_   | _ссылка_ |  |
| ЛР3 | [`labs/lab-03`](labs/lab-03)   | Дневник тренировок | [README](labs/lab-03/README.md) |  |
| ЛР4 | [`labs/lab-04`](labs/lab-04)   | Тесты к ЛР3 | [README](labs/lab-04/README.md) |  |


## Как оформить лабораторную

1. Создать папку `labs/lab-NN` (шаблон — `labs/lab-01`).
2. Заполнить `README.md`: цель, задание, что сделано, как запустить, выводы.
3. Положить отчёт в `report/`.
4. Положить **исходники** диаграмм в `diagrams/` — `.drawio`, `.puml`, `.mmd`,
   а не только экспортированные картинки. Если диаграмма менялась, рядом можно
   хранить версии «как было» и «как стало».
5. Код (если есть) — в `src/`.
6. Обновить таблицу в [`labs/README.md`](labs/README.md) и в этом файле.
7. Закоммитить в отдельной ветке. Для ДЗ — открыть Pull Request, для ЛР —
   уточнить у преподавателя, нужен ли PR или достаточно push в `main`.

## Работа с Git

Подробная шпаргалка — [`docs/git-workflow.md`](docs/git-workflow.md). Коротко:

```bash
# один раз: представиться
git config --global user.name "Имя Фамилия"
git config --global user.email "you@example.com"

# склонировать репозиторий
git clone <URL>
cd <папка-репозитория>

# перед началом работы — забрать свежие изменения
git pull

# новая задача — новая ветка
git switch -c lab-01

# цикл работы
git status
git add .
git commit -m "docs(lab-01): добавлен отчёт"
git push -u origin lab-01
```

## Полезные ссылки

- Git Book (на русском): <https://git-scm.com/book/ru/v2>
- Установка Git: <https://git-scm.com/downloads>
- «Чистый код» Роберта Мартина: <https://www.litres.ru/book/robert-s-martin/chistyy-kod-sozdanie-analiz-i-refaktoring-pdf-epub-70729888/>
- Статья о работе с Git: <https://habr.com/ru/companies/surfstudio/articles/973304/>
