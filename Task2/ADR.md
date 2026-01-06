### <a name="_b7urdng99y53"></a>**Название задачи: Реализация функционала «Просмотр истории покупок»** 
### <a name="_hjk0fkfyohdk"></a>**Автор: Евгений Соболев**
### <a name="_uanumrh8zrui"></a>**Дата: 06.01.2026**
### <a name="_3bfxc9a45514"></a>**Функциональные требования**
Опишите здесь верхнеуровневые Use Cases. Их нужно оформить в виде таблицы с пошаговым описанием.

| № | Действующие лица или системы | Use Case                  | Описание                                                                                               |
|:-:|------------------------------|---------------------------|--------------------------------------------------------------------------------------------------------|
| 1 | Покупатель, Mobile App       | Просмотр списка заказов   | Покупатель видит все заказы: дата, итоговая сумма, способ доставки                                     |
| 2 | Покупатель, Mobile App       | Просмотр деталей заказа   | Покупатель выбирает заказ и видит товары, количество, цены, способ доставки и оплаты, финальный статус |
| 3 | Покупатель, Mobile App       | Скачивание чека           | Возможность скачать чек заказа                                                                         |
| 4 | Покупатель, Mobile App       | Оставление отзыва         | Возможность оставить отзыв о товаре                                                                    |
| 5 | Покупатель, Mobile App       | Повторный заказ           | Возможность заказать товары из прошлых заказов снова                                                   |

### <a name="_u8xz25hbrgql"></a>**Нефункциональные требования**
Опишите здесь нефункциональные требования и архитектурно значимые требования.

| № | Требование                                                                      |
|:-:|---------------------------------------------------------------------------------|
| 1 | Отклик интерфейса < 1 сек для 99,99% пользователей                              |
| 2 | Масштабируемость до десятков тысяч заказов в день                               |
| 3 | Надёжность данных: история заказов согласована с фактическим состоянием заказов |
| 4 | Отделение чтения истории заказов от основной Order DB для снижения нагрузки     |

### <a name="_qmphm5d6rvi3"></a>**Решение**
- Разделить операции истории заказов и создание и изменение самих заказов.
- Компоненты:
    - `OrderService` — основной сервис управления заказами, публикует события `OrderCreated`, `PaymentSucceeded`, `DeliveryCreated`, `OrderCancelled`.
    - `OrderHistoryService` — агрегирует события и строит read-model для истории заказов.
    - `OrderHistoryDB` — база данных read-model с агрегированными данными.
- Фронтенд запрашивает историю через API Gateway -> `OrderHistoryService`.
- CQRS обеспечивает:
    - быстрый отклик на запросы истории заказов;
    - возможность масштабировать чтение без нагрузки на основной OrderService;
    - консистентность данных через подписку на события.

### Диаграмма контейнеров
@startuml
!include https://raw.githubusercontent.com/plantuml-stdlib/C4-PlantUML/master/C4_Container.puml

Person(customer, "Покупатель", "Оформляет заказы и просматривает историю заказов")
Person(seller, "Продавец", "Обрабатывает заказы и отгрузки")

System_Boundary(novamarket, "NovaMarket Platform") {

    ' Frontend
    Container(mobileApp, "Mobile App", "iOS / Android, Каталог, корзина, оформление заказов, история заказов")
    Container(sellerWebApp, "Seller Web App", "Web (React), Кабинет продавца для заказов")

    ' Infrastructure
    Container(apiGateway, "API Gateway", "NGINX, Auth validation, rate-limit, routing, HTTPS")
    Container(authService, "Auth Service", "Java / Spring, Аутентификация и авторизация, выдача JWT")
    ContainerDb(userDb, "User DB", "PostgreSQL, Учетные записи, роли, refresh tokens")

    Container(notificationGateway, "Push Gateway", "Firebase / APNs, Push уведомления покупателям")
    Container(emailGateway, "Email Gateway", "SMTP, Email уведомления покупателям и продавцам")

    ' Core Backend
    Container(catalogService, "Catalog Service", "Java / Spring, Каталог товаров и витрина с актуальной доступностью")
    ContainerDb(catalogDb, "Product DB", "PostgreSQL, Товары, цены, описания и актуальная доступность (Read-Model)")

    Container(cartService, "Cart Service", "Java / Spring, Корзина пользователя")
    ContainerDb(cartDb, "Cart DB", "Redis, Временные данные корзины")

    Container(orderService, "Order Service", "Java / Spring, Заказы, статусы, Saga")
    ContainerDb(orderDb, "Order DB", "PostgreSQL, Заказы и статусы")

    Container(orderHistoryService, "Order History Service", "Java / Spring, Агрегирует события и строит read-model истории заказов")
    ContainerDb(orderHistoryDb, "Order History DB", "PostgreSQL, Агрегированные данные истории заказов")

    Container(storageService, "Storage Service", "Java / Spring, Остатки и резервирование товаров")
    ContainerDb(storageDb, "Storage DB", "PostgreSQL, Остатки товаров (Write-Model)")

    Container(paymentService, "Payment Service", "Java / Spring, Оплата")
    ContainerDb(paymentDb, "Payment DB", "PostgreSQL, Платёжные транзакции")

    Container(deliveryService, "Delivery Service", "Java / Spring, Доставка")
    ContainerDb(deliveryDb, "Delivery DB", "PostgreSQL, Заявки на доставку")

    Container(notificationService, "Notification Service", "Java / Spring, Управление уведомлениями (Push + Email)")

    Container(sellerService, "Seller Service", "Java / Spring, Работа продавца с заказами")
    ContainerDb(sellerReadDb, "Seller Read DB", "PostgreSQL, Заказы для продавцов")

    ' Event Topics
    Container(orderEvents, "Topic: Order Events", "Kafka Topic: OrderCreated, OrderConfirmed, OrderCancelled")
    Container(stockEvents, "Topic: Stock Events", "Kafka Topic: StockReserved, StockReleased, StockUpdated")
    Container(paymentEvents, "Topic: Payment Events", "Kafka Topic: PaymentSucceeded, PaymentFailed")
    Container(deliveryEvents, "Topic: Delivery Events", "Kafka Topic: DeliveryCreated, DeliveryStatusUpdated")
}

