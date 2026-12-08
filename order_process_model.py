
#!/usr/bin/env python3

from pytm import (
    TM, Actor, Server, Datastore, Dataflow, Boundary
)

# Создание модели угроз
tm = TM("Модель угроз: оформление заказа в интернет-магазине")
tm.description = "Упрощённая архитектура процесса онлайн-покупки"

# Границы доверия
internet = Boundary("Интернет (недоверенная зона)")
dmz = Boundary("DMZ")
internal_net = Boundary("Внутренняя сеть")
external_payment = Boundary("Внешний платёжный шлюз")

# Акторы и компоненты

# Клиент
customer = Actor("Клиент (браузер)")
customer.inBoundary = internet

# Веб-приложение
web_app = Server("Веб-приложение (Frontend)")
web_app.inBoundary = dmz
web_app.OS = "Linux"
web_app.isHardened = False

# API-шлюз
api_gateway = Server("API-шлюз")
api_gateway.inBoundary = internal_net

# Сервис заказов
order_service = Server("Сервис заказов")
order_service.inBoundary = internal_net

# Платёжный шлюз
payment_gateway = Server("Платёжный шлюз (внешний)")
payment_gateway.inBoundary = external_payment

# База данных заказов
order_db = Datastore("БД заказов (персональные данные)")
order_db.inBoundary = internal_net
order_db.isEncrypted = False
order_db.storesSensitiveData = True

# Хранилище сессий
session_store = Datastore("Хранилище сессий (Redis)")
session_store.inBoundary = internal_net

# Потоки данных

Dataflow(
    customer, web_app,
    "HTTP-запрос (поиск, корзина)",
    protocol="HTTPS"
)

Dataflow(
    web_app, api_gateway,
    "Вызов бизнес-логики",
    protocol="REST/HTTPS"
)

Dataflow(
    api_gateway, order_service,
    "Создание заказа",
    protocol="gRPC"
)

Dataflow(
    order_service, order_db,
    "Запись/чтение заказа",
    protocol="SQL"
)

Dataflow(
    order_service, payment_gateway,
    "Инициирование платежа",
    protocol="HTTPS"
)

Dataflow(
    web_app, session_store,
    "Проверка сессии",
    protocol="Redis"
)

# Обработка модели
tm.process()
