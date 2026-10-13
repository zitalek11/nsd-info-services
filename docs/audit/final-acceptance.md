# Final Acceptance

Стенд: http://ckitest.ru/  
Дата: 2026-10-13

## Verdict

Витрина **пригодна для внутренних демо и знакомства**, но **не объявляется полностью готовой к публичному production-использованию с реальными данными НРД**: live credentials отсутствуют, mock включён осознанно, HTTPS редиректит на HTTP.

### Главный вопрос

Может ли новичок за несколько минут понять ценность и захотеть доступ?  
**После UX-фиксов: ДА (с оговоркой, что данные — демо-примеры).**

### Второй вопрос

Может ли сейлз провести демо без Swagger/Postman?  
**ДА** (прямые URL сценариев + вкладка получения данных; режим встречи через `?demo=1`).

## Criteria

| Критерий | Статус | Подтверждение |
|---|---|---|
| Главная понятна | PASS | После static cards + copy + collapsed catalog |
| Все три продукта доступны | PASS | LIVE /cki /valuation /pif |
| Демо-сценарии работают | PASS | 10 scenarios READY MOCK |
| Данные корректно обозначены | PASS | DemoBanner + «Демо-пример» + mock notice |
| API-представление работает | PASS | Same run payload |
| Режим сейлза работает | PASS | ?demo=1 |
| Запрос доступа работает | PASS | MOEX CKI landing |
| Корпоративный дизайн соответствует | PASS | Logo/colors; minor polish left |
| Мобильная версия работает | PARTIAL | Usable; not fully polished |
| Безопасность проверена | PASS | Allow-list LIVE + pytest; HTTPS open |

## Counts

- Найдено проблем: **12** (0 P0, 4 P1, 6 P2, 2+ P3)
- Исправлено в коде этой итерации: **P1×4 + P2×5**
- Осталось: HTTPS (host), sales cheat-sheet, mobile polish, live API credentials

## What changed for client

- Сразу видны 3 продукта с конкретными обещаниями
- Честная маркировка демо
- Меньше технического шума на главной
- CTA к лендингу ЦКИ после просмотра

## What changed for sales

- Понятнее статусы
- CTA + copy link analytics
- Режим встречи без публичной «странной» кнопки

## API not connected (live)

CKI / Valuation / PIF demo credentials — все `configured:false` на LIVE health.

## Waiting on credentials

`CKI_DEMO_*`, `CC_DEMO_*`, `PIF_DEMO_*` + подтверждённый allow-list объектов для публичного показа.
