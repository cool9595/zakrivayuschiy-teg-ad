# Закрывающий тег

Восемь карточек с CSS-фильтрами, анимированными SVG-сердцами и модальным окном.

Учебный проект Яндекс Практикума. HTML, CSS и JavaScript без сборки.

## Локальный запуск

В корне проекта выполните `python3 -m http.server 8000` и откройте [localhost:8000](http://localhost:8000/).

[Репозиторий проекта](https://github.com/cool9595/zakrivayuschiy-teg-ad)

## Браузерные проверки

Из корня проекта в виртуальном окружении Python 3.11:

```sh
python -m pip install -r requirements-test.txt
python -m playwright install chromium
python -m unittest discover -s tests -v
```

Тесты запускают временный сервер на свободном порту локального интерфейса.
Отдельно проверяются границы адаптивной вёрстки, загрузка шрифтов и изображений,
навигация с клавиатуры и чтение без JavaScript. Это не сравнение с макетом.
