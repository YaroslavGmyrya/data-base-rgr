import csv
import math
import os
import random
from datetime import date, datetime, timedelta

from faker import Faker

SEED = 42
OUT_DIR = "out"

SITES_PER_REGION = 1000
UE_COUNT = 20000
UE_MIN_HANDOVERS = 3
UE_MAX_HANDOVERS = 200
HISTORY_DAYS = 500
NEIGHBOR_SITES = 3

FAIL_PROB = 0.06
PING_PONG_PROB = 0.08
PING_PONG_WINDOW_S = 10

# True, if eci, pss_id, sss_id, n_prb are ordinary columns in your DB.
# False, if they are GENERATED columns (then they must not be in the CSV).
INCLUDE_DERIVED_COLUMNS = False

MCC = "250"
MNC = "01"

fake = Faker("ru_RU")
Faker.seed(SEED)
random.seed(SEED)

NOW = datetime.now().replace(microsecond=0)

REGIONS = [
    ("Москва", "MSK", "Europe/Moscow", 55.7558, 37.6173),
    ("Санкт-Петербург", "SPB", "Europe/Moscow", 59.9343, 30.3351),
    ("Новосибирск", "NSK", "Asia/Novosibirsk", 55.0084, 82.9357),
    ("Екатеринбург", "EKB", "Asia/Yekaterinburg", 56.8389, 60.6057),
    ("Казань", "KZN", "Europe/Moscow", 55.7961, 49.1064),
    ("Нижний Новгород", "NNV", "Europe/Moscow", 56.2965, 43.9361),
    ("Краснодар", "KRD", "Europe/Moscow", 45.0355, 38.9753),
    ("Владивосток", "VVO", "Asia/Vladivostok", 43.1155, 131.8855),
    ("Самара", "SAM", "Europe/Samara", 53.1959, 50.1002),
    ("Ростов-на-Дону", "ROV", "Europe/Moscow", 47.2357, 39.7015),
    ("Уфа", "UFA", "Asia/Yekaterinburg", 54.7388, 55.9721),
    ("Красноярск", "KRS", "Asia/Krasnoyarsk", 56.0153, 92.8932),
    ("Воронеж", "VOR", "Europe/Moscow", 51.6720, 39.1843),
    ("Пермь", "PRM", "Asia/Yekaterinburg", 58.0105, 56.2502),
    ("Волгоград", "VGG", "Europe/Volgograd", 48.7080, 44.5133),
    ("Челябинск", "CHL", "Asia/Yekaterinburg", 55.1644, 61.4368),
    ("Омск", "OMS", "Asia/Omsk", 54.9885, 73.3242),
    ("Саратов", "SAR", "Europe/Saratov", 51.5336, 46.0343),
    ("Тюмень", "TYU", "Asia/Yekaterinburg", 57.1522, 65.5272),
    ("Хабаровск", "KHV", "Asia/Vladivostok", 48.4802, 135.0719),
    ("Иркутск", "IRK", "Asia/Irkutsk", 52.2869, 104.3050),
    ("Калининград", "KGD", "Europe/Kaliningrad", 54.7104, 20.4522),
    ("Мурманск", "MMK", "Europe/Moscow", 68.9585, 33.0827),
    ("Сочи", "SOC", "Europe/Moscow", 43.5855, 39.7231),
    ("Ярославль", "YAR", "Europe/Moscow", 57.6261, 39.8845),
    ("Тула", "TUL", "Europe/Moscow", 54.1961, 37.6182),
    ("Ижевск", "IZH", "Europe/Samara", 56.8527, 53.2115),
    ("Барнаул", "BRN", "Asia/Barnaul", 53.3548, 83.7698),
    ("Томск", "TOM", "Asia/Tomsk", 56.4846, 84.9476),
    ("Оренбург", "ORE", "Asia/Yekaterinburg", 51.7682, 55.0969),
    ("Кемерово", "KEM", "Asia/Novokuznetsk", 55.3547, 86.0873),
    ("Якутск", "YKS", "Asia/Yakutsk", 62.0355, 129.6755),
    ("Петропавловск-Камчатский", "PKC", "Asia/Kamchatka", 53.0370, 158.6559),
    ("Ставрополь", "STV", "Europe/Moscow", 45.0448, 41.9691),
    ("Архангельск", "ARH", "Europe/Moscow", 64.5401, 40.5433),
    ("Липецк", "LIP", "Europe/Moscow", 52.6031, 39.5708),
    ("Рязань", "RZN", "Europe/Moscow", 54.6269, 39.6916),
    ("Астрахань", "AST", "Europe/Astrakhan", 46.3497, 48.0408),
    ("Махачкала", "MCX", "Europe/Moscow", 42.9849, 47.5047),
    ("Чита", "CHT", "Asia/Chita", 52.0339, 113.5010),
]

