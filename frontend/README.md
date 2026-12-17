# Клиент F1 Stats

React Router связывает экран со стабильным адресом. Год, фильтры каталога и вид отчёта сохраняются в параметрах ссылки. Vite собирает TypeScript-приложение и при локальной разработке проксирует запросы к FastAPI. В контейнере статику и запросы к `/api` обслуживает nginx. Браузерные сценарии написаны на Playwright. Общие команды запуска и тестов приведены в [README проекта](../README.md).

Rubik и IBM Plex Mono поставляются в пакетах Fontsource для работы с локальным архивом без внешних запросов. Лицензии шрифтов доступны в [public/licenses](public/licenses). Сборка записывает лицензии JavaScript-зависимостей в `licenses.txt`.

Обложка [archive-cover.webp](public/archive-cover.webp) создана встроенным ImageGen. Запрос для воспроизведения изображения сохранён ниже.

> Use case: photorealistic-natural. Asset type: wide editorial motorsport website cover photograph. Dynamic close front-side view of a single modern red open-wheel grand prix racing car banking down a racetrack at speed, nose aimed right, black slick tyres, a helmeted driver under the halo. Long horizontal cinematic 16:9 composition, car mostly in right half, room at left for a dark title overlay, speed-panning soft-focus trackside barriers and distant spectators under a cloudy sky, racing-red accents, deep charcoal, analog film grain, understated highlights and crisp metal. Pure photography with realistic scale, no typography, no watermark, no brand logos.
