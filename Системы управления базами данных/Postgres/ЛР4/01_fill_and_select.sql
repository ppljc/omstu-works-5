-- ЛР4. Вставка, удаление и обновление данных.
-- Выполнять блоки последовательно в базе numismatics.

-- 1. Заполнение справочников сплавов и стран.
INSERT INTO public.alloys (alloy_id, alloy_title) OVERRIDING SYSTEM VALUE VALUES
    (1, 'Серебро'),
    (2, 'Золото'),
    (3, 'Медь'),
    (4, 'Медно-никелевый сплав'),
    (5, 'Биметалл');

INSERT INTO public.countries (country_id, country_title) OVERRIDING SYSTEM VALUE VALUES
    (1, 'Российская империя'),
    (2, 'СССР'),
    (3, 'Россия');

SELECT * FROM public.alloys ORDER BY alloy_id;
SELECT * FROM public.countries ORDER BY country_id;

-- 2. Заполнение справочников состояний, профессий и мест работы.
INSERT INTO public.conditions (condition_id, condition_title) OVERRIDING SYSTEM VALUE VALUES
    (1, 'Отличное'),
    (2, 'Хорошее'),
    (3, 'Удовлетворительное'),
    (4, 'Плохое');

INSERT INTO public.professions (profession_id, profession_title) OVERRIDING SYSTEM VALUE VALUES
    (1, 'Инженер'),
    (2, 'Преподаватель'),
    (3, 'Врач'),
    (4, 'Предприниматель'),
    (5, 'Студент');

INSERT INTO public.workplaces (workplace_id, workplace_title) OVERRIDING SYSTEM VALUE VALUES
    (1, 'Омский государственный технический университет'),
    (2, 'Омский завод транспортного машиностроения'),
    (3, 'Городская поликлиника'),
    (4, 'Частная практика'),
    (5, 'Не указано');

SELECT * FROM public.conditions ORDER BY condition_id;
SELECT * FROM public.professions ORDER BY profession_id;
SELECT * FROM public.workplaces ORDER BY workplace_id;

-- 3. Добавление коллекционеров.
INSERT INTO public.collectors (
    collector_id, collector_last_name, collector_first_name,
    collector_patronymic, collector_phone, collector_address,
    collector_profession_id, collector_workplace_id
) OVERRIDING SYSTEM VALUE VALUES
    (1, 'Петров', 'Александр', 'Иванович', '+79991112233', 'г. Омск, ул. Ленина, д. 10', 1, 2),
    (2, 'Иванов', 'Сергей', 'Петрович', '+79992223344', 'г. Омск, ул. Маркса, д. 25', 2, 1),
    (3, 'Сидоров', 'Михаил', 'Александрович', '+79993334455', 'г. Омск, ул. Гагарина, д. 7', 3, 3),
    (4, 'Кузнецов', 'Дмитрий', 'Сергеевич', '+79994445566', 'г. Омск, ул. Чокина, д. 14', 4, 4),
    (5, 'Смирнов', 'Андрей', 'Викторович', '+79995556677', 'г. Омск, ул. Нефтезаводская, д. 31', 5, 5);

SELECT * FROM public.collectors ORDER BY collector_id;

-- 4. Добавление монет в каталог.
INSERT INTO public.coins (
    coin_id, coin_title, coin_country_id, coin_year, coin_alloy_id,
    coin_mintage, coin_weight, coin_catalog_price, coin_history
) OVERRIDING SYSTEM VALUE VALUES
    (1, 'Рубль Екатерины II', 1, 1767, 1, 120000, 24.000, 95000.00, 'Серебряный рубль периода правления Екатерины II.'),
    (2, 'Рубль Александра I', 1, 1812, 1, 95000, 24.000, 78000.00, 'Серебряный рубль периода Отечественной войны 1812 года.'),
    (3, 'Рубль Николая II', 1, 1897, 1, 3200000, 20.000, 24000.00, 'Серебряный рубль с портретом Николая II.'),
    (4, 'Червонец Николая II', 1, 1899, 2, 180000, 8.600, 145000.00, 'Золотая монета номиналом 10 рублей.'),
    (5, '5 рублей Николая II', 1, 1900, 2, 450000, 4.300, 62000.00, 'Золотая монета Российской империи.'),
    (6, '10 копеек', 2, 1924, 1, 1500000, 1.800, 8500.00, 'Серебряная монета раннего советского периода.'),
    (7, 'Рубль', 2, 1924, 1, 280000, 20.000, 48000.00, 'Серебряный рубль с изображением рабочего и крестьянина.'),
    (8, '5 копеек', 2, 1930, 3, 8000000, 5.000, 3200.00, 'Медная монета СССР.'),
    (9, 'Рубль', 2, 1964, 4, 12000000, 7.500, 1800.00, 'Массовая монета советского периода.'),
    (10, '5 рублей', 2, 1991, 4, 2500000, 5.600, 4500.00, 'Монета позднего советского периода.'),
    (11, '10 рублей «55 лет Победы»', 3, 2000, 5, 10000000, 8.400, 1500.00, 'Юбилейная биметаллическая монета.');

SELECT * FROM public.coins ORDER BY coin_id;

-- 5. Формирование личных коллекций.
INSERT INTO public.collections (
    collector_id, coin_id, collection_quantity,
    collection_purchase_price, collection_condition_id,
    collection_acquisition_date
) VALUES
    (1, 3, 6, 148000.00, 1, '2024-03-18'),
    (1, 4, 3, 395000.00, 1, '2024-05-12'),
    (1, 5, 2, 115000.00, 2, '2024-07-21'),
    (2, 1, 1, 79000.00, 2, '2024-02-10'),
    (2, 4, 2, 260000.00, 1, '2024-06-08'),
    (3, 1, 1, 88000.00, 2, '2024-01-25'),
    (3, 2, 1, 71000.00, 2, '2024-04-17'),
    (3, 3, 3, 75000.00, 1, '2024-09-14'),
    (3, 5, 2, 110000.00, 2, '2024-11-06'),
    (4, 1, 1, 92000.00, 1, '2025-01-16'),
    (4, 3, 2, 51000.00, 2, '2025-02-19'),
    (5, 3, 4, 96000.00, 2, '2025-03-11'),
    (5, 4, 3, 410000.00, 1, '2025-08-23');

SELECT * FROM public.collections
ORDER BY collection_acquisition_date, collector_id, coin_id;

-- 6. Примеры исправления и удаления данных.
UPDATE public.coins
   SET coin_catalog_price = 25500.00
 WHERE coin_id = 3;

UPDATE public.collectors
   SET collector_phone = '+79990001122'
 WHERE collector_id = 5;

DELETE FROM public.collections
 WHERE collector_id = 5 AND coin_id = 4;

SELECT coin_id, coin_title, coin_catalog_price
  FROM public.coins WHERE coin_id = 3;
SELECT collector_id, collector_last_name, collector_phone
  FROM public.collectors WHERE collector_id = 5;
SELECT * FROM public.collections
 WHERE collector_id = 5 ORDER BY coin_id;