SITE_TYPES = ["macro", "micro", "pico", "indoor"]
SITE_TYPE_WEIGHTS = [70, 15, 5, 10]
TOWER_HEIGHT = {"macro": (20, 60), "micro": (8, 20), "pico": (3, 8), "indoor": (3, 10)}

# Values are illustrative, edit them as you like
MODEL_FIELDS = [
    "vendor", "model_name", "max_cells", "max_bandwidth_mhz", "supported_bands",
    "tx_antennas", "rx_antennas", "max_tx_power_dbm", "supports_ca",
    "max_dl_modulation", "release_3gpp",
]
MODEL_VALUES = [
    ("Huawei", "BTS3900", 6, 20.0, [3, 7, 20], 2, 2, 43.0, False, "64QAM", 9),
    ("Huawei", "BTS3900A", 6, 20.0, [1, 3, 7, 8, 20], 2, 2, 43.0, True, "64QAM", 10),
    ("Huawei", "DBS3900", 9, 20.0, [1, 3, 7, 8, 20], 2, 4, 46.0, True, "256QAM", 10),
    ("Huawei", "BTS5900", 12, 20.0, [1, 3, 7, 8, 20, 38, 40], 4, 4, 46.0, True, "256QAM", 13),
    ("Huawei", "DBS5900", 18, 20.0, [1, 3, 7, 8, 20, 38, 40], 4, 4, 46.0, True, "256QAM", 14),
    ("Ericsson", "RBS 6201", 6, 20.0, [3, 7, 8, 20], 2, 2, 43.0, False, "64QAM", 9),
    ("Ericsson", "RBS 6601", 6, 20.0, [3, 7, 20], 2, 2, 43.0, True, "64QAM", 10),
    ("Ericsson", "Baseband 5216", 9, 20.0, [1, 3, 7, 8, 20], 2, 4, 46.0, True, "256QAM", 11),
    ("Ericsson", "Baseband 6620", 12, 20.0, [1, 3, 7, 8, 20, 38], 4, 4, 46.0, True, "256QAM", 12),
    ("Ericsson", "Baseband 6630", 12, 20.0, [1, 3, 7, 8, 20, 38], 4, 4, 46.0, True, "256QAM", 13),
    ("Ericsson", "Baseband 6648", 24, 20.0, [1, 3, 7, 8, 20, 38, 40], 4, 4, 46.0, True, "1024QAM", 15),
    ("Nokia", "Flexi Multiradio BTS", 6, 20.0, [1, 3, 7, 8, 20], 2, 2, 43.0, True, "64QAM", 10),
    ("Nokia", "Flexi Multiradio 10", 6, 20.0, [3, 7, 8, 20], 2, 2, 43.0, True, "64QAM", 10),
    ("Nokia", "AirScale ASIA", 12, 20.0, [1, 3, 7, 8, 20, 38], 4, 4, 46.0, True, "256QAM", 13),
    ("Nokia", "AirScale ABIA", 12, 20.0, [1, 3, 7, 8, 20, 38, 40], 4, 4, 46.0, True, "256QAM", 14),
    ("ZTE", "ZXSDR B8200", 6, 20.0, [1, 3, 7, 8, 20], 2, 2, 43.0, True, "64QAM", 10),
    ("ZTE", "ZXSDR BS8922", 12, 20.0, [1, 3, 7, 8, 20, 38, 40], 4, 4, 46.0, True, "256QAM", 13),
    ("Samsung", "Digital Unit DU10", 6, 20.0, [1, 3, 7, 8, 20], 2, 2, 43.0, True, "256QAM", 11),
    ("Samsung", "Digital Unit DU20", 12, 20.0, [1, 3, 7, 8, 20, 38, 40], 4, 4, 46.0, True, "256QAM", 14),
]

