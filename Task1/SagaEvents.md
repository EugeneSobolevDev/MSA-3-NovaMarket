| Этап                   | Тип события  | Название               |
|------------------------|--------------|------------------------|
| Создание заказа        | domain       | OrderCreated           |
| Резервирование товаров | domain       | StockReserved          |
| Ошибка резервирования  | failure      | StockReservationFailed |
| Оплата заказа          | domain       | PaymentSucceeded       |
| Ошибка оплаты          | failure      | PaymentFailed          |
| Возврат средств        | compensation | RefundSucceeded        |
| Создание доставки      | domain       | DeliveryCreated        |
| Ошибка доставки        | failure      | DeliveryCreationFailed |
| Уведомление            | domain       | NotificationSent       |