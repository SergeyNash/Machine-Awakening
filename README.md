# Machine Awakening · Pulse 1.1

[Скачать ROM для Super Nintendo](https://github.com/SergeyNash/Machine-Awakening/raw/main/roms/machine-awakening-v1.1.sfc) · [Протокол проверок](RELEASE.md) · [Первая версия с 14 комнатами](https://github.com/SergeyNash/Machine-Awakening/releases/tag/v1.0)

Механизмы играют вместе. Два щелчка предупреждают об ударе пресса, металлический акцент звучит при ударе, а шипение сопровождает подъём. Следите за лампой и проходите на зелёный. У каждой платформы свой регистр. Три восходящие ноты отмечают прибытие, после короткой остановки бас даёт сигнал к отправлению. Бирюзовая и янтарная дорожки показывают те же шесть долей цикла.

| Геймпад SNES | Действие |
|---|---|
| ← → | Движение. На платформе отпустите направление, чтобы ехать вместе с ней |
| B | Прыжок в любой момент с опоры |
| Y | Включить узел или сдвинуть ритм в CONDUCTOR |
| Start | Старт, пауза, продолжение или повтор после финала |

## Маршрут

| Комната | Задача |
|---|---|
| 01 SIGNAL | Прослушать цикл пресса, пройти под ним и перепрыгнуть разрыв |
| 02 TRANSFER | Сменить платформу в момент сближения. Если опоздали, дождаться следующего цикла |
| 03 COUNTER | Переждать удар на площадке HOLD между прессами, включить узел A |
| 04 CONDUCTOR | На стартовом берегу сдвигать янтарную партию кнопкой Y по одной доле. Совместить огни и пересесть |
| 05 PRESSURE | Выбрать момент схода с высокой платформы на короткий берег перед прессом |
| 06 CODA | Совместить пересадку с выходом под прессом, включить узел B и войти в дверь |

После ошибки робот возвращается в начало текущей комнаты. Ритм продолжает идти. Пауза останавливает механизмы и новые ноты. Финал — SYSTEM ONLINE. Повторный запуск сбрасывает оба узла.

## Запуск и сборка

В Recalbox скопируйте файл .sfc в `share/roms/snes/`, обновите список игр и выберите Super Nintendo. В отдельном эмуляторе откройте ROM напрямую. Для управления достаточно стандартного геймпада SNES.

Для сборки нужны [PVSnesLib 4.8.0](https://github.com/alekmaul/pvsneslib/releases/tag/4.8.0), GNU Make и Python 3. Укажите каталог, содержащий devkitsnes и pvsneslib.

```sh
export PVSNESLIB_HOME=/path/to/pvsneslib
make clean
make -j2
sha256sum machine-awakening.sfc
```

Игра написана на C. Геометрия комнат и оформление карт задаются в `tools/level.py`, тайлы и позы робота в `tools/draw_room.py`, семплы в `tools/sound.py`. Музыка и прессы используют общий цикл длиной 156 кадров на шесть долей, около 139 BPM при NTSC.

## Задачи версии 1.1

[Звук механизмов](https://github.com/SergeyNash/Machine-Awakening/issues/6) · [Три новые комнаты](https://github.com/SergeyNash/Machine-Awakening/issues/7) · [Сложность и маршрут](https://github.com/SergeyNash/Machine-Awakening/issues/8)

## План первого релиза

| Версия | Задача |
|---|---|
| v0.2a | [#1 Пресс и возрождение](https://github.com/SergeyNash/Machine-Awakening/issues/1) |
| v0.2b | [#2 Переправа и пульт](https://github.com/SergeyNash/Machine-Awakening/issues/2) |
| v0.3 | [#3 Три зоны и контрольная точка](https://github.com/SergeyNash/Machine-Awakening/issues/3) |
| v0.4 | [#4 Пиксель-арт, анимация и музыка](https://github.com/SergeyNash/Machine-Awakening/issues/4) |
| v1.0 | [#5 Проверка и выпуск](https://github.com/SergeyNash/Machine-Awakening/issues/5) |