SW_VERSIONS = {
    "Huawei": [
        "V100R013C10", "V100R014C10", "V100R015C00", "V100R015C10",
        "V100R016C00", "V100R016C10", "V100R017C00", "V100R017C10",
        "V100R018C10", "V100R019C10",
    ],
    "Ericsson": [
        "L16.A", "L17.Q1", "L17.Q3", "L18.Q1", "L18.Q3",
        "L19.Q1", "L19.Q4", "L20.Q2", "L20.Q4", "L21.Q1",
    ],
    "Nokia": [
        "FL16A", "FL17A", "FL17SP", "FL18A", "FL18SP",
        "FL19A", "FL20B", "21A", "21B", "22A",
    ],
    "ZTE": [
        "V3.20.20", "V3.30.10", "V3.30.40", "V3.40.10", "V3.40.20",
        "V3.50.10", "V4.00.10", "V4.10.10", "V4.20.10",
    ],
    "Samsung": [
        "19.A.0", "19.B.0", "20.A.0", "20.B.0",
        "21.A.0", "21.B.0", "22.A.0", "22.B.0",
    ],
}

ENODEB_STATUSES = ["active", "down", "maintenance", "planned"]
ENODEB_STATUS_WEIGHTS = [90, 3, 5, 2]

BANDS = {
    1: ("FDD", 300),
    2: ("FDD", 900),
    3: ("FDD", 1300),
    4: ("FDD", 2175),
    5: ("FDD", 2525),
    7: ("FDD", 3100),
    8: ("FDD", 3650),
    12: ("FDD", 5095),
    20: ("FDD", 6300),
    25: ("FDD", 8365),
    26: ("FDD", 8865),
    28: ("FDD", 9435),
    31: ("FDD", 9895),
    38: ("TDD", 38000),
    39: ("TDD", 38450),
    40: ("TDD", 39150),
    41: ("TDD", 40620),
    42: ("TDD", 42590),
    43: ("TDD", 44590),
    66: ("FDD", 66886),
    71: ("FDD", 68761),
}

BANDWIDTHS = [1.4, 3.0, 5.0, 10.0, 15.0, 20.0]
BANDWIDTH_WEIGHTS = {1.4: 1, 3.0: 1, 5.0: 3, 10.0: 4, 15.0: 2, 20.0: 4}
N_PRB = {1.4: 6, 3.0: 15, 5.0: 25, 10.0: 50, 15.0: 75, 20.0: 100}

CELL_STATUSES = ["on_air", "off", "test", "locked"]
CELL_STATUS_WEIGHTS = [90, 4, 3, 3]

FAIL_CAUSES = ["too_late", "too_early", "wrong_cell", "rlf"]

UE_PROFILE_FIELDS = [
    "vendor", "model", "release_3gpp", "lte_category_dl", "lte_category_ul",
    "max_dl_mimo_layers", "max_ul_mimo_layers", "ue_rx_antennas",
    "ca_max_dl_cc", "ca_max_ul_cc", "ca_max_agg_bw_dl_mhz", "ca_combos",
    "dl_max_modulation", "ul_max_modulation", "supported_bands", "supports_volte",
    "weight",
]

BANDS_ENTRY = [1, 3, 7, 8, 20, 38, 40]
BANDS_MID = [1, 3, 7, 8, 20, 28, 38, 40]
BANDS_FLAGSHIP = [1, 2, 3, 4, 5, 7, 8, 12, 20, 25, 26, 28, 38, 39, 40, 41, 66]
BANDS_IOT = [1, 3, 7, 8, 20, 28]

CA_2CC = ["CA_3A-7A", "CA_3A-20A", "CA_7A-20A"]
CA_3CC = CA_2CC + ["CA_1A-3A-7A", "CA_3A-7A-20A"]
CA_4CC = CA_3CC + ["CA_1A-3A-7A-20A", "CA_1A-3A-7A-28A"]
CA_5CC = CA_4CC + ["CA_1A-3A-7A-20A-28A"]

