-- 1. Список сущностей
-- Запрос 1. Список всех базовых станций (eNodeB)
SELECT
    enodeb_id,
    enb_id,
    name,
    ip_address,
    sw_version,
    status,
    installed_at
FROM public.enodeb
ORDER BY name;


-- Запрос 2. Список всех абонентских устройств (UE)
SELECT
    ue_id,
    imsi,
    vendor,
    model,
    lte_category_dl,
    supports_volte
FROM public.ue_device
ORDER BY vendor, model;


-- 2. Поиск по условию
-- Запрос 3. Поиск проблемных хэндоверов (пинг-понг или слабый сигнал < -110 dBm)
SELECT
    ho_id,
    ue_id,
    source_cell_id,
    target_cell_id,
    occurred_at,
    target_rsrp_dbm,
    result,
    is_ping_pong
FROM public.handover
WHERE is_ping_pong = TRUE
   OR target_rsrp_dbm < -110
ORDER BY occurred_at DESC;


-- Запрос 4. Поиск активных сот (on_air) с полосой >= 10 МГц и мощностью >= 40 dBm
SELECT
    cell_id,
    enodeb_id,
    local_cell_id,
    pci,
    band,
    bandwidth_mhz,
    tx_power_dbm,
    status
FROM public.cell
WHERE status = 'on_air'
  AND bandwidth_mhz >= 10
  AND tx_power_dbm >= 40
ORDER BY cell_id;



-- 3. Агрегация данных
-- Запрос 5. Статистика сот по статусам и диапазонам
SELECT
    status,
    band,
    COUNT(*) AS cell_count,
    ROUND(AVG(tx_power_dbm), 2) AS avg_power_dbm
FROM public.cell
GROUP BY status, band
ORDER BY band, cell_count DESC;


-- Запрос 6. Рейтинг производителей устройств по количеству хэндоверов
SELECT
    u.vendor,
    COUNT(h.ho_id) AS handover_count,
    ROUND(AVG(h.interruption_ms), 1) AS avg_interruption_ms
FROM public.ue_device u
JOIN public.handover h ON h.ue_id = u.ue_id
GROUP BY u.vendor
ORDER BY handover_count DESC;


-- 4. Сводные отчеты с использованием JOIN
-- Запрос 7. Сводный отчет: регион + площадка + базовая станция
SELECT
    r.name AS region_name,
    s.site_code,
    s.name AS site_name,
    e.name AS enodeb_name,
    e.sw_version,
    e.status
FROM public.enodeb e
JOIN public.site s ON s.site_id = e.site_id
JOIN public.region r ON r.region_id = s.region_id
ORDER BY r.name, s.site_code;


-- Запрос 8. Отчет по хэндоверам: устройство + событие переключения + целевая сота
SELECT
    h.ho_id,
    h.occurred_at,
    u.imsi,
    u.model AS ue_model,
    c.cell_id AS target_cell_id,
    c.pci AS target_pci,
    c.band AS target_band,
    h.ho_type,
    h.result
FROM public.handover h
JOIN public.ue_device u ON u.ue_id = h.ue_id
JOIN public.cell c ON c.cell_id = h.target_cell_id
ORDER BY h.occurred_at DESC
LIMIT 50;


-- 5. Аналитика по временным периодам
-- Запрос 9. Отчет по количеству хэндоверов по дням за 2026 год
SELECT
    DATE(occurred_at) AS ho_date,
    COUNT(*) AS total_handovers,
    ROUND(AVG(interruption_ms), 2) AS avg_interruption_ms
FROM public.handover
WHERE occurred_at BETWEEN '2026-01-01 00:00:00' AND '2026-12-31 23:59:59'
GROUP BY DATE(occurred_at)
ORDER BY ho_date;


-- Запрос 10. Выборка базовых станций, установленных за указанный интервал дат
SELECT
    s.site_code,
    s.name AS site_name,
    e.name AS enodeb_name,
    e.installed_at
FROM public.enodeb e
JOIN public.site s ON s.site_id = e.site_id
WHERE e.installed_at BETWEEN '2020-01-01' AND '2026-12-31'
ORDER BY e.installed_at DESC;