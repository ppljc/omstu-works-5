# Гараж

Учебное веб-приложение для учёта транспортных средств и их обслуживания.

## Возможности

- добавление, редактирование и удаление ТС;
- поиск по марке, модели и VIN;
- фильтры по статусу и типу ТС;
- характеристики двигателя, кузова, массы и происхождения;
- загрузка и просмотр фотографий;
- история обслуживания с датой, пробегом и стоимостью;
- автоматическое обновление пробега после записи обслуживания;
- сумма расходов за период и диаграмма по месяцам.

## Технологии

- ASP.NET Core Web API, .NET 10;
- Entity Framework Core и PostgreSQL;
- React, Vite и Chart.js.

Архитектура обычная для небольшого CRUD-приложения: React обращается к REST API, контроллеры работают с базой через EF Core. Отдельные сервисы и репозитории не используются, потому что здесь они только усложнили бы код.

## Структура

```text
backend/Garage.Api/
  Controllers/       API для ТС, обслуживания, фото и отчёта
  Data/              контекст EF Core
  Models/            модели базы данных
frontend/
  src/components/    формы, список, фото, обслуживание и диаграмма
  src/App.jsx        основной экран
  src/api.js         запросы к API
database/
  init.sql           создание базы с нуля
  migration-*.sql    изменения для уже существующей базы
start.cmd            запуск обоих серверов
```

## Первый запуск

1. Установить .NET 10 SDK, Node.js и PostgreSQL.
2. Создать базу и таблицы:

```bash
psql -U postgres -c "CREATE DATABASE garage;"
psql -U postgres -d garage -f database/init.sql
```

3. Проверить строку подключения в `backend/Garage.Api/appsettings.json`.
4. Установить зависимости фронтенда:

```bash
cd frontend
npm install
```

5. Запустить `start.cmd` или открыть два терминала:

```bash
cd backend/Garage.Api
dotnet run
```

```bash
cd frontend
npm run dev
```

Приложение: `http://127.0.0.1:5173`
API: `http://localhost:5223`

Для существующей базы вместо повторного `init.sql` нужно один раз выполнить недостающие файлы `database/migration-*.sql` в порядке дат.

## Основные API-методы

| Метод | Адрес | Назначение |
|---|---|---|
| GET | `/api/cars?status=&type=&search=` | список с фильтрами |
| POST | `/api/cars` | добавить ТС |
| PUT | `/api/cars/{id}` | изменить ТС |
| DELETE | `/api/cars/{id}` | удалить ТС |
| GET/POST | `/api/cars/{carId}/services` | обслуживание |
| DELETE | `/api/services/{id}` | удалить запись обслуживания |
| GET/POST | `/api/cars/{carId}/photos` | фотографии |
| DELETE | `/api/photos/{id}` | удалить фотографию |
| GET | `/api/reports/expenses?carId=&from=&to=` | расходы по месяцам |

Примеры запросов находятся в `backend/Garage.Api/Garage.Api.http`.