UE_PROFILE_VALUES = [
    # начальный уровень: Cat 4, 2x2, 64QAM, без CA
    ("Xiaomi", "Redmi 9A", 10, 4, 5, 2, 1, 2, 1, 1, 20, [],
     "64QAM", "16QAM", BANDS_ENTRY, False, 14),
    ("Samsung", "Galaxy A03", 10, 4, 5, 2, 1, 2, 1, 1, 20, [],
     "64QAM", "16QAM", BANDS_ENTRY, False, 6),
    ("Tecno", "Spark 10", 11, 4, 5, 2, 1, 2, 1, 1, 20, [],
     "64QAM", "16QAM", BANDS_ENTRY, True, 5),
    ("Infinix", "Hot 12", 11, 4, 5, 2, 1, 2, 1, 1, 20, [],
     "64QAM", "16QAM", BANDS_ENTRY, True, 4),

    # средний сегмент: Cat 6-7, 2 CC, 64QAM
    ("Samsung", "Galaxy A13", 11, 6, 5, 2, 1, 2, 2, 1, 40, CA_2CC,
     "64QAM", "16QAM", BANDS_MID, True, 18),
    ("Samsung", "Galaxy A23", 11, 6, 5, 2, 1, 2, 2, 1, 40, CA_2CC,
     "64QAM", "16QAM", BANDS_MID, True, 8),
    ("Realme", "C55", 12, 7, 7, 2, 1, 2, 2, 1, 40,
     ["CA_3A-7A", "CA_3A-20A"],
     "64QAM", "16QAM", BANDS_MID, True, 10),
    ("Xiaomi", "Redmi 10", 11, 7, 7, 2, 1, 2, 2, 1, 40, CA_2CC,
     "64QAM", "16QAM", BANDS_MID, True, 7),

    # выше среднего: Cat 12-13, 3 CC, 256QAM вниз
    ("Xiaomi", "Redmi Note 11", 12, 12, 13, 2, 1, 2, 3, 1, 60,
     ["CA_3A-7A", "CA_1A-3A-7A", "CA_3A-7A-20A"],
     "256QAM", "64QAM", BANDS_MID, True, 16),
    ("Xiaomi", "Redmi Note 12", 13, 13, 13, 2, 1, 2, 3, 1, 60, CA_3CC,
     "256QAM", "64QAM", BANDS_MID, True, 10),
    ("Realme", "10 Pro", 13, 12, 13, 2, 1, 2, 3, 1, 60, CA_3CC,
     "256QAM", "64QAM", BANDS_MID, True, 4),
    ("Samsung", "Galaxy A54", 13, 13, 13, 2, 1, 2, 3, 1, 60, CA_3CC,
     "256QAM", "64QAM", BANDS_MID, True, 9),
    ("Poco", "X5 Pro", 13, 13, 13, 2, 1, 2, 3, 1, 60, CA_3CC,
     "256QAM", "64QAM", BANDS_MID, True, 5),

    # флагманы: Cat 16-20, 4x4, 3-5 CC
    ("Apple", "iPhone 11", 13, 16, 13, 4, 1, 4, 3, 1, 60,
     ["CA_3A-7A", "CA_1A-3A-7A", "CA_3A-7A-20A"],
     "256QAM", "64QAM", BANDS_FLAGSHIP, True, 12),
    ("Apple", "iPhone 12", 14, 18, 13, 4, 1, 4, 4, 1, 80, CA_4CC,
     "256QAM", "64QAM", BANDS_FLAGSHIP, True, 9),
    ("Apple", "iPhone 13", 15, 18, 13, 4, 1, 4, 4, 1, 80, CA_4CC,
     "256QAM", "64QAM", BANDS_FLAGSHIP, True, 10),
    ("Apple", "iPhone 14", 15, 20, 13, 4, 1, 4, 5, 1, 100, CA_5CC,
     "256QAM", "64QAM", BANDS_FLAGSHIP, True, 8),
    ("Samsung", "Galaxy S21", 15, 20, 13, 4, 2, 4, 5, 2, 100, CA_5CC,
     "256QAM", "256QAM", BANDS_FLAGSHIP, True, 10),
    ("Samsung", "Galaxy S22", 15, 20, 13, 4, 2, 4, 5, 2, 100, CA_5CC,
     "256QAM", "256QAM", BANDS_FLAGSHIP, True, 8),
    ("Samsung", "Galaxy S23", 15, 20, 13, 4, 2, 4, 5, 2, 100, CA_5CC,
     "1024QAM", "256QAM", BANDS_FLAGSHIP, True, 6),
    ("Samsung", "Galaxy S24", 16, 20, 13, 4, 2, 4, 5, 2, 100, CA_5CC,
     "1024QAM", "256QAM", BANDS_FLAGSHIP, True, 4),
    ("Google", "Pixel 7", 15, 20, 13, 4, 1, 4, 4, 1, 80, CA_4CC,
     "256QAM", "64QAM", BANDS_FLAGSHIP, True, 4),
    ("Xiaomi", "13", 15, 20, 13, 4, 2, 4, 5, 2, 100, CA_5CC,
     "256QAM", "256QAM", BANDS_FLAGSHIP, True, 4),
    ("Huawei", "P30", 14, 20, 13, 4, 1, 4, 4, 1, 80, CA_4CC,
     "256QAM", "64QAM", BANDS_MID, True, 3),

    # CPE, роутеры, модемы, IoT
    ("Huawei", "B311 (CPE)", 9, 4, 5, 2, 1, 2, 1, 1, 20, [],
     "64QAM", "16QAM", BANDS_ENTRY, False, 5),
    ("Huawei", "B818 (CPE)", 13, 19, 13, 4, 1, 4, 4, 1, 80, CA_4CC,
     "256QAM", "64QAM", BANDS_MID, False, 2),
    ("ZTE", "MF920 (hotspot)", 10, 4, 5, 2, 1, 2, 1, 1, 20, [],
     "64QAM", "16QAM", BANDS_ENTRY, False, 3),
    ("Quectel", "EC25 (modem)", 10, 4, 3, 2, 1, 2, 1, 1, 20, [],
     "64QAM", "16QAM", BANDS_IOT, False, 4),
    ("Quectel", "EG91 (Cat 1)", 10, 1, 5, 1, 1, 2, 1, 1, 20, [],
     "64QAM", "16QAM", BANDS_IOT, False, 3),
    ("Sierra Wireless", "EM7565 (modem)", 13, 12, 13, 4, 1, 4, 3, 1, 60, CA_3CC,
     "256QAM", "64QAM", BANDS_MID, False, 2),
]