' External Systems
System_Ext(paymentGateway, "Payment Gateway", "Внешний платёжный провайдер")
System_Ext(logisticsProvider, "Logistics Provider", "Служба доставки")

Rel(paymentService, paymentGateway, "HTTPS / REST, выполняет платежи")
Rel(deliveryService, logisticsProvider, "HTTPS / REST, передает заявку на доставку")

' User rel
Rel(customer, mobileApp, "Использует")
Rel(seller, sellerWebApp, "Использует")
Rel(mobileApp, apiGateway, "HTTPS / REST, JWT")
Rel(sellerWebApp, apiGateway, "HTTPS / REST, JWT")
Rel(apiGateway, authService, "Сверяет учетные данные / генерирует JWT")
Rel(authService, userDb, "Читает/записывает учетные данные/роли")

Rel(apiGateway, catalogService, "Request with JWT")
Rel(apiGateway, cartService, "Request with JWT")
Rel(apiGateway, orderService, "Request with JWT")
Rel(apiGateway, orderHistoryService, "Request истории заказов с JWT")
Rel(apiGateway, sellerService, "Request with JWT")

' Push / Email Notifications
Rel(notificationService, notificationGateway, "Push уведомления покупателям")
Rel(notificationService, emailGateway, "Email уведомления покупателям и продавцам")

' Database
Rel(catalogService, catalogDb, "Reads/Writes")
Rel(cartService, cartDb, "Reads/Writes")
Rel(orderService, orderDb, "Reads/Writes")
Rel(orderHistoryService, orderHistoryDb, "Reads/Writes агрегированные данные истории заказов")
Rel(storageService, storageDb, "Reads/Writes")
Rel(paymentService, paymentDb, "Reads/Writes")
Rel(deliveryService, deliveryDb, "Reads/Writes")
Rel(sellerService, sellerReadDb, "Reads")

' Events
Rel(orderService, orderEvents, "Publishes")
Rel(orderEvents, storageService, "Consumed by")
Rel(orderEvents, paymentService, "Consumed by")
Rel(orderEvents, sellerService, "Consumed by (updates Seller Read DB)")
Rel(orderEvents, notificationService, "Consumed by (формирует Push и Email уведомления)")
Rel(orderEvents, orderHistoryService, "Consumed by (обновляет read-model истории заказов)")

Rel(storageService, stockEvents, "Publishes")
Rel(stockEvents, orderService, "Consumed by")
Rel(stockEvents, catalogService, "Updates Product Read-Model с актуальной наличием товара")

Rel(paymentService, paymentEvents, "Publishes")
Rel(paymentEvents, orderService, "Consumed by")
Rel(paymentEvents, orderHistoryService, "Consumed by (обновляет read-model истории заказов)")

Rel(deliveryService, deliveryEvents, "Publishes")
Rel(deliveryEvents, notificationService, "Consumed by (формирует Push и Email уведомления)")
Rel(deliveryEvents, sellerService, "Consumed by (обновление Seller Read DB)")
Rel(deliveryEvents, orderHistoryService, "Consumed by (обновляет read-model истории заказов)")

@enduml

### <a name="_bjrr7veeh80c"></a>**Альтернативы**
| Альтернатива      | Плюсы                                                                         | Минусы / риски                                                                                               |
|-------------------|-------------------------------------------------------------------------------|--------------------------------------------------------------------------------------------------------------|
| API Composition   | Легко собрать данные на лету, нет отдельной БД                                | При большом количестве заказов высокая нагрузка на OrderService. Медленный отклик, нестабильность интерфейса |
| Event Sourcing    | Полная история всех изменений, можно восстановить любой state                 | Сложность реализации, повышенные требования к хранилищу, сложная интеграция с фронтендом                     |

**Выбор:** CQRS + Read-Model, так как критично обеспечить быстрый отклик интерфейса и масштабируемость для большого числа заказов.

**Недостатки, ограничения, риски**
- Read-model обновляется асинхронно, возможна небольшая задержка отображения статусов заказов.
- Необходимо следить за консистентностью между OrderService и OrderHistoryService через события.
  - гарантировать доставку событий (например, Kafka с at-least-once delivery)
  - хранить последовательность событий и проверять их порядок
  - возможно делать дополнительные сверки между OrderService и OrderHistoryService для критичных операций.
- Появление новой логики отображения истории может потребовать изменения структуры read-model.  


