# менеджер учётных данных

## описание
приложение для хранения учётных записей (website, login, password) с crud-операциями, логированием действий и графиком активности.

реализовано в двух вариантах:
- **веб-версия** — django + postgresql
- **десктоп-версия** — tkinter + sqlalchemy + postgresql

обе версии работают с **одной и той же базой данных** — изменения, сделанные в одной версии, сразу видны в другой.

## структура проекта
```
.
├── docker-compose.yml
├── web/                 # django-приложение
│   ├── config/
│   ├── main/
│   ├── Dockerfile
│   └── requirements.txt
├── desktop/             # tkinter-приложение
│   ├── services/        # бизнес-логика (не зависит от ui)
│   ├── ui/              # tkinter-интерфейс (легко заменить на pyqt)
│   ├── main.py
│   ├── Dockerfile
│   └── requirements.txt
└── README.md
```

## инструкции по запуску

### запуск всех сервисов через docker compose
```bash
sudo docker compose up --build
```
после запуска:
- веб-версия: http://localhost:8000
- десктоп-версия: откроется автоматически в контейнере `desktop`

### запуск десктопа отдельной командой (с пробросом дисплея)
```bash
sudo docker compose up -d db web
sudo docker run --rm -it \
  --name lr3_desktop \
  --network <имя_сети_compose>_default \
  -e DB_NAME=lr3 -e DB_USER=postgres -e DB_PASSWORD=1 -e DB_HOST=db -e DB_PORT=5432 \
  -e DISPLAY=$DISPLAY \
  -e WAYLAND_DISPLAY=$WAYLAND_DISPLAY \
  -e XDG_RUNTIME_DIR=/tmp/runtime \
  -v /tmp/.X11-unix:/tmp/.X11-unix:rw \
  -v ${XDG_RUNTIME_DIR}/${WAYLAND_DISPLAY}:/tmp/runtime/${WAYLAND_DISPLAY}:rw \
  lr3-desktop
```

### остановка
```bash
sudo docker compose down
```

## краткая справка

### функционал
- **добавление** новой записи (website, login, password)
- **обновление** существующей записи (выбор в таблице → редактирование полей → «обновить»)
- **удаление** записи (выбор в таблице → «удалить»)
- **логирование** всех действий (ADD / UPDATE / DELETE) с временем и id записи
- **график активности** — столбчатая диаграмма по типам действий

### архитектура десктопа
- `services/` — бизнес-логика и работа с бд (sqlalchemy). не знает про tkinter.
- `ui/` — интерфейс на tkinter. чтобы заменить на pyqt, достаточно переписать только этот пакет.

### исключения
- `RecordNotFoundError` — запись не найдена
- `InvalidRecordDataError` — некорректные данные (например, пустой пароль)

### общая база данных
и веб, и десктоп пишут в одни и те же таблицы:
- `main_credentials` — учётные записи
- `main_activitylog` — логи активности