UE_PROFILES = [dict(zip(UE_PROFILE_FIELDS, values)) for values in UE_PROFILE_VALUES]
MODELS = [dict(zip(MODEL_FIELDS, values)) for values in MODEL_VALUES]

for m in MODELS:
    if m["release_3gpp"] >= 11:
        m["supported_bands"] = sorted(set(m["supported_bands"] + [28, 41]))
    if m["release_3gpp"] >= 13:
        m["supported_bands"] = sorted(set(m["supported_bands"] + [2, 5, 39, 42]))

HEADERS = {
    "region": ["region_id", "name", "code", "time_zone"],
    "site": [
        "site_id", "region_id", "site_code", "name", "address", "latitude",
        "longitude", "ground_elevation_m", "tower_height_m", "site_type",
        "commissioned_at",
    ],
    "equipment_model": ["model_id"] + MODEL_FIELDS,
    "enodeb": [
        "enodeb_id", "site_id", "model_id", "mcc", "mnc", "enb_id", "name",
        "serial_no", "ip_address", "sw_version", "status", "installed_at",
        "last_seen_at",
    ],
    "cell": [
        "cell_id", "enodeb_id", "local_cell_id", "pci", "earfcn_dl", "band",
        "duplex_mode", "bandwidth_mhz", "tac", "tx_antennas", "azimuth_deg",
        "mech_tilt_deg", "elec_tilt_deg", "tx_power_dbm", "status",
    ],
    "ue_device": [
        "ue_id", "imsi", "imei", "vendor", "model", "release_3gpp",
        "lte_category_dl", "lte_category_ul", "max_dl_mimo_layers",
        "max_ul_mimo_layers", "ue_rx_antennas", "ca_max_dl_cc", "ca_max_ul_cc",
        "ca_max_agg_bw_dl_mhz", "ca_combos", "dl_max_modulation",
        "ul_max_modulation", "supported_bands", "supports_volte",
    ],
    "handover_event": [
        "ho_id", "ue_id", "source_cell_id", "target_cell_id", "occurred_at",
        "ho_type", "interface", "trigger_event", "source_rsrp_dbm",
        "target_rsrp_dbm", "interruption_ms", "result", "failure_cause",
        "is_ping_pong",
    ],
}

if INCLUDE_DERIVED_COLUMNS:
    HEADERS["cell"] = HEADERS["cell"] + ["eci", "pss_id", "sss_id", "n_prb"]

TABLE_ORDER = [
    "region", "site", "equipment_model", "enodeb", "cell", "ue_device",
    "handover_event",
]


def fmt(value):
    if value is None:
        return ""
    if isinstance(value, bool):
        return "true" if value else "false"
    if isinstance(value, datetime):
        return value.strftime("%Y-%m-%d %H:%M:%S")
    if isinstance(value, date):
        return value.isoformat()
    if isinstance(value, list):
        return "{" + ",".join(str(x) for x in value) + "}"
    return value


