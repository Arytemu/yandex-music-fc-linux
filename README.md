# yandex-music-fc-linux

Неофициальный Linux-порт [F_ckCensor](https://github.com/S4YN3X/F_ckCensor) для десктопной Яндекс Музыки (`yandex-music` из pacman/AUR).

Официальная сборка F_ckCensor для Linux не выпускается, поэтому этот репозиторий ставит официальный `inject.js` из релиза F_ckCensor в пользовательскую копию приложения — **без root** и без изменения системного `/opt/yandex-music`.

## Что делает

- Копирует установленную Яндекс Музыку в `~/.local/share/yandex-music-fc/app`
- Скачивает официальный `inject.js` F_ckCensor (закреплён тег `v2.4.1`) и адаптирует его под Linux
- Вшивает скрипт в `resources/app.asar` копии (по тому же алгоритму, что `asarpatch.Build` из F_ckCensor)
- Переопределяет ярлык `~/.local/share/applications/yandexmusic.desktop` — запуск из меню открывает пропатченную копию

## Требования

- Linux x86_64
- Установленный пакет `yandex-music` (`/opt/yandex-music`)
- `python3`, `curl`

## Установка

```sh
git clone https://github.com/Arytemu/yandex-music-fc-linux.git
cd yandex-music-fc-linux
./install.sh
```

После установки запусти Яндекс Музыку из меню приложений. Лог патча: `~/.local/share/F_ckCensor/ym.log`.

## Обновление после обновления пакета yandex-music

```sh
~/.local/share/yandex-music-fc/update.sh
```

## Удаление

```sh
~/.local/share/yandex-music-fc/uninstall.sh
```

Системный `/opt/yandex-music` не изменяется.

## Ограничения

- Окна/трея F_ckCensor на Linux нет (он есть только в сборках для Windows/macOS), поэтому личная история, свои подмены через меню и отправка жалоб из окна недоступны. Основная подмена треков и метаданных из базы FckCensorData работает.
- Подмена работает автономно, пока запущена пропатченная Яндекс Музыка (в оригинале на Windows/macOS она активна, пока запущена программа F_ckCensor).
- После крупных обновлений Яндекс Музыки может потребоваться новая версия `inject.js` — обнови тег `FC_TAG` и переустанови.

## Благодарности

- [S4YN3X/F_ckCensor](https://github.com/S4YN3X/F_ckCensor) — оригинальный проект, `inject.js` и алгоритм патча ASAR (MIT)
- [FckCensorData](https://github.com/Hazzz895/FckCensorData) — база замен

## Лицензия

MIT, см. [LICENSE](LICENSE).
