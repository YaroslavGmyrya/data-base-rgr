# Генерация датасетов

```
python3 -m venv .env
source .env/bin/activate
pip install Faker
python data_generator.py
```

Генерация может происходить долго (5-10 минут)

# Запуск контейнера

```
sudo docker compose up 
```

Эта команда подтягивает образ PGSQL, создает контейнер, создает бд, создает набор таблиц и заполняет их данными.

# Остановка с очисткой

```
sudo docker compose down -v
```