def write_csv(table, rows):
    header = HEADERS[table]
    path = os.path.join(OUT_DIR, table + ".csv")
    with open(path, "w", newline="", encoding="utf-8") as f:
        writer = csv.writer(f)
        writer.writerow(header)
        for row in rows:
            writer.writerow([fmt(row[col]) for col in header])
    print(table, len(rows))


def write_load_script():
    lines = []
    for table in TABLE_ORDER:
        columns = ", ".join(HEADERS[table])
        lines.append("\\copy " + table + " (" + columns + ") FROM '" + table + ".csv' CSV HEADER")
    with open("02_insert_data.sql", "w", encoding="utf-8") as f:
        f.write("\n".join(lines) + "\n")


def haversine_km(lat1, lon1, lat2, lon2):
    p1 = math.radians(lat1)
    p2 = math.radians(lat2)
    dp = p2 - p1
    dl = math.radians(lon2 - lon1)
    a = math.sin(dp / 2) ** 2 + math.cos(p1) * math.cos(p2) * math.sin(dl / 2) ** 2
    return 6371 * 2 * math.asin(math.sqrt(a))


def clamp_rsrp(value):
    return round(min(max(value, -140), -44), 1)


def make_regions():
    rows = []
    for i, (name, code, tz, lat, lon) in enumerate(REGIONS, start=1):
        rows.append({
            "region_id": i,
            "name": name,
            "code": code,
            "time_zone": tz,
            "center_lat": lat,
            "center_lon": lon,
        })
    return rows


def make_sites(regions):
    rows = []
    site_id = 0
    for region in regions:
        for n in range(1, SITES_PER_REGION + 1):
            site_id += 1
            site_type = random.choices(SITE_TYPES, SITE_TYPE_WEIGHTS)[0]
            low, high = TOWER_HEIGHT[site_type]
            code = region["code"] + "-" + str(n).zfill(4)
            rows.append({
                "site_id": site_id,
                "region_id": region["region_id"],
                "site_code": code,
                "name": code + " " + fake.street_name(),
                "address": fake.address().replace("\n", ", "),
                "latitude": round(region["center_lat"] + random.uniform(-0.08, 0.08), 6),
                "longitude": round(region["center_lon"] + random.uniform(-0.14, 0.14), 6),
                "ground_elevation_m": round(random.uniform(5, 250), 1),
                "tower_height_m": round(random.uniform(low, high), 1),
                "site_type": site_type,
                "commissioned_at": fake.date_between(start_date="-10y", end_date="-1y"),
            })
    return rows


def make_models():
    rows = []
    for i, model in enumerate(MODELS, start=1):
        row = dict(model)
        row["model_id"] = i
        rows.append(row)
    return rows


def make_enodebs(sites, models):
    rows = []
    used_enb_ids = set()
    used_serials = set()
    enodeb_id = 0
    for site in sites:
        count = random.choices([1, 2], [75, 25])[0]
        for n in range(1, count + 1):
            enodeb_id += 1
            model = random.choice(models)

            enb_id = random.randint(1, 1048575)
            while enb_id in used_enb_ids:
                enb_id = random.randint(1, 1048575)
            used_enb_ids.add(enb_id)

            serial = fake.bothify(text="??#########").upper()
            while serial in used_serials:
                serial = fake.bothify(text="??#########").upper()
            used_serials.add(serial)

            status = random.choices(ENODEB_STATUSES, ENODEB_STATUS_WEIGHTS)[0]
            if status in ("active", "maintenance"):
                last_seen = NOW - timedelta(seconds=random.randint(0, 900))
            elif status == "down":
                last_seen = NOW - timedelta(hours=random.randint(1, 72))
            else:
                last_seen = None

            rows.append({
                "enodeb_id": enodeb_id,
                "site_id": site["site_id"],
                "model_id": model["model_id"],
                "mcc": MCC,
                "mnc": MNC,
                "enb_id": enb_id,
                "name": site["site_code"] + "-E" + str(n),
                "serial_no": serial,
                "ip_address": fake.ipv4_private(),
                "sw_version": random.choice(SW_VERSIONS[model["vendor"]]),
                "status": status,
                "installed_at": fake.date_between(start_date=site["commissioned_at"], end_date="today"),
                "last_seen_at": last_seen,
            })
    return rows


def make_cells(enodebs, sites, models):
    site_by_id = {s["site_id"]: s for s in sites}
    model_by_id = {m["model_id"]: m for m in models}
    rows = []
    cell_id = 0
    for enb in enodebs:
        site = site_by_id[enb["site_id"]]
        model = model_by_id[enb["model_id"]]

        if site["site_type"] in ("pico", "indoor"):
            sectors = 1
            max_carriers = 2
        else:
            sectors = 3
            max_carriers = 3
        max_carriers = min(max_carriers, model["max_cells"] // sectors)

        available = [b for b in model["supported_bands"] if b in BANDS]
        n_carriers = random.randint(1, max(1, min(max_carriers, len(available))))
        bands = random.sample(available, n_carriers)

        allowed_bw = [bw for bw in BANDWIDTHS if bw <= model["max_bandwidth_mhz"]]
        bw_weights = [BANDWIDTH_WEIGHTS[bw] for bw in allowed_bw]

        base_azimuth = random.randint(0, 119)
        local_id = 0

        for band in bands:
            pci_group = random.randint(0, 167)
            bandwidth = random.choices(allowed_bw, bw_weights)[0]
            duplex, earfcn = BANDS[band]

            for sector in range(sectors):
                if sectors == 3:
                    pci = 3 * pci_group + sector
                    azimuth = (base_azimuth + 120 * sector) % 360
                else:
                    pci = 3 * pci_group + random.randint(0, 2)
                    azimuth = 0

                if enb["status"] in ("down", "planned"):
                    status = "off"
                elif enb["status"] == "maintenance":
                    status = "locked"
                else:
                    status = random.choices(CELL_STATUSES, CELL_STATUS_WEIGHTS)[0]

                rows.append({
                    "cell_id": cell_id + 1,
                    "enodeb_id": enb["enodeb_id"],
                    "site_id": site["site_id"],
                    "local_cell_id": local_id,
                    "pci": pci,
                    "earfcn_dl": earfcn,
                    "band": band,
                    "duplex_mode": duplex,
                    "bandwidth_mhz": bandwidth,
                    "tac": 1000 + site["region_id"],
                    "tx_antennas": min(model["tx_antennas"], random.choice([2, 2, 4])),
                    "azimuth_deg": azimuth,
                    "mech_tilt_deg": round(random.uniform(0, 6) * 2) / 2,
                    "elec_tilt_deg": round(random.uniform(0, 8) * 2) / 2,
                    "tx_power_dbm": min(model["max_tx_power_dbm"], round(random.uniform(40, 46) * 2) / 2),
                    "status": status,
                    "eci": enb["enb_id"] * 256 + local_id,
                    "pss_id": pci % 3,
                    "sss_id": pci // 3,
                    "n_prb": N_PRB[bandwidth],
                })
                cell_id += 1
                local_id += 1
    return rows


def make_imei():
    digits = [int(x) for x in fake.numerify("##############")]
    total = 0
    for i, d in enumerate(reversed(digits)):
        if i % 2 == 0:
            d = d * 2
            if d > 9:
                d = d - 9
        total = total + d
    check = (10 - total % 10) % 10
    return "".join(str(x) for x in digits) + str(check)


def make_ues():
    rows = []
    used_imsi = set()
    weights = [p["weight"] for p in UE_PROFILES]
    for ue_id in range(1, UE_COUNT + 1):
        profile = random.choices(UE_PROFILES, weights)[0]

        imsi = MCC + MNC + fake.numerify("##########")
        while imsi in used_imsi:
            imsi = MCC + MNC + fake.numerify("##########")
        used_imsi.add(imsi)

        row = dict(profile)
        row["ue_id"] = ue_id
        row["imsi"] = imsi
        row["imei"] = make_imei()
        rows.append(row)
    return rows


def build_neighbors(sites, cells):
    on_air = [c for c in cells if c["status"] == "on_air"]

    cells_by_site = {}
    for c in on_air:
        cells_by_site.setdefault(c["site_id"], []).append(c)

    site_neighbors = {}
    for s in sites:
        distances = []
        for other in sites:
            if other["site_id"] != s["site_id"]:
                d = haversine_km(s["latitude"], s["longitude"], other["latitude"], other["longitude"])
                distances.append((d, other["site_id"]))
        distances.sort()
        nearest = [site_id for d, site_id in distances[:NEIGHBOR_SITES]]
        site_neighbors[s["site_id"]] = [s["site_id"]] + nearest

    neighbors = {}
    for c in on_air:
        pool = []
        for site_id in site_neighbors[c["site_id"]]:
            for other in cells_by_site.get(site_id, []):
                if other["cell_id"] != c["cell_id"]:
                    pool.append(other)
        neighbors[c["cell_id"]] = pool
    return on_air, neighbors


def make_handovers(ues, on_air, neighbors):
    start_cache = {}
    events = []

    for ue in ues:
        bands = ue["supported_bands"]
        key = tuple(bands)
        if key not in start_cache:
            start_cache[key] = [c for c in on_air if c["band"] in bands]
        starts = start_cache[key]
        if not starts:
            continue

        current = random.choice(starts)
        previous = None
        moved = False
        t = NOW - timedelta(seconds=random.uniform(5 * 86400, HISTORY_DAYS * 86400))

        for _ in range(random.randint(UE_MIN_HANDOVERS, UE_MAX_HANDOVERS)):
            ping_pong = False

            if moved and previous is not None and random.random() < PING_PONG_PROB:
                target = previous
                ping_pong = True
                t = t + timedelta(seconds=random.randint(1, PING_PONG_WINDOW_S))
            else:
                options = [c for c in neighbors[current["cell_id"]] if c["band"] in bands]
                if not options:
                    break
                weights = [3 if c["earfcn_dl"] == current["earfcn_dl"] else 1 for c in options]
                target = random.choices(options, weights)[0]
                t = t + timedelta(minutes=1 + random.expovariate(1 / 40))

            if t > NOW:
                break

            if target["earfcn_dl"] == current["earfcn_dl"]:
                ho_type = "intra_freq"
                trigger = random.choices(["A3", "load_balancing", "coverage"], [80, 10, 10])[0]
            else:
                ho_type = "inter_freq"
                trigger = random.choices(["A5", "load_balancing", "coverage"], [50, 30, 20])[0]

            if trigger == "coverage":
                source_rsrp = random.uniform(-124, -108)
            else:
                source_rsrp = random.uniform(-110, -85)
            if trigger == "load_balancing":
                target_rsrp = source_rsrp + random.uniform(-4, 6)
            else:
                target_rsrp = source_rsrp + random.uniform(2, 10)

            failed = (not ping_pong) and random.random() < FAIL_PROB
            if failed:
                result = "failed"
                cause = random.choices(FAIL_CAUSES, [35, 30, 15, 20])[0]
                interruption = random.randint(200, 1500)
            else:
                result = "success"
                cause = None
                interruption = random.randint(20, 60)
                if ho_type == "inter_freq":
                    interruption += 10

            if target["enodeb_id"] == current["enodeb_id"]:
                interface = None
            else:
                interface = random.choices(["X2", "S1"], [95, 5])[0]

            events.append({
                "ue_id": ue["ue_id"],
                "source_cell_id": current["cell_id"],
                "target_cell_id": target["cell_id"],
                "occurred_at": t,
                "ho_type": ho_type,
                "interface": interface,
                "trigger_event": trigger,
                "source_rsrp_dbm": clamp_rsrp(source_rsrp),
                "target_rsrp_dbm": clamp_rsrp(target_rsrp),
                "interruption_ms": interruption,
                "result": result,
                "failure_cause": cause,
                "is_ping_pong": ping_pong,
            })

            if failed:
                moved = False
            else:
                previous = current
                current = target
                moved = True

    events.sort(key=lambda e: e["occurred_at"])
    for i, event in enumerate(events, start=1):
        event["ho_id"] = i
    return events


def main():
    os.makedirs(OUT_DIR, exist_ok=True)

    regions = make_regions()
    sites = make_sites(regions)
    models = make_models()
    enodebs = make_enodebs(sites, models)
    cells = make_cells(enodebs, sites, models)
    ues = make_ues()
    on_air, neighbors = build_neighbors(sites, cells)
    handovers = make_handovers(ues, on_air, neighbors)

    write_csv("region", regions)
    write_csv("site", sites)
    write_csv("equipment_model", models)
    write_csv("enodeb", enodebs)
    write_csv("cell", cells)
    write_csv("ue_device", ues)
    write_csv("handover_event", handovers)
    write_load_script()
    print("done, files are in", OUT_DIR)


if __name__ == "__main__":
    main()