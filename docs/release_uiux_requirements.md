# Результаты аудита SmartBudgetSite
## Согласованные решения, тексты RU/EN и условия передачи в разработку

**Редакция:** 4 ноября 2026 года; восстановленный аудит от 28 октября 2026 года сохранён, дополнен требованиями R47–R55.  
**Назначение:** передача в основной чат SmartBudgetSite для подготовки дорожной карты и последовательной реализации согласованных изменений.  
**Тип документа:** восстановленный результат UI/UX review; не отчёт о выполненной разработке и не акт готовности сайта к продажам.

## Active source, provenance and amendment precedence — 2026-11-04

This is the active detailed public UI/UX release requirements source. The complete
recovered `SmartBudgetSite_Audit_Results_2026-10-28.md` is retained below, including
its original R01–R46 register, approved RU/EN copy, conditional wording, images,
validation checklists, superseded decisions, open questions and full Refund Policy.
The register now runs through R55. R47–R55 and the amendment notes below record the
later owner instructions; they take precedence over older planning/status wording.
This is a requirements source, not an implementation report or a second backlog.

- Architecture documents continue to own domain/lifecycle rules; conflicts below
  require explicit decisions before affected implementation.
- `current_state.md` owns actual implementation and validation evidence;
  `release_readiness.md` owns release gates. Older audit observations do not undo
  newer verified repository evidence or establish current implementation status.
- The supplied 2026-10-29 refund-consent advisory is preserved once in
  [supporting research](history/SmartBudget_Refund_Consent_Checkout_Advisory_2026-10-29.md).
  Its legal assertions and proposed wording are research, not legal advice, final
  legal wording, implementation authority or proof of compliance. The advisory
  remains historical research and does not supersede the owner decision recorded
  below.
- Appendix A preserves the October 28 source. The [November 14 owner-approved
  publication candidate](#appendix-b--approved-refund-policy-publication-candidate)
  supersedes it. R49 and R51–R54, synchronization of FAQ, Checkout, email and
  operations and release-environment acceptance remain pre-sale requirements.
  The owner-approved initial MVP legal and market-risk assessment is complete
  (2026-12-04); no independent legal certification is claimed.
  See [R50](#r50--conditional-immediate-supply-consent) for the implementation
  deferral.
- R47 defines the approved RU/EN ActiveX guidance in §5.6.2. Its evidence
  section distinguishes owner-verified Excel 2021 and Microsoft 365 from the
  supported compatibility matrix.
- R48 records owner-complete workbook/Walkthrough/ZIP revisions. Replacement
  and artifact verification are complete in the dedicated review environment.
- Implementation status, completed mapping against `cd5190b` and the current
  next bounded sprint belong to
  [current state](current_state.md#release-uiux-implementation-mapping).

## Owner decision update — 2026-11-05

[D1–D6 are decision-complete](current_state.md#decision-dependencies).
Their approved rules supersede older audit positions on Landing pricing, public
contacts, standalone provider routing, refund/withdrawal/seller information,
purchase-email language, and updates/support. Commerce and consultation
architecture own the approved domain rules. Implementation and verification
remain tracked separately. Appendix A is preserved as the 2026-10-28 recovered
policy. A new synchronized owner-approved revision is required before paid
sales. The update records product and architecture approval.

## First-release sales model owner amendment — 2026-11-13

This amendment supersedes affected launch expectations in the original
register, RU/EN copy, validation checklists, D4 compatibility notes and
Appendix A. Earlier wording is retained for audit history. The approved
[commercial and refund architecture](architecture/commerce_and_delivery.md#first-release-sales-model-amendment)
governs implementation. See [current state](current_state.md#current-launch-constraint)
for implementation status and remaining validation.

| Existing requirements | First-release amendment |
| --- | --- |
| R02, R06, R10, R20–R23, R33–R34, R38–R39 | SmartBudget checkout is product-only. Consultations use standalone checkout with a separate Sale and payment, subject to capacity safeguards. Suppress bundle offers, add-on pricing and combined-order prompts on Landing, Buy, Checkout, Consultations and FAQ in RU/EN. Verify language switching for both public paths and server rejection of direct bundle submissions with the default-off flag. |
| R35, R40 and section 7.2 | Validate product-only and standalone consultation as the two new public paid journeys, with separate localized emails and appropriate protected access. Retain bundle rendering and fulfillment regression coverage and historical access. |
| R41–R44, R49–R54 and section 7.4 | Align the RU/EN policy, FAQ, Checkout and email with separate purchases and applicable consents. R42 full-Sale refunds and R53 request intake and follow-up are implemented locally. Production and live validation remain open, including review of requests received after the voluntary window. Exceptional or historical cases remain operator-controlled. Bundle item accounting is deferred. Customer rights remain in force. |
| R55 | First release excludes workbook activation expiry, DRM, mandatory post-purchase codes and remote disabling. |

Retain the original bundle copy and scenarios for historical support and
potential reactivation. Reactivation requires explicit owner approval and
provider, refund, regression and operational validation.
The [release gate](release_readiness.md#commerce-and-fulfillment-rel-001)
also requires Product Refund Rate from authoritative production records,
excluding consultation-only refunds and using the documented commercial
launch cutoff to exclude pre-release test payments and their refunds.

## Refund policy and seller disclosure amendment — 2026-11-14

The [approved policy candidate](#appendix-b--approved-refund-policy-publication-candidate)
and the updated architecture supersede earlier refund-policy and seller
disclosure instructions in the audit. R39 and R42 require verified booking
disposition before consultation refunds, with operator follow-up for failed
or uncertain cancellations. Apply R44's provider-neutral service targets
from policy §5. R49 and R50 retain the separate consent boundary where
applicable. R51 applies to separate public purchases. R53 requires durable
request intake and notifications. R54 public wording follows policy §6,
and R55's technical exclusions remain internal.

## R18 Products purchase CTA owner amendment — 2026-11-22

The owner approved UX-PROD-01 during Commercial UX Review. The SmartBudget card
in the catalogue at `/` has a primary **Купить SmartBudget** (RU) / **Buy SmartBudget**
(EN) link to `/products/smartbudget/buy`. The existing **Подробнее о
SmartBudget** (RU) / **Explore SmartBudget** (EN) link remains secondary and
leads to `/products/smartbudget`. Retain the approved description, Windows
compatibility line and localized system requirements link. Keep the card
price-free.

This supersedes the earlier R18 decision to omit a Buy CTA. The original
register and §5.3 copy below are retained for history. The amendment is within
UI/UX Polish under Functional Freeze and uses the existing product-only purchase
path. Acceptance covers both locales, keyboard focus and desktop/mobile layout.
See [Gate 3 acceptance](release_readiness.md#gate-3--smartbudgetsite-uiux-implementation-and-repeat-review).

## R32 Buy compatibility presentation owner amendment — 2026-11-22

The owner approved UX-BUY-01 during Commercial UX Review. On
`/products/smartbudget/buy`, retain the complete existing RU/EN **Важно перед
покупкой** / **Important Before Purchasing** disclosure and omit its final
**Полные системные требования** / **Full System Requirements** FAQ link.
Checkout retains the link. The standalone FAQ and other navigation continue
to follow their existing requirements.

This amendment applies only to the Buy presentation under Functional Freeze.
It supersedes the inclusion of the final link on Buy in §5.4 below.

## R32 compatibility disclosure readability amendment — 2026-11-22

The owner approved UX-BUY-02 as UI/UX Polish under Functional Freeze. On Buy
and Checkout, present the existing RU/EN compatibility copy in four paragraphs.
Cover supported Windows and Excel versions, VBA and ActiveX requirements,
unsupported Mac and web versions, and corporate security restrictions in that
order. Use semantic emphasis for the unsupported-platform sentence. Keep
paragraph spacing and line height readable at desktop and mobile widths. Under
UX-BUY-01, only Checkout shows the FAQ link within the shared disclosure.

## R32 Checkout compatibility link removal amendment — 2026-11-22

The owner approved UX-CHECK-01 during Commercial UX Review. Remove the
**Полные системные требования** / **Full System Requirements** link from product
Checkout in RU and EN. This supersedes the Checkout link retention in
UX-BUY-01 and UX-BUY-02. Buy and product Checkout display all four compatibility
paragraphs with semantic emphasis on the Mac and web restriction.

Products retains its system requirements link to the standalone FAQ. Checkout
retains the existing legal disclosures and links. This presentation amendment
is within UI/UX Polish under Functional Freeze.

## Consultations booking copy and unavailable notice amendment — 2026-11-22

The owner approved UX-CONS-01 for the public Consultations page under R06/R38.
Use the following copy under the existing booking heading in §5.7.2.
The standalone Checkout delivery hint uses the same translation.

**RU**

После подтверждения оплаты вы получите на указанный email письмо с инструкциями и защищённой ссылкой для записи. Перейдя по ссылке, вы сможете выбрать подходящие дату и время консультации из доступных вариантов.

**EN**

Once your payment is confirmed, you'll receive an email with booking instructions and a secure link. Follow the link to choose a suitable date and time from the available appointment slots.

When consultation checkout is unavailable, present the existing message in a
subtle light-gray notice with muted text, modest padding, rounded corners, a
restrained border and WCAG AA text contrast.

- RU — Оформление консультации сейчас недоступно.
- EN — Consultation checkout is currently unavailable.

This presentation amendment is within UI/UX Polish under Functional Freeze.
Gate 3 / R45 pre-deployment acceptance is complete. R39 production booking
validation remains open.

## Consultations mobile layout amendment — 2026-11-22

UX-CONS-02 centers the public Consultations heading on mobile. Use consistent
RU/EN typography so both headings wrap naturally to two lines at 390 px and
can wrap to more lines at 320 px. Use the regular left-aligned paragraph
styles for the introduction and explanatory text within the page gutters.
Keep the offer and booking sections distinct, and keep the offer heading
and card readable at 320 and 390 px. Center the text in the UX-CONS-01
unavailable notice on mobile while retaining its background, border, padding
and contrast. Preserve the RU/EN copy order and desktop presentation. This
layout work is within UI/UX Polish under Functional Freeze.

## R30 Consultations FAQ owner amendment — 2026-11-22

The owner approved the final RU/EN copy for the public Consultations FAQ.
Place its eight questions between Purchase and Delivery and Support and
Refunds. This amendment supersedes the historical draft in §5.6.4.
Refer customers to the Consultations page for the current standalone price.
Use the existing feedback form and support address for booking or rescheduling
difficulties. The rescheduling answer remains conditional on a link being
available in the confirmation. Live Calendly validation under R39 remains open.

### RU — Консультации

#### 1. По каким вопросам можно получить консультацию?

Консультация поможет разобраться в SmartBudget, настроить финансовую модель под вашу ситуацию и научиться использовать её для планирования и принятия решений.

Мы можем обсудить первоначальную настройку, планирование доходов и расходов, финансовые обязательства, кредитные карты, резервы, прогнозы и анализ отклонений фактических показателей от плана.

Также можно обсудить более общие вопросы финансового планирования, моделирования и аналитики в пределах моей профессиональной компетенции.

#### 2. Нужно ли покупать SmartBudget, чтобы получить консультацию?

Нет. Консультацию можно приобрести отдельно, без покупки SmartBudget.

Сам SmartBudget рассчитан на самостоятельное использование и сопровождается подробным пошаговым руководством. Консультация — дополнительная услуга для тех, кто предпочитает персональную помощь или хочет подробнее разобраться в своей финансовой ситуации.

#### 3. Сколько стоит консультация?

Продолжительность индивидуальной консультации — 60 минут.

Актуальная стоимость указана на странице «Консультации». Консультация приобретается отдельно от SmartBudget.

#### 4. Как проходит консультация?

Консультация проводится индивидуально, в онлайн-формате, и длится 60 минут.

Мы можем обсудить ваши вопросы, разобрать финансовые расчёты и при необходимости использовать демонстрацию экрана для совместной работы со SmartBudget.

#### 5. Как записаться на консультацию после оплаты?

После подтверждения оплаты вы получите на указанный email письмо с инструкциями и защищённой ссылкой для записи.

Перейдя по ссылке, вы сможете выбрать подходящие дату и время консультации из доступных вариантов.

#### 6. Сколько времени даётся на запись?

Записаться на консультацию необходимо в течение 14 дней после подтверждения оплаты.

Это срок для выбора и бронирования времени, а не требование провести консультацию в течение этих 14 дней. Сама встреча может состояться позднее.

Если возникли сложности с записью или подходящих свободных слотов нет, воспользуйтесь формой обратной связи на сайте или напишите на support@neocitrix.com.

#### 7. Нужно ли готовиться к консультации?

Специальная подготовка не требуется, но полезно заранее сформулировать вопросы, которые вы хотите обсудить.

Если консультация касается SmartBudget, желательно иметь под рукой файл продукта и примеры расчётов или ситуаций, с которыми возникли сложности.

#### 8. Можно ли перенести консультацию на другое время?

Если в подтверждении записи доступна ссылка для переноса встречи, вы можете воспользоваться ею, чтобы выбрать другое свободное время.

Если ссылка отсутствует или возникли сложности с переносом, обратитесь в службу поддержки через форму обратной связи или по адресу support@neocitrix.com.

14-дневный срок относится к первоначальной записи, а не к дате проведения уже забронированной встречи.

### EN — Consultations

#### 1. What can I discuss during a consultation?

A consultation can help you understand SmartBudget, adapt your financial model to your circumstances, and use it more effectively for planning and decision-making.

Topics may include initial setup, income and expense planning, financial commitments, credit cards, reserves, forecasting, and analysing differences between planned and actual results.

We can also discuss broader financial planning, modelling, and analytics questions within my professional expertise.

#### 2. Do I need to purchase SmartBudget to book a consultation?

No. You can purchase a consultation separately without buying SmartBudget.

SmartBudget is designed for independent use and comes with a detailed step-by-step user guide. A consultation is an optional service for customers who prefer personalised assistance or want to explore their financial situation in greater detail.

#### 3. How much does a consultation cost?

Each individual consultation lasts 60 minutes.

The current price is displayed on the Consultations page. Consultations are purchased separately from SmartBudget.

#### 4. How are consultations conducted?

Consultations are individual online sessions lasting 60 minutes.

We can discuss your questions, review financial calculations, and use screen sharing when helpful to work through SmartBudget together.

#### 5. How do I book my consultation after payment?

Once your payment is confirmed, you'll receive an email with booking instructions and a secure link.

Follow the link to choose a suitable date and time from the available appointment slots.

#### 6. How long do I have to book my consultation?

You need to book your consultation within 14 days of payment confirmation.

This is the time available to select and book an appointment, not a requirement to attend the consultation within those 14 days. Your session may take place later.

If you have difficulty booking or cannot find a suitable available slot, please use the website's feedback form or email support@neocitrix.com.

#### 7. Do I need to prepare for the consultation?

No special preparation is required, but it helps to think about the questions you would like to discuss beforehand.

If your consultation concerns SmartBudget, having your workbook and relevant examples or calculations available can make the session more productive.

#### 8. Can I reschedule my consultation?

If your booking confirmation includes a rescheduling link, you can use it to select another available time.

If the link is unavailable or you experience difficulties rescheduling, please contact support through the feedback form or at support@neocitrix.com.

The 14-day booking window applies to your initial booking, not the date of an already scheduled appointment.

## Landing mobile presentation amendment — 2026-11-22

UX-LAND-01 centers the primary Landing headings and reduces their font size
to 23 px for H1 and 21 px for H2 on mobile. Keep subheadings and body copy
left-aligned. Keep the Russian practical-section dash with the preceding
word. Give the purchase heading more space above the product title. The
final Buy CTA uses the available content width and centers its label.

The existing demonstration link uses the compact mobile labels
**Как работает SmartBudget** and **See how SmartBudget works** with a separate
down arrow. Keep its anchor, visible keyboard focus, touch target, and the
adjacent FAQ link.

Fit the savings chart to the mobile content width as an overview. Fit both
reconciliation screenshots to show all columns. On desktop, center the
equal-width pair within the main text column. Show more columns in the
wide PLAN and ACTUAL views at a reduced scale and preserve their local
keyboard panning. Keep every original-image link and aspect ratio. Preserve
the rest of the desktop presentation, the RU/EN wording and the catalog-owned
price. This work is within UI/UX Polish under Functional Freeze.

## Refund Request form presentation amendment — 2026-11-22

The owner approved UX-REFUND-01 for the existing bilingual `/refund-request`
form under Functional Freeze. Use a restrained, responsive card with
left-aligned headings (28 px desktop, 24 px mobile), labels, controls, help
text and feedback. Use full-width fields and a blue, full-width submit
button consistent with Feedback and Checkout. Keep hover and keyboard focus
visible. Scope the styling to this page.

Show the following hint directly below the required purchase reference and
associate it with the field through `aria-describedby`.

- RU — Номер покупки указан в письме с подтверждением оплаты. Он начинается с PAY-.
- EN — You can find your purchase reference in the confirmation email sent after payment. It starts with PAY-.

Preserve the existing FAQ entry point, form copy, validation, submission
protections and refund processing. No new navigation or footer entry is
approved. Verify the initial form, validation and confirmation in RU/EN at
320, 390 and 1280 px, including keyboard focus, layout and download-page
regression coverage.

## Admin Review and public review entry amendments — 2026-11-23

- **UX-ADMIN-CAP-01.** On `/admin/consultation-offers`, show the outstanding
  consultation count as `outstanding / limit` and label new sales
  **Available** or **Unavailable**. Place the warning threshold and manual
  suspension state below in a compact row. Keep the English-only panel, the
  protected Suspend/Resume control, and fail-closed behavior when capacity is
  unknown. Existing capacity calculations and sales rules apply.
- **UX-ADMIN-NAV-01.** At the bottom of `/admin/refund-requests`, show
  **Back to admin dashboard** in both empty and populated lists. Keep
  pagination and refund request handling as approved.
- **UX-REVIEW-01 (R04, R27).** Add **Оставить отзыв** / **Leave a review**
  to the public footer alongside Feedback and support. Its destination is
  `/feedback?message_type=product_feedback`. Keep the selected review topic
  when switching languages. The general Feedback link retains the empty
  default topic. Only the existing purchase/download topic may resolve and
  retain a valid download support reference. Product reviews still require
  a qualifying purchase and the existing Admin publication decision.

These changes are within Functional Freeze. Production validation and the
remaining release gates stay open.

## Как пользоваться документом

1. Разделы 1–4 задают границы, действующие условия, историю пересмотров и реестр решений.
2. Раздел 5 содержит полные тексты для страниц, FAQ и писем. Это не конспект текстов.
3. Раздел 6 определяет материалы и демонстрационные сценарии для изображений.
4. Разделы 7–9 содержат проверки, открытые вопросы и порядок передачи в разработку.
5. Приложение А содержит полный сохранённый двуязычный текст политики отмены и возвратов.

При планировании связать каждую задачу с ID решения из раздела 4, текстовым блоком раздела 5, нужными изображениями и критерием приёмки. Редакторские обозначения в двойных фигурных скобках и служебные пояснения не выводить посетителю.

## 1. Источники, полнота и границы

### 1.1. Источники

| Код | Материал | Роль |
|---|---|---|
| A | «Копия чата.docx», 152 страницы | Первая копия: содержит сообщения владельца, замечания, подтверждения и поздние пересмотры; имеет выявленные пропуски |
| B | «Копия чата 2.docx», 220 страниц | Последовательно скопированные ответы; содержит полные ранее пропущенные тексты и последовательность редакций |
| C | SmartBudget_Refund_Policy_RU_EN_2026-10-28.md | Сохранённая полная политика для всей линейки, без домашнего адреса |
| D | SmartBudget_UIUX_Advisory_Handoff_2026-10-28.md | Прежний отчёт: использован для сверки покрытия тем, не как замена исходным текстам |

Номера страниц A/B относятся к извлечённому представлению соответствующих DOCX, а не к страницам исходного чата. Основные подтверждения приводятся по B; A дополняет их прямыми указаниями владельца. Ссылка на исходный разговор: https://chatgpt.com/share/6ae22104-2ca0-83ed-b6b2-cb0588923d0e.

Сопоставлены обе копии. Закрыты ранее выявленные пропуски: About RU/EN с последними поправками; блок прогноза денежных потоков; сверка остатков; практические условия использования; раннее обсуждение выбора версии и Checkout. Абсолютная идентичность обеих копий недоступному полному оригиналу не доказана. Изображения, интерактивные примеры и фактические адреса части ссылок не восстанавливаются автоматически из текста.

### 1.2. Статусы

- **Согласовано** — решение или текст подтверждены в переписке. Это не означает, что оно уже реализовано.
- **Согласовано с проверкой** — направление принято; публикация утверждений зависит от проверки реального процесса.
- **Редакционная сборка** — дословные утверждённые фрагменты объединены с последующими явно принятыми поправками. Изменения перечислены у соответствующего текста.
- **Не утверждено / проверить** — гипотеза, недостающая точная формулировка или незавершённый вопрос; не превращать автоматически в обязательную разработку.
- **Отменено / заменено** — ранний вариант, который не должен определять реализацию.

Приоритеты сохранены по смыслу исходного аудита: Critical — подтверждённый сбой оформления покупки; High — существенно для коммерческой готовности; Medium — улучшение понятности и согласованности; Low — полировка. Реестр использует новые стабильные ID R01–R55: старые UX-ID в обсуждении иногда повторно использовались для разных тем. Например, UX-LAND-06 обозначал проверку шрифта, затем разделение консультаций; UX-CHECK-03 менял смысл; UX-REF-03 в разных файлах означал контактные данные и проверку возвратов. При разработке ориентироваться на название и стабильный ID настоящего документа.

### 1.3. Границы аудита

Аудит касался публичного customer journey и коммерческой подачи. Исходный backend/release-readiness remediation описан в переписке как завершённый; dedicated public visual/UI/UX review оставался следующим pre-deployment gate. Финальные workbook и Walkthrough RU/EN считались готовыми; отдельный Product Description исключён из обязательного комплекта.

Проверялись прежде всего desktop-скриншоты и доступный текст страниц. Review-среда https://smartbudget-review.neocitrix.com работала read-only: публичные GET/HEAD доступны, Admin/API/download/booking ограничены, POST checkout заблокирован. Реальные покупки и оплаты в этом review не проводились. Полный mobile/accessibility review был отложен до обновления desktop с учётом мобильных ограничений уже при проектировании.

Настоящая работа восстанавливает решения; она не проверяет текущий main, настройки Calendly, доставку почты, реальные возвраты или актуальное законодательство. Исторические сведения о коде и праве ниже фиксируются как результаты прежнего обсуждения, а не как новая независимая проверка.

## 2. Действующие коммерческие и продуктовые условия

| Параметр | Принятое условие | Ограничение для реализации |
|---|---|---|
| Основная ценность | Оценивать финансовые последствия решений, прогнозировать и поддерживать достоверную модель | Не обещать автоматического выбора оптимального решения или поиска причины ошибки |
| Платформа релиза 1.0 | Windows 10/11; настольный Microsoft Excel 2019 или новее, включая Microsoft 365 для Windows | Возможность разрешить VBA и ActiveX обязательна; Mac и Excel для браузера не поддерживаются |
| Разрядность | 32- и 64-разрядный Excel указаны в матрице владельца | Проверить заявленную матрицу перед публикацией |
| Google Sheets | Не является поддерживаемой средой | Отражено в FAQ |
| Покупка | Разовая, без подписки; workbook и пошаговое руководство выбранного языка | Подробный Product Description не требуется |
| Использование | Приобретённой версией можно пользоваться бессрочно, включая бюджеты последующих лет | Это не обещание бесплатных будущих версий или вечной совместимости с будущим Excel |
| Новые релизы | Каждый новый релиз предлагается к покупке отдельно | Заменяет раннее «политика обновлений пока не определена» |
| RU/EN | Возможности одинаковы; различаются язык интерфейса и руководства, предложения/валюты/региональные цены | Язык интерфейса сайта и язык купленного продукта не смешивать |
| Получение файла | Email с защищённой ссылкой после подтверждения оплаты | Проверить весь реальный сценарий |
| Срок скачивания | 24 часа после подтверждения оплаты по умолчанию | Ранее выданные ссылки сохраняют исходный срок. Техническая временная ссылка на файл действует отдельно |
| Повторные попытки | Техническая защита выдачи файла; обсуждалось 3 попытки | Не выводить как лицензионное ограничение в FAQ; проверить прерванную загрузку |
| Запись на консультацию | 14 дней после покупки на выбор/бронирование слота | Сама встреча может состояться позже |
| Продолжительность | 60 минут, онлайн, демонстрация экрана | В позднем FAQ одинаковые формат и продолжительность для standalone и add-on |
| Назначение консультации | Практическая работа со SmartBudget; смежные вопросы в пределах компетенции | Add-on прежде всего первоначальная настройка; standalone доступна отдельно, в том числе прежним покупателям |
| Платформа встречи | Не подтверждена; основной кандидат Google Meet, предлагаемый резерв Teams | До проверки не публиковать ни один как окончательно выбранный сервис |
| Поддержка | support@neocitrix.com и официальная форма Feedback | Личные соцсети и мессенджеры не используются как альтернативный маршрут поддержки/покупки |

**Цены первого релиза, согласованные 2026-11-29. Источник значений в интерфейсе — каталог:**

| Предложение | RUB | EUR |
|---|---:|---:|
| SmartBudget Standard v1.0 | 2 990 ₽ | €35 |
| Самостоятельная консультация, 60 минут | 5 900 ₽ | €69 |

Все отображаемые цены получать из актуального каталога с учётом предложения, валюты и контекста языка. R51 исключает дополнительные консультации и комплекты из первого релиза. Изменение цены не требует ручной правки FAQ или маркетинговых текстов. [Условия первого релиза](architecture/commerce_and_delivery.md#smartbudget-10-launch-pricing-and-product-use-rights)

## 3. Последовательность решений и пересмотров

| Тема | Ранний вариант | Последнее действующее решение | Источник |
|---|---|---|---|
| Язык | Одиночное RU или кнопка целевого языка | Сегментированный RU/EN, активный выделен, нажать активный — без изменений; единый на публичных страницах | B 43–45, 74 |
| Checkout | Удалить переключатель либо исправить | Исправить и сохранить товар, валюту, консультацию; остаться на соответствующей странице | A 25–27; B 29–30, 43–45 |
| Консультация на Landing | Перенаправление в личный Telegram | Полностью убрать устаревший блок; только короткое упоминание add-on у покупки; standalone в отдельном разделе | B 21–22, 55–57, 64 |
| Цена | Рядом с главным CTA в Hero | Без цены в Hero; актуальная цена в коммерческом блоке после объяснения ценности | B 60–64 |
| Hero | «...когда денег может оказаться недостаточно» | Подзаголовок о влиянии решений на финансовую устойчивость; окончательные RU/EN сохранены | B 78–79 |
| About | Резюме с технологиями; затем первая полная биография | Финансы → BI/автоматизация → обучение разработке → SmartBudget; заменено начало, остальные разделы сохранены | B 113–122 |
| ACCA/FCCA | «ACCA (ранее FCCA)» | ACCA — квалификация; FCCA — ранее имевшийся статус Fellow | B 120–122 |
| Иллюстрации | Полные Excel-листы | Крупные фрагменты, реальные данные/расчёты, открытие полного изображения; RU/EN отдельно | B 59–60, 81–105 |
| PLAN → ACTUAL | Полная таблица / кризисный пример | Сокращённый реальный фрагмент Авг–Дек с октябрём текущим и обновляемым прогнозом; числа ориентировочные | B 89–99 |
| FAQ «Кому подходит» | Только влияние на будущие накопления | Влияние на финансовые возможности, покупки, кредит и выполнение обязательств | B 137–139 |
| Excel | Общая поддержка макросов; затем отдельный список 2021/2024/365 | Excel 2019+ для Windows; возможность включить VBA/ActiveX; явные ограничения до оплаты | B 140–156 |
| Срок скачивания | Предварительно 14 дней | 12 часов; 14 дней относятся к первичному бронированию консультации | A 93–99; B 163–167 |
| Три попытки | Указаны в FAQ | Исключены из публичного FAQ; оставить техническую защиту и проверить восстановление после сбоев | A 97–99; B 165–167 |
| Консультации | Общие финансовые консультации | В первую очередь помощь по SmartBudget, смежные вопросы возможны | B 128–132 |
| Видеосвязь | Microsoft Teams как согласованный формат | Подтверждение отложено: Google Meet кандидат, Teams возможный резерв; обязательное тестирование | B 176–184 |
| Feedback — проверка покупки | Подозрение на дефект | UX-FB-07 не подтверждён как дефект: POST блокировался review-средой | B 38–40 |
| Возвраты | Политика только для 1.0; обсуждались жёсткие запреты | Общая политика линейки, индивидуальное рассмотрение, техническая помощь, обязательные права сохраняются | B 188–213; C |
| Домашний адрес | Запрошен для публичной политики | Не публиковать; публично ФИО, Москва/Троицк и support; юридический вопрос оставлен открытым | A 137–143; B 208–213; C |

Не возвращать ранние варианты в реализацию только потому, что они раньше объявлялись согласованными. Для About требуется именно замена вступления, а не дублирование двух биографий.



## 4. Реестр окончательных решений

Статус всех строк ниже относится к решению, а не к реализации. Текущий статус кода основной проект устанавливает отдельно: уже реализовано / частично / требуется / неприменимо с обоснованием. Критерии проверки — редакционная операционализация согласованных требований для дорожной карты.

| ID / прежние UX-ID | Решение и требуемый результат | Приоритет / статус | Критерий приёмки | Источник |
|---|---|---|---|---|
| R01 · NAV-01, CHECK-06 | Единый сегментированный RU/EN. Обе области постоянно видны; активная выделена; это не dropdown и не ползунок. Нажатие активного языка ничего не меняет | High; согласовано | Одинаковый элемент на всех публичных страницах; понятное активное состояние и управление клавиатурой | B 43–45 |
| R02 · CHECK-06 | Исправить наблюдавшийся JSON `{"detail":"Currency is required"}` при смене языка Checkout. Сохранить выбранный продукт, валюту, консультацию и состояние заказа; смена интерфейса не меняет купленный язык продукта | Critical; согласовано | RU↔EN работает в обе стороны с add-on/без; цена и состав не меняются; Checkout не теряется | A 25–27; B 29–30, 43–45 |
| R03 · NAV-02/03 | Единый порядок меню RU/EN; сохранять язык при переходах; активный раздел — спокойный цвет/подчёркивание, различим не только цветом и доступен вспомогательным технологиям. Каталог — стартовая страница, подпись в шапке зависит от раздела | Medium / Low; согласовано | About, Products, Consultations имеют согласованные состояния; см. уточнение R03 ниже | B 68–74; решение владельца |
| R04 · LAND-02 | Убрать из публичного footer личные Telegram, WhatsApp, Facebook, VK, LinkedIn и личный email; официальный support, FAQ/Feedback, позднее ссылка политики | High; согласовано | Публичные RU/EN страницы не ведут в личные каналы поддержки; support ведёт в утверждённую форму/email | A 19–20; B 55, 203, 213 |
| R05 · LAND-01 | Полностью удалить прежний блок Need help setting it up for your life? с Message me on Telegram: заголовок, текст и CTA | High; согласовано | Устаревший блок отсутствует RU/EN; не переименован в другой личный канал | B 21–22 |
| R06 · CONS-01 | Отдельный пункт Консультации / Consultations рядом с Products; отдельная публичная страница; использовать существующую standalone-покупку | High; согласовано | Можно купить консультацию без начала покупки Excel-продукта; add-on сохраняется | B 55–57 |
| R07 · LAND-03/10 | Семь смысловых блоков Landing в согласованном порядке; фокус на прогнозе и последствиях, не каталоге функций Excel | High; согласовано | Полный порядок и тексты раздела 5.1; не обещаются автоматические решения за пользователя | B 48–51, 78–108 |
| R08 · LAND-05/16 | Hero без цены; цена и условия в заключительном коммерческом блоке; покупка ведёт на существующий выбор версии | High / Medium; согласовано | Цена видна до следующего экрана покупки, соответствует каталогу; понятный Buy SmartBudget | B 60–64, 106–108 |
| R09 · LAND-11 | Устойчивые модули Landing с возможностью менять версии, изображения, функции и предложения без полного перепроектирования | Medium; согласовано | Основной проект описывает простой способ сопровождения; CMS и новая backend-архитектура этим решением не предписаны | B 62–64 |
| R10 · LAND-06 | Не делать большой самостоятельный блок продажи консультаций на Landing. У покупки только короткое упоминание необязательного add-on | Medium; согласовано | Фокус на продукте; standalone доступна через отдельный раздел | B 64 |
| R11 · LAND-04/08 | Реальные релизные скриншоты, крупные читаемые фрагменты; возможность открыть оригинал; RU и EN не смешивать | High; согласовано | Материалы соответствуют разделу 6; детали доступны при увеличении, mobile не ломается | B 59–60, 81–105 |
| R12 · LAND-07 | Чередовать краткие объяснения и крупные изображения; широкие блоки для ключевых сценариев, малые карточки для второстепенных | Medium; согласовано | Нет монотонного ряда равнозначных серых карточек; сохранены спокойная палитра, типографика и читаемость | B 72–73 |
| R13 · LAND-12 | Демонстрация будущего расхода и предупреждения о дефиците; реальные расчёты, без заявления об автоматическом оптимальном решении | High; согласовано | Текст/подпись 5.1.3 и кадр по Walkthrough RU 25 / EN 23 | B 85–86 |
| R14 · LAND-13 | PLAN сохраняется как исходная база; ACTUAL соединяет прошлые фактические значения и пересматриваемый прогноз | High; согласовано | Текст/изображение не трактуют все чёрные значения как уже состоявшиеся операции | B 87–99 |
| R15 · LAND-14 | Сверка расчётных и реальных остатков; два кадра до/после; причина ошибки ищется пользователем | High; согласовано | Ненулевой Check → нулевой Check после исправления; без обещания автоматического поиска ошибки | B 99–102 |
| R16 · LAND-15 | Компактный блок четырёх практических преимуществ: Excel, локальные данные, разовая покупка, руководство | High; согласовано с поздним уточнением совместимости | Полный текст 5.1.6; требование Windows/VBA/ActiveX не потеряно | B 103–105, 148–154 |
| R17 · ABOUT-01/02 | Биография на `/about`, H1 — имя автора. Сохранить фото без увеличения и личный характер, три направления деятельности. Финансовая экспертиза → BI/разработка → история продукта → принципы. Левое выравнивание, без повторов | Medium; согласовано | Полная последняя редакция 5.2, локализованный заголовок вкладки по SEO-001, корректные ACCA/FCCA и обучение; проверить объём на mobile | B 2–5, 57–58, 113–122; решение владельца |
| R18 · PROD-01/02/03 | Компактная карточка, три результата: cash flow, резервы, актуальная модель; CTA Подробнее о SmartBudget / Explore SmartBudget; без цены | High / Medium; согласовано | Полные тексты 5.3; детали и изображения остаются на Landing; пометка Excel для Windows | B 65, 123–125, 148 |
| R19 · PROD-04 | Упростить вложенное серое обрамление карточки, сохранив визуальное отделение продукта от фона | Low; согласовано | Один выраженный уровень карточки, без лишнего вложенного обрамления | B 73–74 |
| R20 · BUY-01/02/05 | Две равноправные карточки Russian/English вместо технического Package RU/INT; одинаковые функции; убрать Recommended у INT; сохранить цены/способы оплаты/add-on | High / Medium; согласовано | Язык версии понятен, нет необоснованной иерархии; пояснение 5.5.1 | B 22–24, 45, 70–71 |
| R21 · BUY-03/04 | Рядом с add-on раскрыть назначение, 60 минут, онлайн-формат и запись после оплаты; стоимость и итог понятны | Medium; согласовано с проверкой платформы | Условия обоих предложений не смешиваются; точную платформу публиковать после теста | B 46, 66–67, 172–184 |
| R22 · CHECK-02/03/04/07 | Компактный Ваш заказ / Your order: продукт/язык/стоимость, add-on только при выборе, Total — главный акцент. Обычные значения нормальным начертанием, подписи спокойным серым. Порядок: заказ → итог → email → получение → оплата | Low; согласовано | Сохранены структура, выравнивание и размеры; нет регистрации, stepper и лишних панелей | B 24–27, 67–68, 71–72 |
| R23 · CHECK-01/05 | Под email объяснить защищённую ссылку для скачивания и инструкции записи при покупке консультации | High / Medium; согласовано с проверкой доставки | Текст 5.5.2 соответствует фактическому составу заказа; standalone не обещает выдачу workbook | B 45–46 |
| R24 · FB-01/02 | Синий primary Отправить на ширину формы; согласованный выбор файлов внутри upload-компонента | High / Medium; согласовано | Сохранены drag-and-drop, клавиатура, прикреплённые файлы и действующие ограничения (в review: 20 МБ/файл, до 5 файлов) | B 33–35, 53 |
| R25 · FB-03 | Пояснение о действиях после отправки; заметное понятное подтверждение; если нужен ответ — связь по email | Medium; согласовано | Текст 5.5.3; успех/ошибка понятны; необязательный email не становится обязательным без причины | B 65–66 |
| R26 · FB-05 | Категория Отзыв о SmartBudget (для покупателей) / SmartBudget review (customers only); General question доступен до покупки; проверку оплаченной покупки не менять | Medium; согласовано | Новичок может задать вопрос; отзыв по-прежнему требует подтверждённой покупки | B 38–40, 53–54 |
| R27 · FB-06 | Начальное состояние Выберите тему обращения / Select a topic, без предвыбранной Ошибки сайта; категория обязательна | Low; согласовано | Placeholder не отправляется как реальная категория; остальные правила формы сохранены | B 69–70 |
| R28 · REV-01 | Скрывать ссылку отзывов на Landing, пока нет опубликованных отзывов данного продукта; показывать после первого | Medium; согласовано | Страница и публикация сохраняются; никаких фиктивных отзывов/рейтингов | B 52–53 |
| R29 · REV-02 | Прямой адрес пустой страницы остаётся; одно нейтральное сообщение и возврат к SmartBudget | Low; согласовано | Тексты 5.5.4; нет повторяющихся сообщений и искусственных призывов | B 69 |
| R30 · FAQ-01/02/03 | Пять разделов FAQ, обычные заголовки и существующий аккордеон; RU Частые вопросы, EN Frequently Asked Questions; FAQ допустимо в меню | High / Medium / Low; согласовано | Все вопросы раздела 5.6 присутствуют; не дублируют руководство пользователя | B 54–55, 58, 70 |
| R31 · FAQ-04 | Сохранить четыре вопроса О SmartBudget, третий — с последним расширением о финансовых возможностях и планах | Medium; согласовано | Нет ранней узкой формулировки только о накоплениях | B 137–139 |
| R32 · COMP-01, FAQ-05/06 | Раскрывать совместимость до оплаты: Products, практические условия и покупка Landing, выбор версии, Checkout, FAQ. Excel 2019+ для Windows; возможность включить VBA/ActiveX; Mac/web и корпоративные блокировки | High; согласовано | Единый стандарт 5.4 и официальные ссылки Microsoft; ограничения не спрятаны только в FAQ | B 148–156; A 80–89 |
| R33 · FAQ-07 | Семь вопросов покупки: состав, доставка, бессрочность, следующий год, новые релизы отдельно, 24 часа, поддержка | High; согласовано | Ответ о сроке указывает 24 часа после подтверждения оплаты; рабочие ссылки Feedback/support | B 157–167 и решение владельца о сроке скачивания |
| R34 · FAQ-08 | Все публикуемые цены — из действующего каталога/БД, формат и валюта соответствуют предложению | High; согласовано | Изменение каталога отражается на Landing/выборе/консультациях/FAQ/Checkout без редактирования текста | A 99–101; B 170–175 |
| R35 · DL-01 | В purchase email сообщать о 24 часах на скачивание после подтверждения оплаты | High; согласовано | RU/EN письмо с продуктом содержит срок рядом со ссылкой; после покупки только консультации блока скачивания нет | B 165–167, 180 и решение владельца о сроке скачивания |
| R36 · DL-02 | Display the expiry in the browser timezone with an explicit offset and a server-rendered UTC fallback | Medium; owner decision 2026-11-13 | Verify RU/EN, fractional offsets, DST and download without JavaScript | B 166; see section 5.9 |
| R37 · DL-03 | Истечение ссылки не отменяет бессрочное использование продукта; заметная помощь, форма и reference заказа | High; согласовано | Сохраняются обращение/автозаполнение данных; проверены истечение и прерванная/повторная загрузка | B 166–167 |
| R38 · CONS-02/03/04/05/06 | Standalone и add-on: 60 минут, онлайн, работа с файлом и экраном; первое — отдельная покупка, второе — настройка вместе с продуктом; стоимость из каталога | High; согласовано с проверкой платформы | Страница 5.7 и карточки/FAQ соответствуют реальным предложениям | B 126–135, 172–184 |
| R39 · CONS-09/11/13/14/15 | Проверить Calendly: первичная запись, подтверждение/ссылка, перенос, отмена, новый слот/письмо; перенос после истечения первых 14 дней; определение и резерв платформы | High; согласовано как обязательная проверка | Полный сценарий 7.3; обещания публикуются после результата, не по наличию функции в документации сервиса | B 175–184 |
| R40 · CONS-10/12 | Локализовать purchase email; 14 дней на запись, 60 минут и дальнейшие шаги. Purchase email и Calendly confirmation — два этапа; название платформы только после проверки | High; согласовано с проверкой | Письма 5.8 соответствуют трём составам покупки; ссылки управления не обещаются в ещё не назначенной встрече | B 176–184 |
| R41 · FAQ-09, REF-01/02/06 | Отдельная политика RU/EN для всей линейки; FAQ, Checkout и Footer дают доступ до оплаты | High; согласовано по коммерческому содержанию | [Appendix B](#appendix-b--approved-refund-policy-publication-candidate) is the current owner-approved publication candidate. Appendix A is historical source material. Publication and release-environment acceptance requirements in section 8 remain open. | B 184–213; C |
| R42 · REF: mixed orders | Проверить ручной полный/частичный возврат через Lava.top, последствия для продукта и консультации, подтверждение покупателю; один возврат на транзакцию — ограничение провайдера, не отмена прав | High; согласовано с проверкой | Операционный сценарий подтверждён; непроведённая консультация при полном возврате отменена; частичный случай рассмотрен отдельно | A 116–122; B 188–203; C |
| R43 · REF-07/08 | November 14 decision: bilingual `/legal/seller-information` page linked from policy §9, the neutral footer link and Checkout before payment | High; page and links implemented locally. Release publication and validation remain open | Verify access before payment. Securely obtain the actual address and telephone before publication. Keep both details on the seller page | November 14 owner decision supersedes earlier D4 placement; see §5.10 |
| R44 · сроки поддержки | Первый ответ — целевые 3 рабочих дня, обычное рассмотрение 5; банковское зачисление после возврата — до 10 рабочих дней по прежнему ответу Lava.top | High; срок первого ответа утверждён владельцем 2026-11-20; проверить операционную готовность | Сроки не подменяют законные; различаются ответ, решение и банковское зачисление | A 117–122; B 188–193; C |
| R45 · процесс review | Сначала согласование desktop и реализация малыми связанными группами; затем повторный responsive/accessibility review | High для закрытия gate; согласовано | Проверен фактический обновлённый интерфейс, результаты сохранены по задачам | B 42–43, 74–76 |
| R46 · сохранение результатов | Полные тексты и решения сохранять в постоянном документе; изменения версионировать, отмечать superseded/conditional | Организационное; требование настоящей передачи | Дорожная карта ссылается на этот документ; изменения публичной редакции не теряются в истории чата | A 143–150; текущий запрос |
| R47 | ActiveX onboarding and customer guidance; full requirement below | Final RU/EN guidance implemented; owner verified Microsoft 365 on the recorded configuration | Acceptance and evidence limits: see R47 below | Owner planning amendment, 2026-11-04 |
| R48 | Updated RC / Walkthrough artifacts require review-release replacement; full requirement below | Validated in review; Gate 2 complete | Acceptance and validation: see R48 below | Owner planning amendment, 2026-11-04 |
| R49 | No universal refund-right waiver; full requirement below | High; G15-C1 pre-payment disclosures implemented locally. Release validation remains open | Acceptance and validation: see R49 below | Owner planning amendment, 2026-11-04 |
| R50 | Conditional immediate-supply consent; full requirement below | Deferred for the approved initial MVP scope. The owner-approved legal and market-risk assessment is complete (2026-12-04); reopen only for a concrete new requirement or material scope change | Acceptance and validation: see R50 below | Owner decisions of 2026-11-04, 2026-11-20 and 2026-12-04 |
| R51 | Product / consultation / bundle refund-consent separation; full requirement below | High; D4 approved, composition-specific implementation pending | Acceptance and validation: see R51 below | Owner planning amendment, 2026-11-04 |
| R52 | Refund Policy revision before paid sales; full requirement below | High; D4 approved, synchronized publication gate open | Acceptance and validation: see R52 below | Owner planning amendment, 2026-11-04 |
| R53 | Applicable online withdrawal/cancellation path; full requirement below | High; request intake through reminder dispatch implemented locally | Release-environment acceptance and validation: see R53 below | Owner planning amendment, 2026-11-04 |
| R54 | Full-refund consequences for digital-product use; full requirement below | Medium; D4 approved, synchronized wording pending | Acceptance and validation: see R54 below | Owner planning amendment, 2026-11-04 |
| R55 | Defer anti-abuse activation controls; full requirement below | Deferred post-release hypothesis; excluded from first release | Acceptance and validation: see R55 below | Owner planning amendment, 2026-11-04 |

**Уточнение R03.** `GET /` отображает каталог с кодом `200`. Прежний адрес
`GET /products` возвращает `308` на `/` с исходной строкой запроса. Для английской версии
canonical, Open Graph URL и Twitter URL указывают на
`https://smartbudget.neocitrix.com/`; для русской — на
`https://smartbudget.neocitrix.com/?lang=ru`. Обе локализованные версии каталога содержат взаимные
ссылки `hreflang`. Заголовок и описание сохраняют язык страницы.
Порядок меню сохраняется: «Об авторе» / “About the Creator” (`/about`),
«Продукты» / “Products” (`/`), «Консультации» / “Consultations”
(`/consultations`). Сохраняются активный раздел, язык и параметры при смене языка.

В каталоге, на страницах продукта и в его Checkout существующая монограмма SB
из `/static/img/brand/favicon.svg` и текст `SmartBudget` образуют ссылку на
`/`. На `/about` шапка содержит текст «Кто стоит за SmartBudget?» /
“Who's Behind SmartBudget?”. В разделе консультаций, включая Checkout и запись,
а также на остальных страницах шапка показывает «Андрей Хохлов» /
“Andrey Khokhlov”. Обе текстовые подписи отображаются без ссылки. На общей
странице `/payment/result` всегда используется имя автора, независимо от типа
покупки, статуса и наличия идентификатора счёта.

### 4.1. Что не превращать в подтверждённый дефект

- **UX-FB-07:** блокировка проверки покупки в review-среде объяснена Cloudflare POST-ограничением. Сам механизм не признан сломанным. Нужен контроль в подходящей тестовой среде, а не исправление на основании скриншота (B 38–40).
- **Шрифт на скриншотах:** причина неоднородного отображения не установлена; проверить загрузку шрифта, zoom и реальное устройство, не объявлять подтверждённый font-loading bug (B 17–20).
- **UX-PROD-05:** пустое место под footer на одном высоком экране само по себе не дефект. Не растягивать контент искусственно; sticky footer не был окончательно предписан (B 16).
- **UX-FB-04:** перенос счётчика символов вправо — необязательная идея, не обязательная согласованная задача (B 34).
- **Смешение RU/EN в прежнем Telegram-блоке:** устраняется удалением всего блока; не создавать отдельную ненужную задачу перевода удаляемого контента.
- **BUY-03:** правильность понятности add-on/итога проверить; не вводить новый механизм оплаты или калькулятор заказа только ради раннего наблюдения.

### 4.2. Сильные стороны, которые сохраняем

Спокойный светлый стиль, сдержанные синие CTA, профессиональная фотография, реальные изображения продукта, минималистичный checkout, единая форма Feedback, проверка реальных покупателей для отзывов, отсутствие выдуманных отзывов и агрессивной рекламы. Не вводить таймеры, искусственные скидки и обещания гарантированного финансового успеха.



## 5. Полный комплект текстов RU/EN

### Правила редакционной сборки

Основные тексты извлечены из B без нового маркетингового переписывания. Убраны маркеры страниц, технические переносы строк и служебные реплики. Для составных редакций применены только явно принятые поправки:

- About: последняя редакция вступления (B 121–122) + оставленные без изменения остальные разделы полной версии (B 117–119).
- FAQ 1: заменён ответ № 3 последней редакцией.
- FAQ 2: вместо устаревшего общего ответа № 1 подставлен принятый стандарт совместимости.
- FAQ 3: ответ № 6 заменён на 12 часов, без трёх попыток.
- Цены в коммерческих блоках заменены редакционными переменными по требованию владельца. Это не предписание синтаксиса шаблонизатора.
- Из текстов консультаций исключено неподтверждённое название Teams. Нейтральный онлайн-формат — позднее принятое направление. Точное название платформы остаётся условным до проверки.
- В блоке практических преимуществ устаревшая общая фраза о macro support заменена ссылкой на полный принятый стандарт совместимости. Две связующие фразы («Требования к совместимости…» / «See Important…») являются редакционной сборкой, а не новой дословно утверждённой рекламной формулировкой.
- Мелкие новые подписи, для которых в источнике утверждён только смысл, отдельно помечены. Не выдавать их за восстановленный дословный оригинал.

#### Переменные и реальные ссылки

| Обозначение | Что подставить |
|---|---|
| `{{ product_price }}` | Форматированная действующая цена выбранного предложения SmartBudget |
| `{{ standalone_consultation_price }}` | Цена самостоятельной консультации |
| `{{ consultation_addon_price }}` | Цена дополнительной консультации |
| `[персональная защищённая ссылка]` / `[personal secure booking link]` | Реальная персональная ссылка конкретного заказа |
| «форма обратной связи», «feedback form» | Действующий локализованный маршрут Feedback; URL определить по актуальному приложению |
| «Полные системные требования», «Full System Requirements» | Действующий якорь/раздел требований; маршрут не придумывать |
| «условия возврата» / «refund policy» | Опубликованная соответствующая RU/EN страница приложения А |

### 5.1. SmartBudget Landing — семь блоков

Порядок: Hero → три уровня устойчивости → будущие денежные потоки → PLAN → ACTUAL → сверка остатков → практические условия → покупка. Hero CTA ведёт к возможностям на этой же странице. CTA покупки ведёт к выбору языковой версии. Настоящий текст не требует дополнительного рекламного блока консультаций.

#### 5.1.1. Hero · R07 · B 78–79 · согласовано

##### RU

Узнайте, как сегодняшние решения повлияют на ваши финансы завтра.

SmartBudget помогает прогнозировать доходы, расходы и накопления, учитывать будущие обязательства и заранее оценивать, как запланированные решения повлияют на вашу финансовую устойчивость.

Разовая покупка. Без подписки. Ваши финансовые данные остаются в локальном Excel-файле.

Посмотреть возможности SmartBudget

##### EN

See how today's decisions could affect your financial future.

SmartBudget helps you forecast income, expenses, and savings, account for future commitments, and understand how your plans could affect your financial resilience.

One-time purchase. No subscription. Your financial data stays in your local Excel workbook.

Explore SmartBudget

#### 5.1.2. Три уровня финансовой устойчивости · R07/R11 · B 79–84 · согласовано

##### RU

Не все накопления одинаково свободны для расходов

Деньги на счетах могут создавать ощущение финансовой свободы. Но часть этих средств необходима для защиты от непредвиденных обстоятельств.

SmartBudget помогает разделить накопления на три уровня:

- Стратегический резерв — средства на случай длительного снижения или потери дохода.

- Ликвидный резерв — запас для крупных непредвиденных расходов и временной финансовой нагрузки.

- Свободные средства — деньги сверх установленных резервов, которые можно учитывать при планировании будущих расходов.

Когда вы меняете финансовый план, SmartBudget пересчитывает распределение средств между этими уровнями. Так вы видите не только общую сумму накоплений, но и то, как ваши решения влияют на финансовую устойчивость.

##### EN

Not all your savings are equally available to spend

Your account balances may suggest you have plenty of money available. But some of those funds may be needed to protect you against unexpected events.

SmartBudget helps you organize your savings into three layers:

- Strategic Reserve — funds set aside for a prolonged reduction or loss of income.

- Liquidity Buffer — a cushion for major unexpected expenses and temporary financial pressure.

- Available Funds — money above your reserve targets that you can consider when planning future expenses.

As you adjust your financial plan, SmartBudget recalculates how your money is distributed across these layers. You can see not only your total savings, but also how your decisions affect your financial resilience.

**Подписи к изображению:**

RU — подпись к графику

Структура сбережений

SmartBudget показывает, как меняется распределение ваших средств между стратегическим резервом, ликвидным резервом и свободными средствами в течение года.

EN — chart caption

Savings Breakdown

See how your savings are distributed between the Strategic Reserve, Liquidity Buffer, and Available Funds throughout the year.

#### 5.1.3. Прогноз будущих денежных потоков · R13 · B 85–86 · согласовано

##### RU

Оцените последствия расходов до принятия решения

Крупная покупка может быть доступна сегодня, но существенно изменить вашу финансовую ситуацию в последующие месяцы.

SmartBudget рассчитывает будущие денежные потоки с учётом ожидаемых доходов, регулярных платежей, крупных расходов и имеющихся накоплений.

Измените сумму или месяц запланированного расхода — и вы увидите, как это повлияет на будущие остатки денежных средств и финансовые резервы.

Подпись к изображению

Прогноз помогает заранее увидеть периоды повышенной финансовой нагрузки и оценить, нужно ли скорректировать свои планы.

##### EN

Understand the impact of spending before you decide

A major purchase may be affordable today but significantly change your financial position in the months ahead.

SmartBudget forecasts future cash flow based on expected income, recurring payments, major expenses, and available savings.

Change the amount or timing of a planned expense to see how it affects future balances and financial reserves.

Image caption

See periods of increased financial pressure in advance and assess whether your plans need adjusting.

#### 5.1.4. PLAN → ACTUAL · R14 · B 87–99 · согласовано

##### RU

Ваш финансовый план меняется вместе с жизнью

Даже тщательно составленный бюджет со временем требует корректировок. Фактические доходы и расходы могут отличаться от ожиданий, а планы на будущие месяцы — меняться.

SmartBudget сохраняет первоначальный финансовый план (ПЛАН) как точку отсчёта.

На листе ФАКТ вы постепенно подтверждаете или уточняете данные прошедших месяцев и при необходимости пересматриваете ожидания на будущее.

Так вы продолжаете видеть финансовую перспективу до конца года с учётом уже произошедших событий, не теряя возможности сравнить результат с первоначальным планом.

Подпись к изображению

Фактические результаты прошедших месяцев и обновлённые ожидания на будущее объединяются в одной финансовой модели.

##### EN

A financial plan that evolves with your life

Even a carefully prepared budget needs adjustments over time. Actual income and expenses may differ from expectations, and plans for the coming months can change.

SmartBudget preserves your original financial plan (PLAN) as a reference point.

On ACTUAL, you gradually confirm or update figures for completed months and revise future expectations when circumstances change.

This keeps your financial outlook through year-end aligned with what has happened, while allowing you to compare the results with your original plan.

Image caption

Actual results from completed months and updated expectations for the future come together in one financial model.

Текст и смысл подписи выше утверждены. В обсуждении кадрирования также предложена более короткая подпись: «Прошедшие месяцы отражают фактические результаты, а будущие — обновлённый финансовый прогноз до конца года.» / “Completed months reflect actual results, while future months remain an updated financial forecast through year-end.” Это уточнение иллюстрации (B 92); не выводить обе подписи одновременно. Основной текстовый оригинал — приведённая выше полная редакция.

#### 5.1.5. Сверка остатков · R15 · B 99–102 · согласовано

##### RU

Финансовый прогноз, которому можно доверять

Даже тщательно составленный бюджет со временем может перестать соответствовать действительности. Достаточно пропустить несколько расходов или ошибиться при вводе данных.

SmartBudget позволяет сверять расчётные остатки с фактическими суммами на ваших банковских счетах и наличными.

Если значения не совпадают, вы увидите расхождение и сможете проверить внесённые операции, найти ошибку и восстановить соответствие финансовой модели реальному положению дел.

Так ваш прогноз на будущие месяцы опирается не только на первоначальные предположения, но и на проверенные финансовые данные.

Подпись к изображению

Сверка остатков помогает обнаруживать пропущенные или ошибочно внесённые операции и поддерживать достоверность финансового прогноза.

##### EN

A financial forecast you can rely on

Even a carefully prepared budget can drift away from reality. A few missing expenses or incorrect entries may be enough to make your financial picture inaccurate.

SmartBudget lets you reconcile calculated balances with the actual money held in your bank accounts and cash.

If the figures do not match, you can see the discrepancy, review your transactions, identify the error, and bring your financial model back into alignment with your actual position.

This helps ensure that your outlook for the months ahead is based not only on initial assumptions, but also on verified financial information.

Image caption

Balance reconciliation helps reveal missing or incorrect transactions and maintain confidence in your financial forecast.

#### 5.1.6. Практические условия · R16/R32 · B 103–105 + 153–154 · редакционная сборка

##### RU

Ваш финансовый план — под вашим контролем

SmartBudget работает непосредственно в Microsoft Excel. Ваши финансовые данные остаются в локальном файле, а расчёты выполняются без необходимости передавать их в облачный сервис.

Работает в Excel

Привычный формат электронной таблицы с автоматизированными расчётами, подсказками и инструментами финансового планирования. Требования к совместимости приведены в блоке «Важно перед покупкой».

Ваши данные остаются у вас

Бюджет хранится локально. Для повседневного финансового планирования не требуется загружать личные финансовые данные на сервер SmartBudget.

Разовая покупка. Без подписки.

Приобретённой версией SmartBudget 1.0 можно пользоваться без ограничения срока, в том числе создавать бюджеты на последующие годы.

Подробное руководство пользователя

Пошаговое руководство на языке приобретённой версии помогает пройти путь от первоначальной настройки до планирования, работы с фактическими данными и создания бюджета на следующий год.

##### EN

Your financial plan. Your control.

SmartBudget runs directly in Microsoft Excel. Your financial data stays in a local workbook, and calculations do not require uploading it to a cloud service.

Built for Excel

A familiar spreadsheet environment enhanced with automated calculations, guidance, and financial planning tools. See Important Before Purchasing for compatibility requirements.

Your data stays with you

Your budget is stored locally. Everyday financial planning does not require uploading personal financial data to SmartBudget servers.

One-time purchase. No subscription.

You can continue using your purchased SmartBudget 1.0 release indefinitely, including creating budgets for future years.

Detailed user guide

A step-by-step guide in the language of your purchased version takes you from initial setup through planning, actual figures, and preparing next year's budget.

**Обязательное дополнение:** стандарт «Важно перед покупкой» из 5.4. Он заменяет прежнее впечатление, будто достаточно любой версии Excel с macro support. Полные требования размещаются в практическом блоке либо рядом с ним; у коммерческого предложения и до оплаты они также видимы.

#### 5.1.7. Коммерческое предложение · R08/R10/R34 · B 106–108 · редакционная сборка цены

##### RU

Начните планировать своё финансовое будущее со SmartBudget

SmartBudget 1.0

{{ product_price }}

Разовая покупка. Без подписки.

Получите SmartBudget 1.0 для самостоятельного финансового планирования и подробное пошаговое руководство на русском языке.

Вы сможете пользоваться приобретённой версией без ограничения срока, в том числе создавать бюджеты на следующие годы.

Купить SmartBudget

Нужна помощь с первоначальной настройкой? При оформлении покупки можно дополнительно выбрать персональную консультацию.

##### EN

Start planning your financial future with SmartBudget

SmartBudget 1.0

{{ product_price }}

One-time purchase. No subscription.

Get SmartBudget 1.0 for independent financial planning, together with a detailed step-by-step guide in English.

You can continue using your purchased version indefinitely, including creating budgets for future years.

Buy SmartBudget

Need help getting started? You can add a personal setup consultation during checkout.

Версия 1.0 в этом блоке относится к текущему предложению; при новом релизе блок обновляется модульно. Цена не выводится в Hero. Никаких таймеров, искусственных скидок или обещаний бесплатных будущих релизов.

### 5.2. About / «Об авторе» · R17 · B 117–122

**Статус:** окончательная составная редакция. Последнее исправленное вступление объединено с сохранёнными остальными разделами. Не заменять на более раннюю формулировку «ACCA (ранее FCCA)».

Биография открывается на `/about`. Сохраняются тексты, портрет и его
альтернативный текст, локализованные социальные заголовки,
описания и изображение. Канонический URL, Open Graph и Twitter URL указывают на
локализованный `/about`.

Согласованная поправка SEO-001 от 20.12.2026 меняет только заголовок вкладки
(`<title>`) на `Andrey Khokhlov — SmartBudget` (EN) и `Андрей Хохлов — SmartBudget`
(RU). Шапка, навигация, H1 и содержание страницы сохраняются.

#### RU

Андрей Хохлов

Мой профессиональный путь начался в финансах. Я работал аудитором в Ernst & Young, занимался подготовкой финансовой отчётности по международным стандартам IFRS, а впоследствии — финансовым контролем, аналитикой, моделированием и прогнозированием. Имею профессиональную квалификацию ACCA, ранее обладал статусом FCCA.

Со временем меня всё больше интересовали не только финансовые расчёты и отчётность, но и инструменты, позволяющие автоматизировать сложные процессы, анализировать данные и создавать практически полезные решения.

Это привело меня сначала к бизнес-аналитике и автоматизации, а затем — к программированию. Чтобы дополнить финансовую экспертизу профессиональными навыками разработки программного обеспечения, я прошёл двухлетнюю программу обучения Full-Stack Developer в GeekBrains.

Для меня это был осознанный шаг в новую профессиональную область. Я не отказался от финансового опыта, а дополнил его техническими компетенциями, которые позволяют самостоятельно разрабатывать инструменты для решения практических задач.

Сегодня я работаю в области бизнес-аналитики (BI), объединяя финансовую экспертизу, анализ данных и программирование.

Как появился SmartBudget

Идея SmartBudget возникла из личной потребности в финансовом планировании.

В определённый период моей жизни я столкнулся с серьёзными финансовыми обязательствами. Мне было важно не просто контролировать расходы, а понимать, какие платежи я смогу выполнить, в какие сроки и как необходимо распределить будущие доходы, чтобы соблюдать принятые обязательства.

По профессии я финансист. Я занимался финансовым моделированием и прогнозированием для организаций, но обнаружил, что существующие инструменты учёта личных финансов не давали мне той же возможности заглянуть вперёд.

Тогда я задал себе вопрос: если я могу строить финансовые прогнозы для бизнеса, почему бы не использовать те же принципы для собственных финансов?

Так началась разработка SmartBudget.

Личный опыт убедил меня, что финансовое планирование — это не только контроль расходов. Прежде всего, это возможность заранее оценивать последствия решений, понимать свои ограничения и принимать обязательства, опираясь на реалистичный прогноз.

Именно этот подход я постарался воплотить в SmartBudget.

Чем я занимаюсь

Финансовая аналитика и BI

Разрабатываю аналитические модели, отчёты и визуализации, которые помогают понимать финансовые и операционные показатели и принимать решения на основе данных.

Автоматизация и программирование

Использую SQL, Python и Excel/VBA для автоматизации обработки данных, финансовых расчётов и рабочих процессов. Обучение full-stack-разработке позволило расширить этот подход до создания самостоятельных программных решений.

Разработка продуктов

Развиваю SmartBudget — инструмент личного финансового планирования, в котором профессиональные методы прогнозирования сочетаются с возможностями программирования и автоматизации.

Мой подход

Я убеждён, что профессиональное развитие не должно ограничиваться однажды выбранной специальностью. Новые знания позволяют по-другому смотреть на привычные задачи и находить решения, которые раньше казались недоступными.

Мне близки понятные, надёжные и практически полезные технологии. Этот интерес распространяется и на личные проекты, включая автоматизацию дома.

Для меня технологии — не самоцель. Их ценность определяется тем, насколько хорошо они помогают решать реальные задачи.

#### EN

Andrey Khokhlov

My professional career began in finance. I worked as an auditor at Ernst & Young, prepared financial statements under International Financial Reporting Standards (IFRS), and later moved into financial controlling, analysis, modelling, and forecasting. I hold an ACCA qualification and previously held FCCA (Fellow) status.

Over time, I became increasingly interested not only in financial calculations and reporting, but also in tools that could automate complex processes, analyse data, and deliver practical solutions.

This led me first into business intelligence and automation, and eventually into programming. To complement my financial expertise with professional software development skills, I completed a two-year Full-Stack Developer training programme at GeekBrains.

For me, this was a deliberate step into a new professional field. Rather than leaving my financial background behind, I built on it with technical skills that enable me to develop practical solutions independently.

Today, I work in business intelligence (BI), combining financial expertise, data analysis, and programming.

How SmartBudget Began

SmartBudget started with a personal need for better financial planning.

At one point in my life, I faced significant financial obligations. I needed more than a record of my expenses. I had to understand which payments I could realistically make, when I could make them, and how to structure my future income and spending to meet my commitments.

As a finance professional, I had worked with financial models and forecasts for organisations. Yet I found that the personal finance tools available to me did not provide the same forward-looking perspective.

That led me to a simple question: if I could build financial forecasts for businesses, why not apply the same principles to my own finances?

That was the beginning of SmartBudget.

My experience reinforced an important lesson: financial planning is not just about tracking expenses. It is about understanding the consequences of decisions before making them, recognising financial constraints, and taking on commitments based on realistic expectations.

This is the approach I have sought to bring to SmartBudget.

What I Do

Financial Analytics & BI

I develop analytical models, reports, and visualisations that help people understand financial and operational information and make data-informed decisions.

Automation & Programming

I use SQL, Python, and Excel/VBA to automate data processing, financial calculations, and workflows. My full-stack development training has also expanded my ability to build standalone software solutions.

Product Development

I develop SmartBudget, a personal financial planning tool that combines professional forecasting principles with programming and automation.

My Approach

I believe professional development should not be limited by the field we originally chose. New skills can change how we approach familiar problems and make previously inaccessible solutions possible.

I value technology that is clear, reliable, and genuinely useful. This interest also extends to personal projects, including home automation.

For me, technology is not an end in itself. Its value comes from how well it solves real problems.

### 5.3. Products / «Продукты» · R18/R19 · B 123–125

**Статус:** текст согласован. Каталог компактный, без цены; обязательное позднее дополнение — заметное указание Excel для Windows и ссылка на требования. Подробности остаются на Landing.

#### RU

SmartBudget

Планируйте личные финансы с пониманием будущих последствий.

SmartBudget — инструмент финансового планирования на базе Microsoft Excel. Он помогает оценивать будущие доходы, расходы и накопления, принимать обоснованные финансовые решения и поддерживать прогноз в актуальном состоянии.

Основные возможности

- Прогноз денежных потоков. Оценивайте, как крупные покупки, регулярные платежи и изменение доходов повлияют на ваши финансы в следующие месяцы.

- Контроль финансовой устойчивости. Планируйте расходы с учётом стратегического и ликвидного резервов, а также свободных средств.

- Актуальный финансовый план. Сопоставляйте первоначальные ожидания с фактическими результатами, сверяйте остатки и уточняйте прогноз на будущее.

Microsoft Excel · Локальное хранение данных · Разовая покупка без подписки

Подробнее о SmartBudget

#### EN

SmartBudget

Plan your personal finances with the future in mind.

SmartBudget is a personal financial planning tool built for Microsoft Excel. It helps you forecast income, expenses, and savings, make informed financial decisions, and keep your financial outlook up to date.

Key capabilities

- Cash flow forecasting. See how major purchases, recurring payments, and changes in income could affect your finances over the coming months.

- Financial resilience. Plan expenses with a clear view of your Strategic Reserve, Liquidity Buffer, and Available Funds.

- An up-to-date financial plan. Compare original expectations with actual results, reconcile balances, and revise your outlook as circumstances change.

Microsoft Excel · Local data storage · One-time purchase, no subscription

Explore SmartBudget

**Пометка платформы:** смысл «Microsoft Excel для Windows» / “Microsoft Excel for Windows” обязателен по R32. Если основной проект заменяет им короткое «Microsoft Excel» в строке преимуществ, это применение позднего уточнения совместимости; остальные утверждённые предложения не переписывать автоматически.

### 5.4. Единый стандарт совместимости до покупки · R32 · B 153–156

**Статус:** принят владельцем. Обязателен для Landing, выбора версии и Checkout; Products получает короткую пометку, FAQ — полное объяснение. На Checkout допустима компактная форма, но отдельной дословно согласованной сокращённой редакции в источниках нет. Не выдумывать её как уже утверждённую: использовать полный стандарт либо согласовать сокращение при визуальной проверке.

#### RU — Важно перед покупкой

SmartBudget 1.0 предназначен для Windows 10/11 и настольной версии Microsoft Excel 2019 или новее.

Для работы SmartBudget используются макросы VBA и элементы управления ActiveX. При первом запуске необходимо иметь возможность разрешить их выполнение в настройках Excel.

Если на вашем компьютере включение этих функций запрещено, например корпоративными настройками безопасности, SmartBudget не сможет работать полноценно.

Excel для Mac и браузерная версия Excel не поддерживаются.

Полные системные требования

#### EN — Important Before Purchasing

SmartBudget 1.0 requires Windows 10/11 and the desktop version of Microsoft Excel 2019 or later.

SmartBudget uses VBA macros and ActiveX controls. You must be able to enable these features in Excel when setting up the product.

If your computer's security settings prevent you from enabling them, as may happen on company-managed computers, SmartBudget will not function fully.

Excel for Mac and Excel for the web are not supported.

Full System Requirements

В полном FAQ также указать настольный Microsoft 365 для Windows, Windows 10/11 и заявленную матрицу 32/64-bit. Не классифицировать лицензии Home/Professional/Personal как разные платформы. Условие «начиная с 2019» относится к требованиям текущего SmartBudget 1.0, а не гарантирует работу со всеми будущими выпусками Excel.

### 5.5. Короткие тексты интерфейса

#### 5.5.1. Выбор версии · R20/R21 · B 45, 70–71

| Элемент | RU | EN |
|---|---|---|
| Пояснение над карточками | Обе версии SmartBudget обладают одинаковыми возможностями и отличаются только языком интерфейса. | Both SmartBudget versions have the same features and differ only in interface language. |
| Язык продукта | Понятное обозначение «Язык» и «Русский / Английский»; точные локализованные подписи не были отдельно утверждены дословно | Language: Russian / English |
| Дополнительная консультация | Указать первоначальную настройку, 60 минут, онлайн, запись после оплаты; цена из каталога | Те же условия на английском; точная короткая редакция требует верстки/сверки |
| Бейдж INT | Recommended убрать | Remove Recommended |

Фраза о различии только языком описывает функциональность. Руководства тоже локализованы, а цена/валюта зависят от предложения — это поясняется в FAQ и карточках.

#### 5.5.2. Checkout · R22/R23 · B 45–46, 67–72

**Заголовок:** «Ваш заказ» / “Your order”.

**Пояснение под email, для покупки продукта с возможным add-on:**

RU:

После оплаты мы отправим на вашу электронную почту защищённую ссылку для скачивания SmartBudget. Если вы приобрели консультацию, вы также получите инструкцию по записи.

EN:

After payment, we'll email you a secure link to download SmartBudget. If you've purchased a consultation, you'll also receive instructions to book your session.

**Условие:** сопоставить с фактической доставкой. Для standalone consultation использовать соответствующее обещание записи, а не этот текст о workbook. Отдельный дословный standalone checkout-текст не найден; состав заказа определяет показываемое пояснение.

При отправке валидной формы обе страницы оплаты сразу показывают статус
«Подготавливаем страницу безопасной оплаты…» / “Preparing your secure payment
page…” и блокируют повторную отправку до перехода. В заблокированной кнопке
появляется индикатор загрузки. Текст и размеры кнопки сохраняются. При
настройке уменьшенного движения индикатор остаётся неподвижным. При возврате
через историю браузера кнопка восстанавливает исходный вид. Обычная проверка
полей браузером и переход на страницу платёжного провайдера сохраняются.

#### 5.5.3. Feedback · R24–R27 · B 53–54, 65–66, 69–70

| Элемент | RU | EN |
|---|---|---|
| Нейтральное начальное значение | Выберите тему обращения | Select a topic |
| Категория отзывов | Отзыв о SmartBudget (для покупателей) | SmartBudget review (customers only) |
| Вопрос до покупки | Общий вопрос | General question |
| Покупка или оплата | Проблема с покупкой или оплатой | Payment or purchase issue |
| Доставка продукта | Проблема с получением или скачиванием продукта | Product delivery or download issue |
| Категория проблемы неясна | Не уверен / нужна помощь | Not sure / need help |
| Поле номера покупки | Номер покупки | Purchase reference |

| Тема | RU | EN |
|---|---|---|
| Покупка или оплата | Выберите этот вариант, если не удаётся оформить покупку, оплата не прошла или деньги списаны, но заказ не подтверждён. | Choose this if you cannot complete your purchase, your payment failed, or you were charged but your order was not confirmed. |
| Доставка продукта | Выберите этот вариант, если не получили письмо с продуктом, ссылка не работает или не удаётся скачать покупку. | Choose this if you did not receive your product email, your download link is not working, or you cannot download your purchase. |
| Категория проблемы неясна | Опишите проблему, и мы поможем разобраться, что произошло. | Describe your problem and we will help determine what happened. |

Для всех трёх тем поддержки покупки поле с номером покупки редактируемое и
необязательное в обычной форме. Placeholder — `PAY-XXXXXXXXXXXXXX`. Подсказка:

- RU — Чтобы мы могли быстрее найти вашу покупку, укажите её номер из письма с подтверждением покупки. Если вы не можете его найти, оставьте поле пустым.
- EN — To help us locate your purchase faster, please enter the purchase reference from your purchase confirmation email. If you cannot find it, you can leave this field empty.

Для обычного обращения требуется контактный email. При переходе с защищённой
страницы скачивания по действующему номеру обращения форма подставляет email
покупки и номер обращения только для чтения. Ссылка для обращения с другого
адреса открывает обычную форму. Отправка всегда явная.

**Пояснение под формой:**

RU:

После отправки обращения вы увидите подтверждение. Если потребуется ответ, мы свяжемся с вами по указанному email.

EN:

After submitting your message, you'll see a confirmation. If a reply is needed, we'll contact you at the email address provided.

Само сообщение успешной отправки должно быть понятным и заметным; новая дословная success-строка в согласованиях не зафиксирована. Сроки ответа в этом пояснении не добавлялись. Поздние сроки политики возвратов не распространять молча на любой тип Feedback.

#### 5.5.4. Reviews · R28/R29 · B 69

RU:

Пока нет опубликованных отзывов о SmartBudget.

EN:

There are no published SmartBudget reviews yet.

Сохранить возврат к SmartBudget. Ссылку на Landing скрывать до первого опубликованного отзыва соответствующего продукта.



### 5.6. FAQ — все пять разделов

**Оформление страницы:** «Частые вопросы» / “Frequently Asked Questions”. Сохранить аккордеон и обычные заголовки групп. Не добавлять вложенные аккордеоны ради группировки.

#### 5.6.1. О SmartBudget / About SmartBudget · R31 · B 137–139

**Статус:** редакционная сборка четырёх утверждённых вопросов с последним ответом № 3.

##### RU

О SmartBudget

###### 1. Что такое SmartBudget?

SmartBudget — инструмент личного финансового планирования на базе Microsoft Excel. Он помогает прогнозировать доходы, расходы и накопления, оценивать последствия будущих финансовых решений и поддерживать финансовый план в актуальном состоянии.

###### 2. Чем SmartBudget отличается от обычных приложений для учёта расходов?

Большинство инструментов учёта расходов помогают понять, куда уже были потрачены деньги.

SmartBudget прежде всего ориентирован на будущее. Он позволяет заранее оценивать влияние крупных покупок, регулярных обязательств и изменений доходов на ваши финансы в последующие месяцы.

При этом фактические результаты используются для проверки и уточнения финансового прогноза.

###### 3. Кому подходит SmartBudget?

SmartBudget подойдёт тем, кто хочет лучше управлять личными финансами, планировать крупные расходы, контролировать финансовые обязательства и заранее оценивать, как сегодняшние решения могут повлиять на финансовые возможности и планы в будущем.

Продукт особенно полезен, если доходы и расходы распределены неравномерно или необходимо учитывать несколько финансовых целей одновременно. Например, он помогает оценить, как непредвиденные расходы повлияют на другие запланированные покупки, потребность в кредитных средствах и сроки выполнения обязательств.

###### 4. Чем отличаются русская и английская версии SmartBudget?

Обе версии обладают одинаковыми возможностями и отличаются языком интерфейса и руководства пользователя.

При покупке вы можете выбрать русскую или английскую версию. Стоимость и валюта оплаты зависят от выбранного предложения.

##### EN

About SmartBudget

###### 1. What is SmartBudget?

SmartBudget is a personal financial planning tool built for Microsoft Excel. It helps you forecast income, expenses, and savings, assess the impact of future financial decisions, and keep your financial plan up to date.

###### 2. How is SmartBudget different from traditional expense trackers?

Most expense-tracking tools focus on showing where your money has already gone.

SmartBudget is primarily forward-looking. It helps you assess how major purchases, recurring commitments, and changes in income could affect your finances over the coming months.

Actual results are also used to validate and refine your financial forecast.

###### 3. Who is SmartBudget for?

SmartBudget is designed for people who want greater control over their personal finances, plan major expenses, manage financial commitments, and understand how today's decisions could affect their future financial options and plans.

It is particularly useful when income and expenses are unevenly distributed or several financial goals need to be considered together. For example, it helps you assess how unexpected expenses could affect other planned purchases, the need for credit, and your ability to meet financial commitments on time.

###### 4. What is the difference between the Russian and English versions?

Both versions offer the same features and differ in the language of the interface and user guide.

You can choose either version when purchasing SmartBudget. Pricing and payment currency depend on the selected offer.

#### 5.6.2. Перед покупкой / Before You Buy · R32 · B 140–156

**Статус:** сборка исходных пяти вопросов с последним стандартом совместимости в № 1. В № 3 использована поздняя принятая условная формулировка о листе безопасности из B 155 вместо безусловного обещания его отображения. Затем два согласованных вопроса о VBA/ActiveX.

##### RU

Перед покупкой

###### 1. Что необходимо для работы со SmartBudget?

SmartBudget 1.0 предназначен для Windows 10/11 и настольной версии Microsoft Excel 2019 или новее.

Для работы SmartBudget используются макросы VBA и элементы управления ActiveX. При первом запуске необходимо иметь возможность разрешить их выполнение в настройках Excel.

Если на вашем компьютере включение этих функций запрещено, например корпоративными настройками безопасности, SmartBudget не сможет работать полноценно.

Excel для Mac и браузерная версия Excel не поддерживаются.

###### 2. Можно ли использовать SmartBudget в Google Sheets или браузере?

SmartBudget разработан для Microsoft Excel и использует возможности VBA.

Google Sheets и браузерные редакторы электронных таблиц не являются поддерживаемой средой для полноценной работы SmartBudget.

###### 3. Нужно ли разрешать макросы при первом запуске?

Да. Макросы обеспечивают работу автоматизированных функций SmartBudget.

При первом запуске SmartBudget следуйте инструкциям на листе «БЕЗОПАСНОСТЬ», если он отображается.

###### 4. Нужно ли подключение к интернету для ведения бюджета?

Для обычной работы с финансовой моделью подключение к интернету не требуется. SmartBudget выполняет расчёты непосредственно в Excel, а ваши финансовые данные хранятся в локальном файле.

Интернет понадобится для покупки и получения продукта.

###### 5. Сложно ли начать пользоваться SmartBudget?

SmartBudget предусматривает последовательную первоначальную настройку с подсказками. Вы задаёте основные параметры бюджета, вводите начальные остатки и переходите к финансовому планированию.

В комплект входит подробное пошаговое руководство пользователя с практическим примером и скриншотами. Оно поможет разобраться в возможностях продукта и самостоятельно организовать работу с бюджетом.

##### EN

Before You Buy

###### 1. What do I need to use SmartBudget?

SmartBudget 1.0 requires Windows 10/11 and the desktop version of Microsoft Excel 2019 or later.

SmartBudget uses VBA macros and ActiveX controls. You must be able to enable these features in Excel when setting up the product.

If your computer's security settings prevent you from enabling them, as may happen on company-managed computers, SmartBudget will not function fully.

Excel for Mac and Excel for the web are not supported.

###### 2. Can I use SmartBudget in Google Sheets or a web browser?

SmartBudget is designed for Microsoft Excel and relies on VBA functionality.

Google Sheets and browser-based spreadsheet editors are not supported environments for full SmartBudget functionality.

###### 3. Do I need to enable macros when opening SmartBudget?

Yes. Macros are required for SmartBudget's automated features.

When opening SmartBudget for the first time, follow the instructions on the SECURITY sheet if it appears.

###### 4. Do I need an internet connection to manage my budget?

An internet connection is not required for everyday financial planning. SmartBudget performs calculations directly in Excel, and your financial data stays in a local workbook.

Internet access is needed to purchase and obtain the product.

###### 5. Is SmartBudget difficult to get started with?

SmartBudget includes a guided initial setup. You enter the main budget parameters, opening balances, and other essential information before building your financial plan.

A detailed step-by-step user guide with practical examples and screenshots is included. It helps you understand the product and start managing your budget independently.

**Дополнительные два вопроса RU/EN:**

##### RU — Что такое VBA и ActiveX и зачем они нужны SmartBudget?

SmartBudget использует встроенные технологии Microsoft Excel для автоматизации работы с бюджетом.

VBA (Visual Basic for Applications) позволяет выполнять автоматические действия, расчёты и операции с данными.

ActiveX используется для интерактивных элементов управления, например кнопок и диалоговых окон.

Для полноценной работы SmartBudget необходимо иметь возможность разрешить выполнение VBA-макросов и использование элементов ActiveX.

Подробнее в документации Microsoft:

[Что такое VBA — Microsoft Learn](https://learn.microsoft.com/en-us/office/vba/library-reference/concepts/getting-started-with-vba-in-office/)

[Что такое ActiveX — Microsoft Support](https://support.microsoft.com/en-us/office/security-privacy/enable-or-disable-activex-settings-in-office-files)

Как разрешить выполнение VBA и ActiveX в Excel?

Microsoft Excel может ограничивать выполнение макросов и элементов ActiveX из соображений безопасности.

При первом запуске SmartBudget следуйте инструкциям на листе «БЕЗОПАСНОСТЬ», если он отображается.

Официальные инструкции Microsoft:

[Включение и отключение макросов](https://support.microsoft.com/en-us/office/vba/enable-or-disable-macros-in-microsoft-365-files)

[Настройка элементов ActiveX](https://support.microsoft.com/en-us/office/security-privacy/enable-or-disable-activex-settings-in-office-files)

[Особенности ActiveX в Microsoft 365 и Office 2024](https://support.microsoft.com/en-us/office/vba/activex-controls-are-disabled-by-default-in-microsoft-365-and-office-2024)

Важно: разрешайте выполнение активного содержимого только в файлах из доверенных источников. На корпоративных компьютерах изменение настроек безопасности может быть запрещено администратором. Если вы не можете разрешить выполнение VBA и ActiveX, SmartBudget не сможет работать полноценно.

##### EN — What are VBA and ActiveX, and why does SmartBudget use them?

SmartBudget uses built-in Microsoft Excel technologies to automate budget management.

VBA (Visual Basic for Applications) enables automated actions, calculations, and data operations.

ActiveX provides interactive controls, such as buttons and dialog boxes.

To use all SmartBudget features, you must be able to enable VBA macros and ActiveX controls in Excel.

Learn more from Microsoft:

[Introduction to VBA — Microsoft Learn](https://learn.microsoft.com/en-us/office/vba/library-reference/concepts/getting-started-with-vba-in-office/)

[Understanding ActiveX controls — Microsoft Support](https://support.microsoft.com/en-us/office/security-privacy/enable-or-disable-activex-settings-in-office-files)

How do I enable VBA macros and ActiveX controls in Excel?

Microsoft Excel may restrict macros and ActiveX controls for security reasons.

When opening SmartBudget for the first time, follow the instructions on the SECURITY sheet if it appears.

Official Microsoft instructions:

[Enable or disable macros](https://support.microsoft.com/en-us/office/vba/enable-or-disable-macros-in-microsoft-365-files)

[Configure ActiveX settings](https://support.microsoft.com/en-us/office/security-privacy/enable-or-disable-activex-settings-in-office-files)

[ActiveX in Microsoft 365 and Office 2024](https://support.microsoft.com/en-us/office/vba/activex-controls-are-disabled-by-default-in-microsoft-365-and-office-2024)

Important: Only enable active content in files from trusted sources. On company-managed computers, security policies may prevent you from changing these settings. SmartBudget will not function fully if VBA macros or ActiveX controls cannot be enabled.

**Источники ссылок:** в скопированных сообщениях сохранились названия Microsoft без полных URL. Адреса выше подобраны при сборке по соответствующим официальным материалам Microsoft 28.10.2026; это восстановление ссылочных целей, не изменение согласованных ответов. Для RU при реализации выбрать доступную русскую локализацию, если она существует; не заменять официальные ссылки сторонней инструкцией. Все внешние ссылки открывать в новой вкладке, не теряя страницу покупки.

**Полная матрица требований для представления на странице:**

| Компонент | Условие SmartBudget 1.0 |
|---|---|
| ОС | Windows 10 или Windows 11; в предоставленной матрице рекомендована Windows 11 |
| Excel | Настольный Excel для Windows, начиная с 2019, включая Microsoft 365 |
| Разрядность | 32-bit и 64-bit согласно предоставленной матрице; подтвердить перед публикацией |
| Автоматизация | Пользователь должен иметь возможность разрешить VBA и ActiveX |
| Ограниченные корпоративные компьютеры | При запрете включения компонентов полноценная работа невозможна |
| Mac / Excel для браузера / Google Sheets | Не поддерживаются |

Это продуктовая матрица из обсуждения, а не рекомендация Microsoft относительно выбора/безопасности ОС или обещание неограниченной поддержки будущих выпусков Excel.

#### 5.6.3. Покупка и получение / Purchase and Delivery · R33 · B 160–167

**Статус:** согласованы семь вопросов. Ответ № 6 отражает утверждённый срок
скачивания. Публикация относится к G14.

##### RU — Покупка и получение продукта

###### 1. Что входит в покупку SmartBudget 1.0?

Вы получаете файл SmartBudget 1.0 для Microsoft Excel и подробное пошаговое руководство пользователя на выбранном языке.

Руководство содержит практический пример полного цикла работы с бюджетом: от первоначальной настройки и финансового планирования до внесения фактических данных, анализа результатов и подготовки бюджета на следующий год.

Консультация не обязательна и приобретается отдельно.

###### 2. Как я получу SmartBudget после оплаты?

После подтверждения оплаты на указанный при покупке адрес электронной почты будет отправлено письмо с защищённой ссылкой для скачивания SmartBudget.

Пожалуйста, внимательно проверьте адрес электронной почты при оформлении заказа.

###### 3. Нужно ли ежегодно покупать SmartBudget заново?

Нет. SmartBudget 1.0 приобретается один раз, без подписки.

Вы можете пользоваться приобретённой версией без ограничения срока, в том числе создавать бюджеты на последующие годы.

###### 4. Можно ли создавать бюджеты на несколько лет?

Да. SmartBudget позволяет подготовить отдельный файл бюджета на следующий год, используя данные текущей финансовой модели в качестве отправной точки.

Бюджет предыдущего года сохраняется для дальнейшего просмотра и сравнения.

###### 5. Включает ли покупка будущие версии SmartBudget?

Нет. SmartBudget продолжает развиваться, и в дальнейшем планируется выпуск новых версий продукта.

Каждый новый релиз будет предлагаться к покупке отдельно. При этом вы можете бессрочно пользоваться уже приобретённой версией SmartBudget 1.0.

###### 6. Как долго доступна ссылка для скачивания?

Защищённая ссылка для скачивания SmartBudget действует в течение 24 часов после подтверждения оплаты.

Это ограничение распространяется только на скачивание файла. Приобретённой версией SmartBudget 1.0 вы можете пользоваться бессрочно.

Если срок действия ссылки истёк или возникла проблема со скачиванием, нажмите «Сообщить о проблеме со скачиванием» на странице скачивания.

###### 7. Что делать, если письмо с покупкой не пришло или ссылка не работает?

Сначала проверьте папки «Спам» и «Нежелательная почта».

Если письмо не найдено, ссылка не открывается или срок её действия истёк, свяжитесь с нами через форму обратной связи на сайте или по адресу support@neocitrix.com.

Укажите адрес электронной почты, использованный при покупке, и кратко опишите проблему. Мы рассмотрим обращение и поможем разобраться.

##### EN — Purchase and Delivery

###### 1. What is included with SmartBudget 1.0?

You receive the SmartBudget 1.0 Microsoft Excel workbook and a detailed step-by-step user guide in your selected language.

The guide walks you through a complete budgeting cycle, from initial setup and financial planning to entering actual figures, analysing results, and preparing next year's budget.

Consultation is optional and purchased separately.

###### 2. How will I receive SmartBudget after payment?

Once your payment is confirmed, an email with a secure download link will be sent to the address provided during checkout.

Please make sure your email address is correct before completing the purchase.

###### 3. Do I need to purchase SmartBudget again every year?

No. SmartBudget 1.0 is a one-time purchase with no subscription.

You can continue using your purchased version indefinitely, including creating budgets for future years.

###### 4. Can I create budgets for multiple years?

Yes. SmartBudget allows you to create a separate workbook for the following year, using your current financial model as a starting point.

Your previous year's budget remains available for reference and comparison.

###### 5. Does my purchase include future SmartBudget versions?

No. SmartBudget is an evolving product, and further releases are planned.

Each new release will be offered as a separate purchase. You can continue using your purchased SmartBudget 1.0 version indefinitely.

###### 6. How long is the download link available?

Your secure SmartBudget download link is valid for 24 hours after payment confirmation.

This limit applies only to downloading the file. You can continue using your purchased SmartBudget 1.0 version indefinitely.

If your link expires or you have trouble downloading, select “Report a download problem” on the download page.

###### 7. What should I do if I haven't received my purchase email or the download link doesn't work?

First, check your spam or junk email folder.

If you cannot find the email, the link does not work, or it has expired, contact us through the website's feedback form or email support@neocitrix.com.

Include the email address used for your purchase and briefly describe the issue. We'll review your request and help resolve the problem.

#### 5.6.4. Консультации / Consultations · R34/R38/R39 · B 172–184

The draft below is historical. Use the
[owner-approved R30 amendment](#r30-consultations-faq-owner-amendment--2026-11-22)
for the public Consultations FAQ.

**Статус:** содержание предварительно согласовано. Цены — действующие значения каталога вместо квадратных скобок; видеосвязь нейтральна до проверки. Ответ № 8 и сообщения о подтверждениях публиковать после реального теста Calendly. Формат и продолжительность обоих предложений — одинаковые; назначение add-on остаётся первоначальной настройкой.

##### RU — Консультации

###### 1. По каким вопросам можно получить консультацию?

Консультация поможет разобраться в SmartBudget, настроить финансовую модель под вашу ситуацию и научиться использовать её для планирования и принятия решений.

Мы можем обсудить первоначальную настройку, планирование доходов и расходов, финансовые обязательства, кредитные карты, резервы, прогнозы и анализ отклонений фактических показателей от плана.

Также можно обсудить более общие вопросы финансового планирования, моделирования и аналитики в пределах профессиональной компетенции консультанта.

###### 2. Обязательно ли приобретать консультацию вместе со SmartBudget?

Нет. SmartBudget рассчитан на самостоятельное использование и сопровождается подробным пошаговым руководством.

Консультация — дополнительная услуга для тех, кто предпочитает персональную помощь или хочет подробнее разобрать свою финансовую ситуацию.

Её можно приобрести отдельно или добавить к покупке SmartBudget по более выгодной цене.

###### 3. Сколько стоит консультация?

Продолжительность консультации — 60 минут.

Самостоятельная консультация стоит {{ standalone_consultation_price }}.

При покупке вместе со SmartBudget стоимость консультации составляет {{ consultation_addon_price }}.

Формат и продолжительность консультации одинаковы в обоих случаях.

###### 4. Как проходит консультация?

Консультация проводится онлайн и длится 60 минут.

При необходимости можно использовать демонстрацию экрана, чтобы вместе разобрать настройки SmartBudget, финансовые расчёты или конкретные вопросы.

###### 5. Как записаться на консультацию после оплаты?

После подтверждения оплаты вы получите электронное письмо с защищённой ссылкой для записи.

Перейдите по ссылке и выберите удобное время среди доступных слотов в календаре записи.

###### 6. Сколько времени даётся на запись?

Ссылка для записи действует в течение 14 дней после покупки.

Это срок для выбора и бронирования доступного времени, а не требование провести консультацию в течение этих 14 дней.

Если возникли сложности с записью или подходящих слотов нет, обратитесь через форму обратной связи или напишите на support@neocitrix.com.

###### 7. Нужно ли готовиться к консультации?

Специальная подготовка не требуется, но полезно заранее сформулировать вопросы, которые вы хотите обсудить.

Если консультация касается работы со SmartBudget, желательно иметь под рукой файл продукта и примеры ситуаций или расчётов, с которыми возникли сложности.

###### 8. Можно ли перенести консультацию на другое время?

Если вы уже забронировали консультацию, изменить время встречи можно через ссылку переноса в подтверждении записи Calendly, выбрав другой доступный слот.

Если вы не можете найти ссылку или испытываете сложности с переносом, обратитесь в службу поддержки.

##### EN — Consultations

###### 1. What can I discuss during a consultation?

A consultation can help you understand SmartBudget, adapt your financial model to your circumstances, and use it more effectively for planning and decision-making.

Topics may include initial setup, income and expense planning, financial commitments, credit cards, reserves, forecasting, and analysing differences between planned and actual results.

You can also discuss broader financial planning, modelling, and analytics questions within the consultant's professional expertise.

###### 2. Do I need to purchase a consultation with SmartBudget?

No. SmartBudget is designed for independent use and comes with a detailed step-by-step user guide.

Consultation is an optional service for customers who prefer personalised assistance or want to explore their financial situation in greater detail.

You can purchase a consultation separately or add it to your SmartBudget purchase at a lower price.

###### 3. How much does a consultation cost?

Each consultation lasts 60 minutes.

A standalone consultation costs {{ standalone_consultation_price }}.

When purchased together with SmartBudget, the consultation costs {{ consultation_addon_price }}.

Both options provide the same consultation format and duration.

###### 4. How are consultations conducted?

Consultations take place online and last 60 minutes.

Screen sharing is available when helpful for reviewing SmartBudget settings, financial calculations, or specific questions together.

###### 5. How do I book my consultation after payment?

Once your payment is confirmed, you will receive an email containing a secure booking link.

Follow the link and choose a suitable time from the available appointment slots.

###### 6. How long do I have to book my consultation?

Your booking link remains valid for 14 days after purchase.

This is the time available to select and book an appointment, not a requirement to attend the consultation within those 14 days.

If you experience booking difficulties or cannot find a suitable available time, please use the feedback form or email support@neocitrix.com.

###### 7. Do I need to prepare for the consultation?

No special preparation is required, but it helps to think about the questions you would like to discuss beforehand.

If your consultation concerns SmartBudget, having your workbook and relevant examples or calculations available can make the session more productive.

###### 8. Can I reschedule my consultation?

If you have already booked a consultation, you can change the meeting time using the rescheduling link in your Calendly booking confirmation and select another available time slot.

If you cannot find the link or have difficulty rescheduling, please contact support.

#### 5.6.5. Поддержка и возвраты / Support and Refunds · R41/R44 · B 184–191

**Статус вопросов 1–4:** содержательная редакция поддержки, сохранённая в обсуждении. Канал и набор сведений согласованы; не требовать раскрытия бюджета для обычного обращения.

Условные фразы об указании номера со страницы скачивания в ответах RU/EN к
вопросу 3 сохранены как исходная редакция FAQ. Порядок обращения с текущей
страницы скачивания описан в §5.9 (R36/R37).
Обновление текста FAQ входит в следующий спринт Checkout & Download UX Hardening.

**Статус вопроса 5:** редакция ниже утверждена владельцем для публикации и заменяет предыдущий предварительный ответ. Ссылку на Политику показывать, когда страница доступна.

##### RU — Поддержка

###### 1. Как связаться со службой поддержки SmartBudget?

Вы можете отправить сообщение через [форму обратной связи] или написать на support@neocitrix.com.

Мы принимаем обращения по вопросам покупки, получения файла, первоначального запуска SmartBudget и возникающих технических проблем.

Для индивидуальной помощи в финансовом планировании и работе с моделью также доступны платные консультации.

###### 2. Что делать, если SmartBudget не запускается или работает некорректно?

Сначала проверьте соответствие вашего компьютера системным требованиям SmartBudget и следуйте инструкциям руководства пользователя.

Обратите внимание: для полноценной работы SmartBudget необходимо иметь возможность разрешить выполнение макросов VBA и использование элементов ActiveX в настольном Microsoft Excel для Windows.

Если проблема сохраняется, обратитесь в службу поддержки и опишите, что именно происходит.

###### 3. Какую информацию нужно указать при обращении в поддержку?

Чтобы мы могли быстрее разобраться в проблеме, укажите адрес электронной почты, использованный при покупке, версию Excel и краткое описание ситуации.

По возможности приложите снимок экрана с сообщением об ошибке. Если возникла проблема со скачиванием, нажмите «Сообщить о проблеме со скачиванием» на странице скачивания. Если номер обращения и сведения о скачивании доступны, форма обратной связи подставит их автоматически.

Не нужно отправлять заполненный файл бюджета или раскрывать свои личные финансовые данные, если это не требуется для решения вопроса.

###### 4. Что делать, если возникла проблема с оплатой или получением покупки?

Если оплата прошла, но письмо с доступом не пришло, сначала проверьте папку «Спам».

Если письмо не найдено, ссылка недействительна или возникла другая проблема с заказом, обратитесь через форму обратной связи или по адресу support@neocitrix.com.

Укажите email покупки и опишите проблему.

###### 5. Можно ли вернуть оплату за SmartBudget или консультацию?

Да. Вы можете получить полный возврат стоимости SmartBudget в течение 14 календарных дней с момента подтверждения оплаты. Консультацию можно отменить с полным возвратом стоимости до начала её проведения.

Для обращения воспользуйтесь формой возврата (`/refund-request`). Если форма временно недоступна, напишите на support@neocitrix.com. Подробные условия, включая возвраты после проведения консультации, изложены в Политике отмены и возвратов (`/legal/refund-policy`).

Мы стремимся предоставить первый ответ в течение 3 рабочих дней. Обычное рассмотрение запроса, как правило, занимает до 5 рабочих дней. После оформления возврата зачисление денежных средств обычно занимает до 10 рабочих дней в зависимости от банка и способа оплаты.

##### EN — Support

###### 1. How can I contact SmartBudget support?

You can contact us through the [feedback form] or email support@neocitrix.com.

We accept enquiries about purchases, product delivery, initial SmartBudget setup, and technical issues.

Paid consultations are also available for personalised assistance with financial planning and using your SmartBudget model.

###### 2. What should I do if SmartBudget doesn't open or work correctly?

First, check that your computer meets the SmartBudget system requirements and follow the instructions in the user guide.

Please note that SmartBudget requires the ability to enable VBA macros and ActiveX controls in desktop Microsoft Excel for Windows.

If the problem persists, contact support and describe what happens.

###### 3. What information should I include in a support request?

To help us investigate, include the email address used for your purchase, your Excel version, and a brief description of the issue.

If possible, attach a screenshot showing the error message. For download issues, select “Report a download problem” on the download page. The feedback form automatically includes the download reference and support details when available.

You do not need to share your completed budget workbook or disclose personal financial information unless it is necessary to resolve the issue.

###### 4. What should I do if I have a payment or delivery issue?

If your payment was successful but you haven't received your purchase email, check your spam folder first.

If you cannot find the email, your download link does not work, or you experience another order issue, contact us through the feedback form or at support@neocitrix.com.

Include your purchase email address and describe the problem.

###### 5. Can I request a refund for SmartBudget or a consultation?

Yes. You can receive a full refund for SmartBudget within 14 calendar days of payment confirmation. You can also cancel a consultation before it starts and receive a full refund of the amount paid.

To request a refund, use the refund request form (`/refund-request`). If the form is temporarily unavailable, email support@neocitrix.com. Full terms, including refunds after a completed consultation, are described in the Cancellation and Refund Policy (`/legal/refund-policy`).

We aim to provide an initial response within 3 business days. Standard requests are normally reviewed within 5 business days. After a refund is processed, funds are typically credited within 10 business days, depending on the bank and payment method.

### 5.7. Consultations / «Консультации» · R06/R38 · B 129–135, 179–184

#### 5.7.1. Описание услуги

**Статус:** согласованное позиционирование по SmartBudget, с нейтральным онлайн-форматом по поздней поправке. Публикация названия платформы ожидает теста.

##### RU

Персональные консультации по SmartBudget

Помогу разобраться в возможностях SmartBudget и использовать его для планирования собственных финансов.

Во время консультации мы можем вместе рассмотреть вашу финансовую модель, обсудить порядок заполнения данных, настройку бюджета, учёт доходов и расходов, использование кредитных карт и финансовых резервов, а также анализ прогнозов и отклонений от первоначального плана.

Вы можете продемонстрировать свой экран, показать конкретную ситуацию или задать вопросы, возникшие при работе с файлом.

Если вам потребуется более широкое обсуждение финансового планирования, моделирования или смежных вопросов, мы также можем рассмотреть их в рамках моей профессиональной компетенции.

Формат: индивидуальная онлайн-консультация.

Продолжительность: 60 минут.

Приобрести консультацию можно отдельно, в том числе если SmartBudget уже был приобретён ранее.

##### EN

Personal SmartBudget Consultations

Get individual guidance on using SmartBudget to plan and manage your personal finances.

During the session, we can review your financial model, discuss data entry and budget setup, income and expense tracking, credit cards and financial reserves, as well as forecasting and analysing differences from your original plan.

You can share your screen, demonstrate a specific situation, or ask questions that have come up while working with the workbook.

If you need a broader discussion of financial planning, modelling, or related topics, we can also explore these within my professional expertise.

Format: individual online consultation.

Duration: 60 minutes.

Consultations can be purchased separately, including by customers who have already purchased SmartBudget.

#### 5.7.2. Коммерческий блок и запись

See [UX-CONS-01](#consultations-booking-copy-and-unavailable-notice-amendment--2026-11-22)
for the active booking paragraph and unavailable notice.

**Статус:** согласованный текст со значениями каталога и нейтральной платформой. Покупка/письмо/защищённая ссылка/календарь проверяются до публикации.

##### RU

Персональная консультация по SmartBudget

60 минут · Онлайн

{{ standalone_consultation_price }}

Индивидуальная консультация с автором SmartBudget по вопросам настройки, заполнения и практического использования продукта.

Во время встречи вы сможете продемонстрировать свой экран, разобрать конкретные вопросы и обсудить возможности применения SmartBudget к вашей финансовой ситуации.

Купить консультацию

Как проходит запись

После оплаты вы получите на указанный email инструкции и защищённую ссылку для записи на консультацию. Вы сможете выбрать доступное время встречи.

Консультация приобретается отдельно от SmartBudget. Если вы покупаете SmartBudget впервые, дополнительную консультацию можно выбрать при оформлении заказа по стоимости {{ consultation_addon_price }}.

##### EN

Personal SmartBudget Consultation

60 minutes · Online

{{ standalone_consultation_price }}

An individual session with the creator of SmartBudget, focused on setup, data entry, and practical use of the product.

During the meeting, you can share your screen, work through specific questions, and discuss how to apply SmartBudget to your financial situation.

Buy Consultation

How booking works

After payment, you'll receive booking instructions and a secure booking link by email. You can then choose an available time for your session.

Consultations are available separately from SmartBudget. If you're purchasing SmartBudget for the first time, you can add a setup consultation during checkout for {{ consultation_addon_price }}.

После проверки основного сервиса добавить правдивое пояснение о подключении с компьютера и резервном сценарии. В обсуждении есть условный вариант Google Meet: браузер без установки приложения/аккаунта, дата и ссылка после записи, обращение в поддержку заранее при недоступности. Это кандидат, а не окончательно установленный факт. Не публиковать технические обещания до внешнего гостевого теста.

#### 5.7.3. Условный вариант формата Google Meet · B 181–183

**Статус: предварительный текст, разрешённый к окончательному утверждению только после проверки основной платформы и реального резервного сценария.** Сохранён полностью, чтобы не потерять согласованное направление. До проверки не заменяет нейтральный текст 5.7.1.

RU — Формат консультации

Консультации проводятся онлайн в Google Meet. Продолжительность — 60 минут.

Для подключения с компьютера установка приложения и наличие аккаунта Google не требуются. Достаточно открыть ссылку на встречу в совместимом браузере.

После записи вы получите подтверждение с датой, временем и ссылкой для подключения.

Если Google Meet недоступен на вашем устройстве или в вашей сети, пожалуйста, свяжитесь с поддержкой заранее, чтобы обсудить альтернативный способ проведения консультации.

EN — Consultation Format

Consultations are held online via Google Meet and last 60 minutes.

On a computer, you can join directly from a compatible web browser without installing an app or having a Google Account.

After booking, you will receive a confirmation with the meeting date, time, and joining link.

If Google Meet is unavailable on your device or network, please contact support in advance to discuss an alternative way to attend your consultation.


### 5.8. Письма после покупки · R35/R40 · B 176–180

**Статус:** владелец утвердил тексты и темы для всех трёх составов заказа в RU и EN. G13 реализован и проверен локально. Проверка доставки в релизном окружении остаётся открытой.

#### 5.8.1. Только консультация

##### RU

**Subject:** SmartBudget — запись на оплаченную консультацию

Здравствуйте!

Спасибо за покупку консультации SmartBudget. Оплата подтверждена.

**Номер покупки:** {{ sale_reference }}

Продолжительность консультации: 60 минут.

**Записаться на консультацию:**

[Выбрать время]

Пожалуйста, выберите удобное время среди доступных слотов. Запись необходимо выполнить в течение 14 дней после покупки. Сама консультация может состояться позднее.

После бронирования вы получите отдельное подтверждение с датой, временем и информацией для подключения к онлайн-встрече.

Если вам потребуется изменить время уже забронированной консультации, воспользуйтесь ссылкой для переноса в подтверждении записи.

Условия отмены: Вы можете отменить консультацию до начала её проведения и получить полный возврат стоимости услуги. Подробности — в Политике отмены и возвратов (`/legal/refund-policy`).

Если возникнут вопросы или трудности с записью, свяжитесь с нами через форму обратной связи или по адресу support@neocitrix.com.

---

С уважением,\
**Команда SmartBudget**

##### EN

**Subject:** SmartBudget — book your purchased consultation

Hello,

Thank you for purchasing a SmartBudget consultation. Your payment has been confirmed.

**Purchase reference:** {{ sale_reference }}

Consultation duration: 60 minutes.

**Schedule your consultation:**

[Secure booking]

Please select a convenient time from the available slots. You must book your consultation within 14 days of purchase. The consultation itself may take place later.

Once your booking is confirmed, you will receive a separate confirmation with the date, time, and instructions for joining the online meeting.

If you need to change your appointment, use the rescheduling link in your booking confirmation.

Cancellation terms: You can cancel your consultation before it starts and receive a full refund of the amount paid for the service. Details are available in the Cancellation and Refund Policy (`/legal/refund-policy`).

If you have any questions or experience difficulties booking your consultation, contact us through the feedback form or at support@neocitrix.com.

---

Best regards,\
**The SmartBudget Team**

#### 5.8.2. Только SmartBudget

##### RU

**Subject:** SmartBudget — ваша покупка готова к скачиванию

Здравствуйте!

Спасибо за покупку SmartBudget. Ваша оплата успешно подтверждена.

**Номер покупки:** {{ sale_reference }}

**Ваша покупка:** {{ product_name }}

**Скачать SmartBudget:**

[Скачать файл]

**Важно:** ссылка для скачивания действует в течение **24 часов после подтверждения оплаты**.

Это ограничение относится только к скачиванию файла. Приобретённой версией SmartBudget вы можете пользоваться бессрочно.

Рекомендуем скачать файл и сохранить его на своём устройстве.

Условия возврата: Вы можете получить полный возврат стоимости SmartBudget в течение 14 календарных дней с момента подтверждения оплаты. Подробности — в Политике отмены и возвратов (`/legal/refund-policy`).

Если у вас возникнут вопросы или сложности со скачиванием, обратитесь через форму обратной связи на сайте или напишите нам на support@neocitrix.com.

---

С уважением,\
**Команда SmartBudget**

##### EN

**Subject:** SmartBudget — your purchase is ready to download

Hello,

Thank you for purchasing SmartBudget. Your payment has been successfully confirmed.

**Purchase reference:** {{ sale_reference }}

**Your purchase:** {{ product_name }}

**Download SmartBudget:**

[Secure download]

**Important:** your download link remains valid for **24 hours after payment confirmation**.

This limit applies only to downloading the file. You can continue using your purchased version of SmartBudget indefinitely.

We recommend downloading the file and saving it to your device.

Refund terms: You can receive a full refund for SmartBudget within 14 calendar days of payment confirmation. Details are available in the Cancellation and Refund Policy (`/legal/refund-policy`).

If you have any questions or experience difficulties downloading your purchase, please use the feedback form on our website or contact us at support@neocitrix.com.

---

Best regards,\
**The SmartBudget Team**

#### 5.8.3. SmartBudget + консультация

##### RU

**Subject:** SmartBudget — ваша покупка и запись на консультацию

Здравствуйте!

Спасибо за покупку SmartBudget и персональной консультации. Ваша оплата успешно подтверждена.

**Номер покупки:** {{ sale_reference }}

**Ваша покупка:** {{ product_name }} + персональная консультация (60 минут).

**1. Скачать SmartBudget**

[Скачать файл]

**Важно:** ссылка для скачивания действует в течение **24 часов после подтверждения оплаты**.

Это ограничение относится только к скачиванию файла. Приобретённой версией SmartBudget вы можете пользоваться бессрочно.

Рекомендуем скачать файл и сохранить его на своём устройстве.

**2. Записаться на консультацию**

**Продолжительность:** 60 минут.\
**Формат:** индивидуальная онлайн-консультация.

[Выбрать время]

Пожалуйста, выберите удобное время среди доступных слотов. Запись необходимо выполнить в течение **14 дней после покупки**. Сама консультация может состояться позднее.

После бронирования вы получите отдельное подтверждение с датой, временем и информацией для подключения к онлайн-встрече.

Если вам потребуется изменить время уже забронированной консультации, воспользуйтесь ссылкой для переноса в подтверждении записи.

Если у вас возникнут вопросы, сложности со скачиванием SmartBudget или записью на консультацию, обратитесь через форму обратной связи на сайте или напишите нам на support@neocitrix.com.

---

С уважением,\
**Команда SmartBudget**

##### EN

**Subject:** SmartBudget — your purchase and consultation booking

Hello,

Thank you for purchasing SmartBudget and a personal consultation. Your payment has been successfully confirmed.

**Purchase reference:** {{ sale_reference }}

**Your purchase:** {{ product_name }} + personal consultation (60 minutes).

**1. Download SmartBudget**

[Secure download]

**Important:** your download link remains valid for **24 hours after payment confirmation**.

This limit applies only to downloading the file. You can continue using your purchased version of SmartBudget indefinitely.

We recommend downloading the file and saving it to your device.

**2. Book your consultation**

**Duration:** 60 minutes.\
**Format:** individual online consultation.

[Secure booking]

Please select a convenient time from the available slots. You must book your consultation within **14 days of purchase**. The consultation itself may take place later.

Once your booking is confirmed, you will receive a separate confirmation with the date, time, and instructions for joining the online meeting.

If you need to change your appointment, use the rescheduling link in your booking confirmation.

If you have any questions or experience difficulties downloading SmartBudget or booking your consultation, please use the feedback form on our website or contact us at support@neocitrix.com.

---

Best regards,\
**The SmartBudget Team**

#### 5.8.4. Общие требования к шаблонам

- Показывать только купленные позиции. Для HTML использовать отдельные кнопки скачивания и записи для соответствующих позиций. В plain text указывать полные защищённые URL.
- Ссылка на запись открывает страницу на языке, сохранённом при покупке. Подпись во всех вариантах занимает две строки. В HTML перед ней отображается тонкий светло-серый разделитель, а название команды выделено полужирным. В plain text используется текстовый разделитель.
- Кнопки выровнены по левому краю. Ширина определяется текстом. Для обеих кнопок используются одинаковые inline-стили с `display: inline-block`, отступами `8px 14px`, размером шрифта `14px`, скруглением `6px`, синим фоном `#1d4ed8` и белым текстом.
- Руководство входит в ZIP. Отдельная ссылка на User Guide в письме не нужна.
- Срок 24 часа после подтверждения оплаты относится к новым download entitlements. Для скачивания использовать точный приобретённый релиз. Ранее выданные ссылки сохраняют исходный срок.
- Срок 14 дней относится к первичному бронированию. Фактическое подтверждение записи содержит дату, время, данные для подключения и проверенные функции управления встречей.
- Конкретную платформу видеосвязи указывать после её проверки.
- G13 должен исключить отправку заведомо истёкших ссылок на скачивание. Автоматическое продление доступа не входит в G13.

### 5.9. Страница скачивания и поддержка · R36/R37 · B 165–167

The owner decision of 2026-11-13 supersedes the previous public Moscow-time
presentation. Render an explicit UTC fallback and use browser
`Intl.DateTimeFormat` to show the expiry in the customer's browser timezone
with its offset at that instant. Preserve the UTC fallback and download
functionality without JavaScript. Existing Admin timezone presentation and
authoritative backend expiration remain unchanged.

For expired links, explain indefinite use of the purchased version. On download
and download-error pages, use the localized link **Report a download problem**
(EN) or **Сообщить о проблеме со скачиванием** (RU) in place of a separate
reference display and copy control. When available, carry the `DL-*`
reference in the Feedback prefill URL and display it as readonly context in the
resolved form. See the [Feedback
prefill rules](architecture/feedback.md#download-support-flow-prefill).

Submitting the protected form displays **Download requested. Check your
browser’s downloads.** (EN) or **Запрос на скачивание отправлен. Проверьте раздел
загрузок в браузере.** (RU). This is an initiation message. Keep the button
available for another download while the entitlement permits it.

Дословный новый полный текст страницы истёкшей ссылки в переписке не утверждён. Согласованы требования и последний FAQ-ответ (5.6.3 № 6), который можно использовать как смысловую основу. Не изобретать новые правила автоматического продления, числа повторных выдач или безусловного восстановления: эти условия не приняты.

### 5.10. Сведения о продавце · R43 · B 212–213

The copy below is retained for audit history. The November 14 amendment requires
a separate bilingual `/legal/seller-information` page linked from policy §9,
the neutral Legal Information footer link and pre-payment Checkout disclosures.
Actual address and telephone are publication blockers pending secure owner input.

#### RU — Сведения о продавце

Продавец цифровых продуктов и исполнитель консультационных услуг SmartBudget: Хохлов Андрей Александрович, физическое лицо.

Местонахождение: Россия, г. Москва, г. Троицк.

Вопросы по покупкам, использованию продуктов, отмене консультаций и возвратам принимаются по адресу support@neocitrix.com и через форму обратной связи на сайте.

#### EN — Seller Information

SmartBudget digital products and consultations are provided by Khokhlov Andrey, an individual based in Russia.

Location: Troitsk, Moscow, Russia.

For purchase enquiries, product support, consultation cancellations, and refunds, please contact support@neocitrix.com or use the website's feedback form.

Это сохранённый контактный блок из аудита. D4 заменяет его для будущей
публикации: Политика возвратов должна включать полный географический адрес
и остальные согласованные сведения о продавце. Итоговые данные и проверка
публикации остаются отдельной работой.



## 6. Изображения и демонстрационные данные

### 6.1. Общие правила

- Использовать только реальные изображения релизного SmartBudget 1.0 и соответствующие фактическим возможностям результаты.
- Кадрировать крупные значимые фрагменты вместо уменьшения всего Excel-листа до нечитаемого размера.
- RU и EN готовить отдельно; не смешивать языки продукта и подписи.
- Предоставить открытие исходного полного изображения для детального просмотра. Конкретный UI увеличения не предписан.
- Не рисовать новые числа поверх скриншота и не менять график графическим редактором. При необходимости подобрать демонстрационные входные данные в настоящем файле и получить реальные расчёты.
- Проверить читаемость на desktop и mobile. Alt-тексты и управление увеличением должны быть доступны; новые дословные alt-тексты отдельно не утверждались.
- Исходные изображения и их точные файлы не извлекаются из одной текстовой копии чата; основной проект должен взять финальные материалы из релизного комплекта либо сделать новые достоверные кадры по этой спецификации.

### 6.2. Спецификация по блокам

| Блок | Что показать | Источник / ориентир | Обязательные детали |
|---|---|---|---|
| Три уровня устойчивости | График Структура сбережений / Savings Breakdown | Walkthrough EN 20; RU 22; B 81–84 | Три ясно различимых уровня с легендой; крупно без окружающей таблицы. Естественные небольшие колебания и умеренный рост к концу года, без драматических disruption periods |
| Будущие денежные потоки | Финансовый план с крупным расходом и красным предупреждением недостатка ресурсов | Walkthrough RU 25 / EN 23; B 85–86 | Видны месяцы и предупреждение. Не обещать автоматический поиск оптимального решения |
| PLAN → ACTUAL | Сокращённый лист ФАКТ / ACTUAL вокруг перехода прошлого в будущее | Walkthrough RU 28–29 / EN 26–27 как первоначальный ориентир; окончательная композиция B 94–99 | Авг–Дек, октябрь текущий. Прошлые, текущий и будущие месяцы; ключевые итоговые строки, устойчивые резервы и изменяющиеся свободные средства |
| Сверка остатков | Два небольших кадра блока Остатки по счетам / Account Balances со строкой Check | Walkthrough RU 35–38 / EN 33–35; B 100–102 | До: ненулевой Check; после исправления пропущенной операции: 0. Пользователь ищет причину; продукт показывает расхождение |
| Практические условия и покупка | Компактные текстовые преимущества/коммерческий блок | B 103–108 | Дополнительные большие скриншоты не нужны |

Для PLAN → ACTUAL в окончательном сокращённом варианте оставлять резервы, свободные средства, поступления, платежи, чистый денежный поток и итог сбережений на конец месяца. В более полном согласованном примере допустимы также начальные сбережения, их пополнение и переводы из сбережений. Убрать служебные навигационные кнопки Excel, длинную детализацию категорий, не относящиеся к идее проценты и весь остальной год.

**Цвет шрифта:** чёрный означает подтверждённое/вручную уточнённое значение, а не обязательно уже состоявшуюся операцию. В будущих месяцах это может быть уточнённый прогноз. Этот смысл должен сохраняться в подписи и презентации.

### 6.3. Ориентировочный сценарий PLAN → ACTUAL

Источник B 97–99. Это согласованная подсказка к композиции, а не обязательный набор чисел и не подтверждённые результаты release workbook. Перед скриншотом расчёт воспроизвести в самом продукте.

| Показатель, ₽ | Авг | Сен | Окт* | Ноя | Дек |
|---|---:|---:|---:|---:|---:|
| Поступления | 150 000 | 140 000 | 150 000 | 150 000 | 230 000 |
| Платежи | −130 000 | −160 000 | −180 000 | −145 000 | −160 000 |
| Чистый денежный поток | +20 000 | −20 000 | −30 000 | +5 000 | +70 000 |
| Сбережения на конец месяца | 1 220 000 | 1 200 000 | 1 170 000 | 1 175 000 | 1 245 000 |

Октябрь — текущий месяц. В примере стратегический резерв 400 000 ₽, ликвидный 250 000 ₽; меняются свободные средства. В сентябре расходы выросли, октябрьский прогноз уточнён, в декабре ожидается дополнительный доход. Для EN подобрать локализованный достоверный пример, не переводить рублёвые суммы в другую валюту механически и не редактировать расчёт на изображении.

Для сверки ориентир: Check −1 000 ₽ до исправления → 0 ₽ после. Это иллюстрация сценария, не жёсткое числовое требование.

## 7. Обязательные проверки перед закрытием UI/UX gate

Этот раздел переводит согласования в наблюдаемые результаты. Проверки выполняются основным проектом после реализации в подходящей среде. В рамках подготовки документа они не выполнялись.

### 7.1. Страницы, навигация и локализация

- Для закладки страницы «Обо мне» проверить заголовок `Andrey Khokhlov — SmartBudget`
  (EN) или `Андрей Хохлов — SmartBudget` (RU) и значок сайта. Авторская подача
  и заголовок внутри страницы сохраняются.

- [ ] RU/EN сегменты видны, активное состояние понятно; клавиатура/фокус работают; нажатие текущего языка не перезапускает покупку.
- [ ] При переходах сохраняется язык; на соответствующих страницах сохраняется контекст.
- [ ] Checkout проверен для RU/INT товара, с консультацией и без, при смене языка в обе стороны: нет JSON, товар/валюта/суммы/add-on не теряются и не подменяются.
- [ ] Новый раздел консультаций доступен в общем меню; самостоятельная покупка не требует покупки workbook.
- [ ] Нет личных контактов в footer и старого Telegram-блока; официальный support/Feedback/FAQ и политика доступны.
- [ ] Публичные тексты сверены с разделом 5; старые формулировки из раздела 3 не вернулись.
- [ ] Landing показывает все семь блоков, понятные CTA и цену после демонстрации возможностей.
- [ ] Равноправные карточки языков, отсутствие Recommended; на Checkout только выбранные позиции и отчётливый Total.
- [ ] Требования совместимости видны до оплаты, согласованы между страницами; ссылки Microsoft открываются корректно.
- [ ] Проверены реальные шрифты, zoom, переносы, контраст, spacing и единый стиль CTA.
- [ ] У отзывов 0/1+ опубликованных записей корректно меняется видимость ссылки соответствующего продукта; пустая страница остаётся корректной.
- [ ] Feedback: пустая тема, общий вопрос, ошибка сайта, отзыв покупателя и три
  частные темы поддержки покупки. Для отзыва проверить оплаченную, неоплаченную
  и не найденную покупку, а также временную техническую недоступность. Для
  поддержки проверить отправку без номера покупки и с ним, предзаполнение со
  страницы скачивания и переключение тем.
- [ ] Feedback не принимает placeholder как тему и понятно сообщает об успехе
  или ошибке отправки. Email обязателен для отзыва о SmartBudget и всех трёх
  тем поддержки покупки. Для общего вопроса и сообщения об ошибке сайта
  email необязателен.
- [ ] Прикрепление/удаление файлов, ограничения, drag-and-drop и клавиатура сохранены; проверка POST не проводится в намеренно read-only среде как доказательство работоспособности приложения.

### 7.2. Цена, оплата, email и скачивание

- [ ] Актуальная цена единого предложения совпадает на Landing, выборе, Consultations, FAQ и Checkout. Обновление записи каталога отражается без правки текста.
- [ ] Смена языка сайта не выбирает автоматически другой продукт или валюту.
- [ ] Обработаны три состава заказа: продукт / продукт+консультация / консультация.
- [ ] После подтверждения оплаты приходит локализованное письмо с корректными персональными ссылками и только купленными позициями.
- [ ] Срок скачивания в письме — 24 часа после подтверждения оплаты. Срок первичного бронирования — 14 дней. Сроки визуально разделены.
- [ ] Страница скачивания показывает конкретное окончание и часовой пояс; ссылка доступна в пределах действующего entitlement.
- [ ] Проверены истечение срока, ошибочная ссылка, прерванное скачивание и повторная попытка; внутренний лимит не создаёт неожиданной безвыходной потери доступа.
- [ ] Переход к support после истечения понятен; reference и данные заказа сохраняются/передаются согласно существующему механизму.
- [ ] Истечение ссылки не описано как прекращение бессрочного права использования версии.

### 7.3. Консультации — отдельное условие окончательного утверждения текстов

- [ ] Определён основной сервис видеосвязи, проверены актуальные настройки события Calendly и интеграция.
- [ ] Письмо SmartBudgetSite приходит RU/EN, показывает 60 минут, 14 дней, защищённую запись и support.
- [ ] Доступен выбор и подтверждение свободного слота; проверены timezone и понятность времени для покупателя.
- [ ] Подтверждение Calendly содержит корректные дату/время и рабочую видеоссылку.
- [ ] Проверено подключение внешнего гостя с компьютера без установки приложения и без аккаунта, если это обещается на сайте.
- [ ] Проверены звук и демонстрация экрана Excel.
- [ ] В подтверждении есть реально работающие перенос и отмена; перенос обновляет слот/подтверждение/видеоссылку.
- [ ] Проверено поведение переноса после окончания первоначальных 14 дней на бронирование. Не переносить этот срок автоматически на уже забронированную встречу.
- [ ] Различаются отмена записи и возврат денег; Calendly не объявляется механизмом возврата оплаты.
- [ ] Предусмотрен доступный резервный способ встречи и обращение в поддержку при технической проблеме.
- [ ] После тестирования точное название сервиса и правдивые инструкции синхронно внесены на Consultations, в карточки, Checkout, FAQ и письма; условные тексты окончательно утверждены.

### 7.4. Возвраты и публикация политики

- [ ] Содержание приложения А сопоставлено с реальными условиями продавца/платёжного провайдера и решением владельца о приватности.
- [ ] Политика доступна RU/EN по отдельным адресам, ссылки есть в Footer/FAQ/Checkout до оплаты.
- [ ] Проверены ручной полный и частичный возврат Lava.top и ограничение одной операции на транзакцию.
- [ ] Определены подтверждение результата/статуса возврата, уведомление клиента и действия при задержке банка.
- [ ] Полный возврат совместного заказа корректно отменяет непроведённую консультацию; частичный возврат не отменяет автоматически остальные оплаченные права.
- [ ] Разделены сроки первого ответа, рассмотрения и банковского зачисления.
- [ ] Открытый вопрос юридической достаточности сведений продавца явно передан владельцу, а не объявлен решённым UX-документом.
- [ ] Проверено, нужны ли для целевых рынков дополнительные согласия/подтверждения немедленной выдачи цифрового контента и способ отказа от договора. Это исторически обозначенная проверка, не утверждение о текущей обязательной архитектуре.

### 7.5. Повторный desktop/mobile/accessibility review

После внедрения проверить фактический интерфейс, а не только шаблоны. Мобильный viewport 390 px был предложен как первый ориентир, не как единственный размер. Проверить адаптивность меню, карточек, длинных текстов и FAQ, порядок элементов Checkout, читаемость изображений/увеличение, отсутствие горизонтального переполнения, фокус, клавиатуру, подписи полей, ошибки/успех и различимость активных состояний. Результат сохранить с версией сайта, языком, viewport и evidence. Не закрывать весь gate по одному desktop-скриншоту.

## 8. Открытые вопросы и точные границы готовности

| Вопрос | Что уже решено | Что ещё требуется |
|---|---|---|
| Полнота относительно оригинала | Выявленные ключевые текстовые пропуски закрыты двумя копиями | Нельзя доказать отсутствие иных не попавших в обе копии сообщений; конкретную новую неоднозначность помечать, не угадывать |
| Видеоплатформа | Онлайн, 60 минут, screen sharing; Google Meet основной кандидат | Актуальное событие Calendly, гостевое подключение и резерв; точное название перед продажами |
| Сроки и переносы | 14 дней на первичное бронирование, возможность переноса проверить | Не согласованы универсальный cutoff, число переносов, no-show и автоматические штрафы — не изобретать |
| Матрица совместимости | Приняты Windows 10/11, Excel 2019+, VBA/ActiveX, 32/64-bit | Проверка заявленных сред и реального первого запуска, особенно корпоративных ограничений |
| Микротексты | Смысл и условия определены | Не утверждены дословно: сокращённое предупреждение Checkout, отдельное standalone checkout-пояснение, success-строка Feedback, новый subject RU/EN, полный download-only email, полная страница expired link, точные alt-тексты |
| Ссылки/маршруты | Официальные support/Feedback, требования/политика и Microsoft | Подставить реальные внутренние маршруты/якоря из текущего приложения; Microsoft URL добавлены при сборке |
| Изображения | Источники и композиции выбраны | Подготовить/проверить финальные RU/EN файлы в релизном продукте |
| Возвраты Lava.top | По прежнему ответу ручные, полный/частичный, один на транзакцию, до 10 рабочих дней банк | Реальный процесс, свидетельство результата, клиентские уведомления и текущие возможности сервиса |
| Юридический статус/адрес | D4: международный запуск в scope, публикация полного географического адреса одобрена. Owner-approved initial MVP legal and market-risk assessment completed on 2026-12-04; this is not independent legal certification | Verify that the configured seller details and full address are published consistently in RU/EN and accessible before payment. Reopen the assessment only for a concrete new requirement or material change to the approved scope |
| Сроки поддержки | По R44 и приложению B целевой срок первого ответа — 3 рабочих дня, обычного рассмотрения — 5 рабочих дней | Подтвердить соблюдаемость, в том числе при отсутствии владельца; не подменять обязательные сроки |
| Текущий код | В переписке часть механизмов уже была частично реализована | Сверить актуальный main; не планировать заново выполненную работу и не считать старое наблюдение актуальной проверкой |

D4 заменяет прежнее решение о публикации без полного адреса. Сохранённый
аудит и приложение A остаются историческими материалами. Владелец настроил
данные продавца в production; их синхронная RU/EN публикация и доступность
перед оплатой остаются предметом release-environment verification.

## 9. Передача в основной чат разработки

### 9.1. Рекомендуемые зависимости для дорожной карты

Это предложение составителя по организации реализации, а не новая утверждённая владельцем дорожная карта.

1. Прочитать актуальные AGENTS.md, docs/README.md, docs/current_state.md, docs/release_readiness.md и релевантные architecture/commerce/consultations/operations документы.
2. Сопоставить R01–R55 с текущим кодом и документацией: выполнено / частично / требуется / вопрос. Восстановленный аудит не должен молча отменять более новые явно принятые архитектурные решения.
3. Сначала устранить Critical Checkout и согласовать общие компоненты языка/навигации, источники цен и стандарт требований.
4. Организовать коммерческие маршруты и официальную поддержку; интегрировать тексты страниц и материалы небольшими проверяемыми группами.
5. Синхронизировать FAQ/Checkout/email/download; подтвердить фактические цепочки получения продукта и консультаций.
6. Проверить возвраты и публикационные вопросы; выполнить повторный desktop/mobile/accessibility review.
7. Зафиксировать evidence и закрытие каждого пункта. Окончательное решение о релизе принимать по актуальному release workflow основного проекта.

Не создавать постоянные таблицы, CMS, новые API или иной backend scope только потому, что маркетинговые блоки должны легко обновляться. Если изменение архитектуры действительно необходимо, основной проект оформляет его отдельно.

### 9.2. Поля задачи дорожной карты

| Поле | Что записать |
|---|---|
| ID | Один или несколько R-ID и прежние UX-ID |
| Текущее состояние | Подтверждённый факт по main/среде и дата проверки |
| Изменение | Наблюдаемое поведение/контент из этого документа |
| Тексты и изображения | Номера блоков 5.x, материалы 6.x |
| Зависимости | Общие компоненты, каталог, процесс покупки, проверка сервиса |
| Приёмка | Конкретный результат и соответствующие проверки 7.x |
| Доказательство | Скриншот/письмо/результат сценария без персональных данных |
| Статус | Запланировано / реализовано / проверено / ожидает решения |

### 9.3. Готовый вводный запрос для основного чата

> Используй приложенный документ «Результаты аудита SmartBudgetSite» как восстановленный источник согласованных UX-решений и текстов, а актуальный репозиторий и active documentation — как источник текущего состояния реализации. Сначала проверь AGENTS.md, docs/README.md, docs/current_state.md и docs/release_readiness.md. Сопоставь R01–R55 с кодом и существующей документацией, сохрани поздние пересмотры и условные статусы. Подготовь дорожную карту небольших последовательных групп с зависимостями, приоритетами, ссылками на тексты/материалы и критериями приёмки. Не переписывай утверждённые тексты по собственному усмотрению, не возвращай отменённые варианты и не считай выполненными проверки Calendly, email, скачивания и возвратов. Отдельно перечисли только конкретные оставшиеся решения и недостающие микротексты. До утверждения дорожной карты не приступай к реализации.

## 10. Проверка комплектности этой передачи

| Материал | Что включено | Источник |
|---|---|---|
| Переключатель языка | Конкретный элемент, взаимодействие, сохранение заказа/языка, приёмка | R01–R03; B 43–45, 74 |
| Landing | Все 7 блоков RU/EN, подписи, поздние поправки | 5.1; B 78–108 |
| About | Последнее вступление + сохранённая остальная полная биография RU/EN | 5.2; B 117–122 |
| Products | Полная RU/EN карточка и позднее требование Windows | 5.3; B 123–125, 148 |
| Требования до покупки | Полный стандарт RU/EN, места показа и ссылки Microsoft | 5.4, 5.6.2; B 148–156 |
| Выбор/Checkout/Feedback/Reviews | Все найденные точные подписи и поведение; неутверждённые строки обозначены | 5.5; B 45–46, 53–74 |
| FAQ | 5 групп; 4 + 7 + 7 + 8 + 5 вопросов RU/EN с уточнениями и условным статусом последнего ответа возвратов | 5.6; B 137–191 |
| Consultations | Полный RU/EN текст и коммерческий блок; платформа условна | 5.7; B 129–135, 179–184 |
| Письма/скачивание | Полное письмо консультации, три состава заказа, сроки и требования к download; дословные пробелы не скрыты | 5.8–5.9; B 165–184 |
| Политика возвратов | Полный сохранённый текст для линейки, 10 разделов RU и 10 EN | Приложение А; C |
| Графические материалы | Источники Walkthrough, композиция, локализация, данные-ориентиры | Раздел 6; B 81–105 |
| История изменений | Отменённые варианты, окончательные решения и открытые проверки | Разделы 3, 4, 7, 8 |
| Реализация | Не выполнялась при сборке документа | Сверить и планировать в основном проекте |

**Правило дальнейшего ведения:** при новом утверждении менять соответствующий раздел постоянного документа и записывать дату/суть замены. Старую редакцию хранить в истории версий; в актуальном тексте не оставлять два противоречащих правила.

---

## Later owner amendments — R47–R55

## R47 — ActiveX onboarding and customer guidance

SmartBudget uses VBA and ActiveX functionality, including the Excel
`WebBrowser` component.

Current supported release target remains:

- Windows 10/11;
- desktop Microsoft Excel 2019 or later, including Microsoft 365 for Windows;
- VBA must be available to enable;
- required ActiveX functionality must be available to enable;
- Excel for macOS is unsupported;
- Excel for the web is unsupported.

SmartBudget now includes an ActiveX availability diagnostic/startup guard.

Expected product behavior:

1. The user opens SmartBudget and enables VBA macros.
2. Before normal workbook initialization, SmartBudget checks whether the required `WebBrowser` component can be created.
3. If ActiveX is available, normal SmartBudget startup continues.
4. If ActiveX is blocked, SmartBudget explains the problem and provides guidance.
5. SmartBudget can help the user open Excel security settings.
6. The user changes the ActiveX configuration manually and restarts Excel.
7. On the next launch, SmartBudget runs a fresh availability check and starts
   when the required component is available.
8. If the user declines to change the required configuration, only SmartBudget
   closes and Excel stays open.

Important security boundary:

SmartBudget does NOT change Excel ActiveX security settings automatically.

The user must explicitly make the security-setting decision.

Verified Excel 2021 path:

`File -> Options -> Trust Center -> Trust Center Settings -> ActiveX Settings`

Russian Excel:

`Файл -> Параметры -> Центр управления безопасностью -> Параметры центра управления безопасностью -> Параметры ActiveX`

Verified setting:

`Prompt me before enabling all controls with minimal restrictions`

Russian meaning:

`Запрашивать разрешение перед включением всех элементов управления с минимальными ограничениями`

Safe Mode remains enabled.

Do NOT recommend:

`Enable all controls without restrictions and without prompting`

because that is an unsafe broad setting.

Also record:

- ActiveX settings affect Office security behavior and must not be described as applying only to SmartBudget.
- Company-managed devices may prevent customers from changing the required settings.
- If VBA or required ActiveX functionality cannot be enabled, SmartBudget cannot function fully.

Use the approved RU/EN FAQ wording in §5.6.2 for the manual setting, Safe Mode,
Excel restart, next-launch check, and company-managed restrictions. The earlier
experimental `{UP}` SendKeys navigation was unverified and abandoned because it
depended on UI focus.

The owner verified Excel 2021 detection and blocked-state handling, opening
Trust Center from VBA, the required setting, and startup after correction.
Newer owner verification covered desktop Microsoft 365 for Windows in
**Excel 2608, Click-to-Run, Current Channel**. Codex did not reproduce these
external tests independently. The owner evidence does not establish separate
practical validation of both Excel bitnesses. In particular, 32-bit Excel was
not separately practically reproduced. The public support matrix covers 32-bit
and 64-bit Excel for the current release. Keep the exact validation setup and
its limitations internal. The matrix offers no guarantee for future Excel
releases. See [Gate 1 evidence](release_readiness.md#gate-1--smartbudget-release-candidate-and-customer-materials).

## R48 — Updated RC / Walkthrough artifacts require review-release replacement

Record the newer owner-confirmed state.

The SmartBudget workbook and both RU/EN Walkthroughs have already been revised to incorporate the ActiveX onboarding and blocked-ActiveX guidance.

The corresponding RU and EN customer ZIP archives have already been rebuilt.

Therefore the remaining release-material work is no longer:

- revise the workbook;
- revise the Walkthroughs;
- rebuild the ZIP archives.

Those steps are owner-confirmed complete.

The approved replacement requirement was:

1. safely replace the previously published review-environment `ProductRelease 1.0` artifacts with the newly rebuilt archives;
2. verify that the review environment points to the new archive bytes;
3. retain the commercial release version as SmartBudget `1.0`;
4. verify the resulting R2 object metadata and persisted release metadata before treating the review materials as current.

Important current architecture constraint:

`ProductRelease` identity is:

`(product_id, version)`

The current release upload contract is intentionally immutable/idempotent for that identity.

An identical retry may return the existing release only when the material inputs match.

If the archive filename, file size, SHA-256 hash, or normalized release notes differ for an existing product/version, the current upload workflow raises a release conflict and does not overwrite the existing R2 object.

R2 storage keys are opaque and unique.

Therefore:

the fact that the rebuilt archives use the same customer-visible filenames is NOT itself a problem.

The important conflict is:

the previous review `ProductRelease 1.0` rows represented older bytes while the rebuilt customer archives were still commercially SmartBudget version `1.0`.

Do NOT work around this by inventing a commercial version such as `1.1`.

Do NOT weaken the current immutable/idempotent `ProductRelease` architecture merely to refresh the review environment.

Do NOT overwrite an existing R2 object in place.

The approved pre-replacement procedure required these safeguards:

- inspect the dedicated `smartbudget_review` database;
- identify the current RU and EN `ProductRelease 1.0` rows;
- determine whether any `SaleItem`, `DownloadEntitlement`, or other persistent object references those release rows;
- if references exist, stop and report rather than deleting or mutating release history;
- if the review releases are unreferenced and safe to reset, define the smallest review-only cleanup/replacement procedure;
- preserve the isolated review R2 prefix;
- avoid touching production or unrelated R2 objects.

After safe reset/replacement, use the normal Admin release workflow to upload and publish the rebuilt archives again as version `1.0`.

Validation must confirm separately for RU and EN:

- commercial version remains `1.0`;
- the new archive size is persisted correctly;
- the new SHA-256 is persisted correctly;
- the persisted R2 object verifies against expected size and SHA-256;
- the replacement release is active/current;
- only one active release exists for the SKU;
- the local rebuilt ZIP SHA-256 matches the persisted `ProductRelease.sha256_hash`;
- the R2 object being served is the new object represented by that persisted metadata.

The same ZIP filename must NOT be used as proof that replacement succeeded.

Proof of replacement must be based on:

- SHA-256;
- file size;
- persisted `ProductRelease`;
- verified R2 object;
- active/current publication state.

Current status:

- revised SmartBudget workbook: owner-confirmed complete;
- revised RU Walkthrough: owner-confirmed complete;
- revised EN Walkthrough: owner-confirmed complete;
- rebuilt RU ZIP: owner-confirmed complete;
- rebuilt EN ZIP: owner-confirmed complete;
- replacement of existing review `ProductRelease 1.0` artifacts: complete;
- verification of new R2 bytes, SHA-256, size and active state: passed for
  RU release 3 and EN release 4, both version 1.0.

See [Gate 2 closeout](release_readiness.md#gate-2--review-productrelease-artifact-replacement)
for the dedicated review evidence.

The original documentation sprint authorized no review database changes,
release deletion, uploads or R2 changes. The reset and replacement were
completed in separately approved review-only operational tasks.

Status:

`Validated in the dedicated review environment. Gate 2 complete.`

## R49 — No universal refund-right waiver

Record the accepted planning principle:

SmartBudget must not use a universal statement implying that:

- payment;
- receipt of an email;
- issuance of a download link;
- opening the protected delivery page;
- downloading the workbook;

automatically removes all refund or withdrawal rights.

SmartBudget must not copy a generic marketplace statement such as:

“By receiving the digital product you lose the right to return it”

as a universal rule.

Checkout must provide clear information about delivery and access to the Refund/Cancellation Policy before payment.

Mandatory statutory rights must not be represented as universally waived.

Status:

`High; accepted UX/product principle. The owner completed the initial MVP
legal and market-risk assessment on 2026-12-04. This records the owner’s
decision, not independent legal certification.`

## R50 — Conditional immediate-supply consent

D4 approves a separate, initially unchecked express request for immediate
digital delivery on orders containing SmartBudget where legally applicable.
Keep it independent of Terms, Privacy, marketing and any applicable
early-start consent for consultation. The voluntary 14-day refund remains
available even where statutory withdrawal consequences differ. Preserve
mandatory defect and non-conformity rights. This consent concerns supply.

Persist the consent actually obtained with the order and reflect it in
purchase communication. Implementation and validation must cover applicable
scenarios, supply start, the no-consent path, and durable confirmation for
each relevant order composition. Do not infer legal applicability from
language, SKU, currency, citizenship or payment method.

Status:

`Deferred by the 2026-11-20 owner decision until a concrete legal requirement is established.`

The owner completed the initial MVP legal and market-risk assessment on
2026-12-04. R50 remains deferred for the approved launch scope. Reopen only on
a concrete new requirement or material change to target markets, seller status,
product behavior, payment flows, hosting, data flows, or applicable law.

## R51 — Product / consultation / bundle refund-consent separation

Record:

For the first public release, SmartBudget and standalone consultations
are separate purchases with separate Sales. The existing combined composition
is retained for historical records, but new public bundle checkout is disabled.

Digital-product supply rules and consultation-service cancellation rules must not be collapsed into one universal waiver.

Any applicable immediate-digital-supply consent applies only to the
digital-product component. Applicable early-start consent for consultation is
separate. Neither substitutes for the other component's rules.

Customer-facing wording must reflect the actual composition of the order.

For consultation-only purchases, use consultation cancellation/rescheduling/refund rules rather than digital-content waiver language.

The earlier bundle refund directions are retained as historical design
context. Bundle item-level refund accounting is deferred under the first-release
amendment. Applicable customer rights and exceptional operator procedures remain
in force.

Status:

`High; D4 decision complete. Separate purchases implemented. G15 synchronized
publication and release-environment acceptance remain open. The owner-approved
initial MVP legal and market-risk assessment is complete (2026-12-04).`

## R52 — Refund Policy revision before paid sales

Record:

The Refund Policy recovered in the 2026-10-28 audit remains valuable agreed commercial content.

However, it is no longer considered final publication-ready legal wording.

The 2026-10-29 research identified additional issues requiring review, including:

- Russian treatment of withdrawal from a digital product of proper quality;
- EU/EEA treatment of immediate digital-content supply;
- UK treatment of immediate digital-content supply;
- different treatment of digital products and services;
- possible required online withdrawal/cancellation functionality;
- seller-information sufficiency;
- mixed product + consultation orders.

Before paid public sales:

1. publish the [November 14 owner-approved candidate](#appendix-b--approved-refund-policy-publication-candidate) after implementation and validation;
2. the policy must be consistent with actual checkout behavior;
3. FAQ summaries must match it;
4. checkout summaries/links must match it;
5. purchase email wording must match it;
6. refund operations must not contradict it.

Do not silently rewrite the policy into supposedly legally final wording in this sprint.

The November 14 decision supersedes policy-only disclosure. Follow the
[seller-page and Checkout requirements](architecture/commerce_and_delivery.md#public-refund-policy-and-supply-consent-boundary).

Status:

`High; mandatory pre-sale policy publication and operational-consistency gate.
The owner-approved initial MVP legal and market-risk assessment is complete
(2026-12-04).`

## R53 — Applicable online withdrawal/cancellation path

The bilingual `/refund-request` route is implemented locally. It covers product
and standalone consultation purchases. Accept requests after
the voluntary no-reason SmartBudget refund deadline and show expiry to the
operator without blocking review of defects, non-conformity, statutory rights
or other applicable remedies. The customer policy specifies 14 calendar days
of payment confirmation, and a voluntary request within that window needs
no reason. The backend deadline follows the
[approved paid timestamp](architecture/commerce_and_delivery.md#voluntary-smartbudget-refund-eligibility-clock).
Persist the request, acknowledgement and operational evidence. Confirm submission to the
customer. Refund execution is a separate operator-controlled action.
Allow up to 64 characters in the purchase reference field so surrounding
whitespace survives pasting. The server trims it and validates the exact PAY reference.

Use the same acknowledgement on the confirmation page and in the receipt email,
in the request's saved language.

- **Product only (EN)** — Your refund request has been received. We will review it under the applicable refund terms and email you with the outcome.
- **Product only (RU)** — Ваш запрос на возврат получен. Мы рассмотрим его в соответствии с применимыми условиями возврата и сообщим вам о результате по электронной почте.
- **Consultation (EN)** — Your request has been received. We will verify the status of your scheduled consultation and review refund eligibility separately. You will receive an email with the outcome.
- **Consultation (RU)** — Ваш запрос получен. Мы проверим статус вашей запланированной консультации и отдельно рассмотрим возможность возврата. О результате мы сообщим вам по электронной почте.
- **Mixed, legacy, and unrecognized compositions (EN)** — Your request has been received. We will review it and email you with the outcome.
- **Mixed, legacy, and unrecognized compositions (RU)** — Ваш запрос получен. Мы рассмотрим его и сообщим вам о результате по электронной почте.

Feedback and support email remain available for support and fallback. Deliver
durable Telegram-first operator notifications with SMTP fallback and pending
request visibility under the [R53 architecture](architecture/commerce_and_delivery.md#approved-refund-rules-and-customer-requests-d4).

Status:

`High; R53-1 through R53-4B implemented locally, including weekday reminders. Deployment, live delivery and operational follow-up validation remain open.`

## R54 — Full-refund consequences for digital-product use

Record the accepted product direction.

SmartBudget is delivered as an autonomous Excel workbook.

After download, the customer can technically retain local copies even if payment is later refunded.

This technical limitation is accepted for the initial commercial release.

There is currently no factual evidence showing material abuse of this property.

After a full refund of the digital product, customer-facing policy should explain that the right to continue using the refunded product ends subject to:

- applicable law;
- the applicable licence terms.

The customer should be asked to:

- stop using the refunded product;
- delete retained copies.

This wording must not imply that mandatory consumer rights to withdrawal, refunds, defect remedies, or other statutory protections are restricted.

The site and product must not claim that SmartBudget can:

- remotely remove downloaded files;
- verify deletion from the customer's computer;
- inspect the customer's computer;
- disable already-downloaded copies remotely.

Preserve the following owner-approved policy direction for later legal/editorial finalization:

“После возврата полной стоимости цифрового продукта право его дальнейшего использования прекращается в соответствии с применимым законодательством и условиями лицензионного соглашения. Покупателю предлагается прекратить использование продукта и удалить сохранённые копии. Это условие не ограничивает обязательные права потребителя на отказ от покупки и возврат денежных средств.”

Do not mark this wording as legally finalized.

It remains subject to the same pre-sale review as R52.

Status:

`Medium; accepted product/policy direction, final legal wording pending review.`

## R55 — Defer anti-abuse activation controls

Record the explicit owner decision for the first commercial release.

Do NOT implement preventive technical restrictions solely to address the hypothetical risk that a refunded customer might keep using a downloaded workbook.

Specifically, do not add for the first release:

- seven-day activation periods;
- confirmation codes required after seven days;
- time-limited workbook access;
- remote activation;
- remote deactivation;
- DRM;
- mandatory server contact for continued use;
- another mechanism that could lock a legitimate customer out of their financial workbook.

Preserve the first-release commercial principle:

`one-time purchase -> immediate delivery of the complete product -> indefinite use of the paid version`

A lawful refund request is not abuse.

There is currently no evidence showing that post-refund continued use is a material commercial problem.

Any future anti-abuse mechanism may be reconsidered only after release if observed evidence justifies:

- customer friction;
- technical complexity;
- ongoing service dependency;
- privacy implications;
- legal review;
- risk of users losing access to their local financial files.

Status:

`Deferred post-release hypothesis; explicitly out of scope for the first commercial release.`

## Scope freeze after R55

`R01–R55` define the currently recovered and agreed pre-release SmartBudgetSite UI/UX requirement set.

After this documentation freeze:

- do not continue mining old chat history for additional speculative pre-release features;
- do not expand the release scope because of ordinary new ideas;
- proceed to implementation mapping and sequential delivery;
- genuine defects, architecture conflicts, legal blockers, security problems, or correctness issues discovered during implementation may still be escalated;
- ordinary enhancements that are not required for first-release correctness should be deferred post-release.

This is intended to stop uncontrolled pre-release scope expansion.


## Architecture compatibility and remaining implementation

This check separates the approved decisions from current behavior. The
recovered copy remains available as source material.

| Requirement | Approved boundary and current gap | Remaining work |
| --- | --- | --- |
| R08/R34, section 5.1.7 | D1 allows a database-owned price in the concluding Landing section. Hero is price-free and Buy owns package selection. | G9 implemented locally; release-environment price validation remains open |
| R41/R42/R51/R52, Appendix B | The November amendments require separate public purchases. Full-Sale refunds and paid-Sale capability checks are implemented. Earlier bundle refund directions are retained as history. | Validate separate-purchase refunds and independent SmartBudget access. Bundle item accounting is deferred |
| R42/R51, Appendix A section 4 | One Lava.top refund action per transaction is an execution limit. D4 permits an alternative method for a later required refund only with explicit customer agreement and evidence. | Validate later-request handling and record evidence. The one-operation-per-Sale constraint remains; alternative confirmation is implemented locally |
| R06/R23/R38/R40/R51 | D3 approves standalone `ServiceAddon` and separate service provider mapping. Product-only and standalone consultation initiation are implemented locally. | Validate provider and paid entitlement behavior in the release environment |
| R35/R40 | D5 approves persisted Sale-level order language. G13 uses that snapshot for localized rendering. | Release-environment delivery validation |
| R49–R53 | D4 approves separate applicable supply and early-start consents, durable order evidence, and persisted customer request/confirmation. | R50 implementation remains deferred for the approved initial MVP scope. The owner-approved legal and market-risk assessment is complete (2026-12-04); reopen only for a concrete new requirement or material scope change. R53 intake is implemented locally. Synchronize the policy with actual behavior |
| R48 | ProductRelease identity `(product_id, version)` is immutable/idempotent; differing filename, size, SHA-256 or normalized notes conflict; unique opaque keys prevent overwrites | Review replacement and verification completed at version 1.0 after zero-reference inspection. Retain immutable identity and distinct R2 keys for later releases |

Product-release evidence checked in `app/models/product_release.py` (unique
product/version identity), `app/services/product_release_service.py`
(`upload_release`, `_resolve_existing_release`, `_material_inputs_match`, unique
attempt token and verified publication), and the documented release/storage
contract. This was static inspection only, not review DB/R2 inspection.

R35–R40 remain compatible with item-owned entitlements, separate protected
capabilities and one post-payment purchase email per Sale. A consultation purchase
email is distinct from later Calendly booking confirmation. R33's removal of
three-attempt wording from public copy does not remove the backend retry limit.
R39's required guest/platform/reschedule validation is not closed merely by the
repository's earlier manual Google Meet/Calendly evidence. R55 preserves the
existing local-first product boundary; it adds no activation dependency.

Remaining editorial and validation work includes missing microcopy, assets,
internal routes and platform/fallback evidence. Apply [D6 terms](architecture/commerce_and_delivery.md#release-updates-and-support-d6)
to the commercial FAQ and related copy. D2 sets the public-support boundary.
G2B implements and validates the approved contact changes under UX-001.
Implementation groups belong in `current_state.md`.

## Appendix B — Approved Refund Policy publication candidate

Owner-approved on 2026-11-14 and amended in Sections 5 and 7 on 2026-11-20. This
bilingual revision supersedes the recovered October 28 policy in Appendix A.
G15-B renders this candidate at `/legal/refund-policy`. The date placeholders
below are replaced on the page by the owner-approved publication date in
[release configuration](operations.md#configuration-completion-rule).
Production publication and release-environment acceptance remain open. The
owner-approved initial MVP legal and market-risk assessment is complete
(2026-12-04); no independent legal certification is claimed.

### SmartBudget — Политика отмены и возвратов

**Последнее обновление:** [дата публикации]

#### 1. Общие положения

Настоящая Политика отмены и возвратов распространяется на цифровые продукты SmartBudget и индивидуальные консультации, приобретённые через сайт SmartBudget.

Состав, стоимость, функциональные возможности и другие условия конкретного продукта или услуги определяются описанием предложения, доступным покупателю до оплаты.

Мы заинтересованы в том, чтобы покупатели могли пользоваться приобретёнными продуктами и получать оплаченные услуги. Если возникает проблема, мы стремимся найти разумное решение: предоставить техническую помощь, восстановить доступ к покупке, перенести консультацию или оформить возврат денежных средств.

Обращения рассматриваются добросовестно, с учётом условий покупки и применимого законодательства.

Настоящая Политика предусматривает добровольные условия возврата и не ограничивает обязательные права покупателей.

#### 2. Цифровые продукты

Цифровые продукты SmartBudget предоставляются в электронном виде.

Состав, функциональные возможности, совместимость, условия получения и использования конкретного продукта указываются в его описании до покупки.

Приобретение SmartBudget предоставляет право бессрочного использования оплаченной версии продукта на условиях применимого лицензионного соглашения, если это право не прекратилось на законном основании.

##### 2.1. Технические проблемы и несоответствие описанию

Если приобретённый продукт не открывается, работает некорректно или не соответствует заявленным характеристикам, обратитесь в службу поддержки. Мы поможем разобраться в проблеме и, по возможности, устранить её.

В зависимости от обстоятельств возможны предоставление исправленной версии продукта, возврат денежных средств или другие предусмотренные законодательством способы защиты прав покупателя.

Обращение в техническую поддержку и выполнение диагностических действий не являются обязательным предварительным условием для предъявления требований, предусмотренных применимым законодательством.

Для диагностики могут потребоваться сведения о версии Microsoft Excel, описание проблемы и снимок экрана. Мы не требуем предоставлять заполненный личный бюджет или другую персональную финансовую информацию, не необходимую для решения вопроса.

##### 2.2. Добровольный возврат в течение 14 дней

**Вы можете получить полный возврат стоимости SmartBudget без объяснения причин в течение 14 календарных дней с момента подтверждения оплаты.**

Это право действует независимо от того, скачали ли вы файл, открывали ли его или начали использовать продукт.

Для добровольного возврата не требуется наличие технического недостатка или несоответствия описанию.

Подать запрос можно через форму, указанную в разделе 4 настоящей Политики.

По истечении 14-дневного срока добровольная гарантия возврата без объяснения причин прекращается. При этом сохраняются все предусмотренные применимым законодательством права покупателя, включая требования, связанные с недостатками и несоответствием продукта договору.

##### 2.3. Совместимость

SmartBudget предназначен для использования в поддерживаемых настольных версиях Microsoft Excel для Windows с необходимой поддержкой VBA и ActiveX.

Перед оплатой ознакомьтесь с опубликованными системными требованиями и ограничениями совместимости.

Использование неподдерживаемого программного обеспечения само по себе не свидетельствует о недостатке продукта, если соответствующие ограничения были ясно и достоверно раскрыты до покупки.

Если сведения о совместимости оказались неточными или неполными, обращение рассматривается с учётом применимого законодательства и прав покупателя.

##### 2.4. Доставка и скачивание

После подтверждения оплаты покупателю направляется электронное письмо с защищённой ссылкой для скачивания приобретённого продукта.

Срок действия ссылки составляет **24 часа с момента подтверждения оплаты**.

Истечение срока действия ссылки не прекращает право использования приобретённой версии SmartBudget.

Если письмо не поступило, ссылка не работает или срок её действия истёк, обратитесь в службу поддержки. Мы проверим покупку и поможем восстановить доступ к продукту, если соответствующее право сохраняется.

##### 2.5. Лицензия, обновления и поддержка

Приобретённая версия SmartBudget предоставляется для бессрочного использования в соответствии с лицензионным соглашением.

Новые коммерческие версии продукта, включая последующие крупные релизы, могут продаваться отдельно. Покупка одной версии не предоставляет автоматического права на бесплатное получение будущих коммерческих релизов.

Предоставление исправленного файла для устранения недостатка ранее приобретённой версии не считается покупкой нового коммерческого релиза.

Мы не гарантируем бесплатное предоставление всех будущих функциональных обновлений.

Обычная техническая поддержка по вопросам покупки, получения файла, открытия продукта и технических ошибок предоставляется через службу поддержки.

Индивидуальная помощь с настройкой личного бюджета, финансовым планированием и использованием продукта для конкретных задач может предоставляться в рамках отдельной платной консультации.

#### 3. Консультации

SmartBudget предоставляет платные индивидуальные консультации в онлайн-формате. Продолжительность, содержание, стоимость и условия записи указываются в описании услуги до покупки.

После подтверждения оплаты покупатель получает инструкции и персональную защищённую ссылку для записи на консультацию.

##### 3.1. Перенос встречи

Если ваши планы изменились, вы можете перенести консультацию на другое доступное время по ссылке из подтверждения бронирования Calendly, если соответствующая функция доступна, либо обратившись в службу поддержки.

Просим сообщать о необходимости переноса заблаговременно, чтобы мы могли согласовать удобное время.

Перенос уже забронированной встречи сам по себе не является основанием для дополнительной оплаты.

##### 3.2. Отмена до начала консультации

**Вы можете отказаться от консультации до начала её проведения и получить полный возврат оплаченной стоимости услуги.**

Это правило действует независимо от того, забронировали ли вы время встречи или ещё не воспользовались ссылкой для записи.

Для возврата денежных средств направьте запрос через специальную форму на сайте SmartBudget, указанную в разделе 4 настоящей Политики.

Если встреча уже забронирована, мы обеспечим её отмену. Самостоятельно отменять встречу в Calendly перед подачей запроса на возврат не требуется.

Отмена бронирования в Calendly сама по себе не инициирует возврат денежных средств.

Бронирование времени, подготовка к встрече или изменение ваших планов не являются основаниями для удержания части стоимости консультации, которая ещё не началась.

Порядок рассмотрения обращения и сроки возврата приведены в разделах 4 и 5.

##### 3.3. После проведения консультации

Если консультация проведена надлежащим образом и в соответствии с согласованными условиями, последующее изменение решения покупателя само по себе не предусматривает добровольного возврата оплаты.

Если консультация не состоялась по нашей причине, была оказана ненадлежащим образом или не соответствовала согласованным условиям, обратитесь в службу поддержки.

Мы рассмотрим обстоятельства и предложим соответствующее решение, включая повторную встречу, возврат оплаты или другие средства защиты, предусмотренные применимым законодательством.

##### 3.4. Технические проблемы со связью

Если консультация не состоялась или была существенно прервана из-за технических проблем, сообщите об этом в службу поддержки.

В зависимости от обстоятельств мы можем предложить восстановить соединение, продолжить встречу, перенести её на другое время либо оформить частичный или полный возврат с учётом фактически оказанной услуги и применимого законодательства.

Технические проблемы не ограничивают обязательные права покупателя.

#### 4. Порядок обращения

Для запроса отмены покупки или возврата денежных средств воспользуйтесь специальной формой возврата на сайте SmartBudget (`/refund-request`).

Укажите адрес электронной почты, использованный при покупке, и сведения, позволяющие определить заказ.

При запросе добровольного возврата SmartBudget в течение 14 календарных дней объяснять причину не требуется. В остальных случаях вы можете описать обстоятельства обращения, чтобы мы могли определить применимые условия возврата.

После отправки формы вы получите подтверждение регистрации обращения. Подача запроса не означает, что возврат денежных средств уже выполнен.

Если форма временно недоступна, направьте обращение по адресу support@neocitrix.com.

Не отправляйте пароли, полные реквизиты банковских карт, заполненные файлы личного бюджета или другие финансовые сведения, не относящиеся к обращению.

#### 5. Сроки рассмотрения обращений и возврата денежных средств

##### 5.1. Рассмотрение обращения

Мы стремимся предоставить первый ответ на обращение в течение **3 рабочих дней** с момента его получения.

Обычное рассмотрение запроса на отмену покупки или возврат денежных средств, как правило, завершается в течение **5 рабочих дней** с момента получения обращения.

Если для рассмотрения потребуется дополнительная проверка или информация, мы сообщим об этом покупателю.

Для целей указанных сроков обслуживания рабочими днями считаются дни с понедельника по пятницу.

Указанные сроки являются целевыми стандартами обслуживания. Они не ограничивают права покупателя и не продлевают обязательные сроки, установленные применимым законодательством.

##### 5.2. Оформление возврата

Если возврат денежных средств согласован или предусмотрен применимым законодательством, мы организуем его без необоснованной задержки и с соблюдением обязательных законных сроков.

Возврат, как правило, осуществляется первоначальным способом оплаты.

Если возврат первоначальным способом невозможен, мы согласуем с покупателем допустимый альтернативный способ возврата и зафиксируем соответствующее согласие.

После оформления возврата мы предоставим покупателю имеющуюся подтверждённую информацию о его статусе.

##### 5.3. Зачисление денежных средств

Оформление возврата не означает, что денежные средства уже поступили на счёт или карту покупателя.

Обычно зачисление денежных средств после проведения возврата занимает **до 10 рабочих дней**. Фактический срок зависит от участвующих банков, платёжного метода и особенностей обработки операции.

Ориентировочный срок зачисления не изменяет обязательные сроки исполнения обязанности продавца, предусмотренные применимым законодательством.

Если деньги не поступили в ожидаемый срок, обратитесь по адресу support@neocitrix.com. Мы проверим доступную информацию о возврате и поможем разобраться в ситуации.

#### 6. Использование цифрового продукта после возврата

После возврата полной стоимости SmartBudget право дальнейшего использования соответствующего цифрового продукта прекращается в соответствии с применимым законодательством и условиями лицензионного соглашения.

Если право использования прекратилось, покупатель обязан прекратить использование продукта и удалить сохранённые копии файла со своих устройств и носителей информации.

Мы не требуем предоставлять доступ к личному компьютеру, финансовым документам или другим персональным данным для проверки удаления файла.

Возврат стоимости консультации, приобретённой отдельно, не затрагивает право использования SmartBudget, приобретённого по другой покупке.

Настоящие условия не ограничивают обязательные права потребителей, предусмотренные применимым законодательством.

#### 7. Обязательные права покупателей

Настоящая Политика предусматривает добровольные условия возврата, которые дополняют, но не заменяют обязательные права покупателей, установленные применимым законодательством.

В зависимости от обстоятельств покупки и применимого законодательства покупатель может иметь дополнительные права, включая право на отказ от дистанционного договора, возврат денежных средств и предусмотренные законом способы защиты при недостатках или несоответствии товара либо услуги согласованным условиям.

Для цифрового содержимого и услуг могут действовать различные правила отказа от договора, начала исполнения и предоставления согласия покупателя.

Необходимость отдельного согласия на немедленное предоставление цифрового продукта определяется применимым законодательством. Это не ограничивает добровольное право на полный возврат стоимости SmartBudget в течение 14 календарных дней, предусмотренное разделом 2 настоящей Политики.

Условия отмены консультаций применяются отдельно от правил предоставления цифровых продуктов.

Если какое-либо положение настоящей Политики противоречит обязательным нормам применимого законодательства, преимущественную силу имеют соответствующие нормы закона.

#### 8. Изменения Политики

Актуальная редакция настоящей Политики публикуется на сайте SmartBudget с указанием даты последнего обновления.

Мы можем изменять Политику в связи с развитием продуктов и услуг, изменением законодательства или условий обслуживания покупателей.

Изменения применяются к покупкам, совершённым после вступления новой редакции в силу. Условия уже совершённых покупок не могут быть ухудшены задним числом.

Все обязательные права покупателей, предусмотренные применимым законодательством, сохраняются независимо от изменений настоящей Политики.

#### 9. Сведения о продавце и контакты

Продавцом цифровых продуктов SmartBudget и исполнителем консультационных услуг является Хохлов Андрей Александрович — физическое лицо, применяющее специальный налоговый режим «Налог на профессиональный доход» (самозанятый).

Полные сведения о продавце, включая адрес и контактный телефон, представлены на странице «Юридическая информация» (`/legal/seller-information`).

**Электронная почта:** support@neocitrix.com.

**Общие вопросы:** Форма обратной связи (`/feedback`).

**Отмена покупки и возврат денежных средств:** Форма возврата (`/refund-request`).

### SmartBudget — Cancellation and Refund Policy

**Last updated:** [publication date]

#### 1. General Provisions

This Cancellation and Refund Policy applies to SmartBudget digital products and individual consultations purchased through the SmartBudget website.

The contents, price, features, and other terms of each product or service are specified in the offer available to customers before payment.

We want customers to be able to use the products they purchase and receive the services they pay for. If a problem occurs, we aim to find a reasonable solution, including technical assistance, restoring access to a purchase, rescheduling a consultation, or processing a refund.

We review requests in good faith, taking into account the purchase terms and applicable law.

This Policy provides voluntary refund terms and does not limit mandatory consumer rights.

#### 2. Digital Products

SmartBudget digital products are delivered electronically.

The contents, features, compatibility, delivery arrangements, and terms of use for each product are described before purchase.

Purchasing SmartBudget grants the right to use the purchased version indefinitely under the applicable licence agreement, unless that right is lawfully terminated.

##### 2.1. Technical Issues and Non-Conformity

If your purchased product does not open, works incorrectly, or does not match its stated specifications, please contact support. We will help investigate the issue and, where possible, resolve it.

Depending on the circumstances, appropriate remedies may include a corrected version of the product, a refund, or other remedies available under applicable law.

Contacting technical support or performing troubleshooting steps is not a mandatory prerequisite for exercising statutory consumer rights.

We may ask for your Microsoft Excel version, a description of the issue, or a screenshot to help diagnose a problem. We do not require your completed personal budget workbook or unrelated personal financial information.

##### 2.2. Voluntary 14-Day Refund

**You may request a full refund of your SmartBudget purchase without giving a reason within 14 calendar days of payment confirmation.**

This right applies whether or not you have downloaded, opened, or started using the product.

A technical defect or non-conformity is not required to qualify for this voluntary refund.

You can submit your request using the form described in Section 4 of this Policy.

After the 14-day period, the voluntary no-reason refund guarantee expires. All mandatory consumer rights remain available, including remedies for defects or non-conformity under applicable law.

##### 2.3. Compatibility

SmartBudget is designed for supported desktop versions of Microsoft Excel for Windows with the necessary VBA and ActiveX functionality.

Please review the published system requirements and compatibility limitations before purchasing.

Using unsupported software does not, by itself, establish a product defect where the relevant limitations were clearly and accurately disclosed before purchase.

If compatibility information was inaccurate or incomplete, we will review your request in accordance with applicable law and consumer rights.

##### 2.4. Delivery and Download

After payment confirmation, we send an email containing a secure download link for the purchased product.

The link remains valid for **24 hours after payment confirmation**.

Expiry of the download link does not terminate your right to use the purchased SmartBudget version.

If the email does not arrive, the link fails, or it expires, please contact support. We will verify your purchase and help restore access where your entitlement remains valid.

##### 2.5. Licence, Updates, and Support

The purchased SmartBudget version is licensed for indefinite use under the applicable licence agreement.

New commercial versions, including future major releases, may be sold separately. Purchasing one version does not automatically entitle the customer to free access to future commercial releases.

Providing a corrected file to remedy a defect in a previously purchased version does not constitute a purchase of a new commercial release.

We do not guarantee that all future feature updates will be provided free of charge.

Ordinary technical support covers purchase, delivery, downloading, opening the product, and technical issues.

Individual assistance with setting up a personal budget, financial planning, or using the product for specific needs may be offered as a separate paid consultation.

#### 3. Consultations

SmartBudget offers paid individual consultations online. The duration, scope, price, and booking terms are described before purchase.

Following payment confirmation, the customer receives instructions and a personal secure link to book a consultation.

##### 3.1. Rescheduling

If your plans change, you may reschedule your consultation to another available time using the link in your Calendly booking confirmation, where the feature is available, or by contacting support.

Please provide as much advance notice as reasonably possible so that we can arrange a suitable time.

Rescheduling an existing appointment does not, by itself, result in an additional charge.

##### 3.2. Cancellation Before the Consultation Starts

**You may cancel your consultation before it begins and receive a full refund of the amount paid for the service.**

This applies whether you have already booked an appointment or have not yet used your booking link.

To request a refund, submit a request through the dedicated form on the SmartBudget website, as described in Section 4 of this Policy.

If an appointment has already been booked, we will arrange its cancellation. You do not need to cancel your Calendly booking before submitting the refund request.

Canceling an appointment in Calendly does not itself initiate a monetary refund.

Reserving an appointment, preparing for a session, or a change in your plans does not justify withholding part of the consultation fee for a session that has not yet started.

The request procedure and refund processing times are described in Sections 4 and 5.

##### 3.3. After a Completed Consultation

If a consultation has been properly delivered in accordance with the agreed terms, a subsequent change of mind does not, by itself, qualify for a voluntary refund.

If the consultation did not take place due to circumstances on our side, was not properly delivered, or did not meet the agreed terms, please contact support.

We will review the circumstances and offer an appropriate resolution, which may include another session, a refund, or other remedies available under applicable law.

##### 3.4. Technical Connection Issues

If a consultation cannot take place or is substantially interrupted due to technical difficulties, please contact support.

Depending on the circumstances, we may offer to reconnect, continue the session, reschedule it, or provide a partial or full refund, taking into account any services already provided and applicable law.

Technical difficulties do not limit mandatory consumer rights.

#### 4. How to Request a Cancellation or Refund

To request a purchase cancellation or refund, use the dedicated refund request form on the SmartBudget website (`/refund-request`).

Provide the email address used for the purchase and information sufficient to identify your order.

You do not need to give a reason when requesting a voluntary SmartBudget refund within 14 calendar days of payment confirmation. For other requests, you may describe the circumstances so that we can assess the applicable refund terms.

After submitting the form, you will receive confirmation that your request has been registered. Submitting a request does not mean that the monetary refund has already been processed.

If the form is temporarily unavailable, contact support@neocitrix.com.

Do not provide passwords, full payment card details, completed personal budget workbooks, or unrelated financial information.

#### 5. Request Review and Refund Processing Times

##### 5.1. Request Review

We aim to provide an initial response within **3 business days** of receiving your request.

A standard cancellation or refund request will normally be reviewed within **5 business days** of receipt.

If additional information or investigation is required, we will notify you.

For these service targets, business days are Monday through Friday.

These timeframes are customer service targets. They do not restrict customer rights or extend mandatory deadlines under applicable law.

##### 5.2. Refund Processing

If a refund is approved or required under applicable law, we will arrange it without undue delay and within any applicable mandatory legal deadlines.

Refunds are normally processed using the original payment method.

If a refund through the original payment method is unavailable, we will agree on a legally permissible alternative with the customer and record their consent.

Once the refund has been processed, we will provide the customer with available verified information about its status.

##### 5.3. Bank Settlement

A refund being processed does not mean that the funds have already reached the customer's bank account or payment card.

Funds are typically credited within **10 business days** after the refund has been processed. Actual timing depends on the banks involved, the payment method, and transaction processing arrangements.

This estimated settlement period does not alter any mandatory legal deadlines applicable to the seller.

If the funds have not arrived within the expected period, please contact support@neocitrix.com. We will review the available refund information and help investigate the issue.

#### 6. Using Digital Products After a Refund

Following a full refund of SmartBudget, the right to continue using the corresponding digital product ends in accordance with applicable law and the licence agreement.

Where the right to use the product has ended, the customer must stop using it and delete retained copies of the file from their devices and storage media.

We do not require access to your personal computer, financial documents, or other personal data to verify file deletion.

A refund for a separately purchased consultation does not affect your right to use SmartBudget purchased in a separate transaction.

Nothing in these terms limits mandatory consumer rights under applicable law.

#### 7. Mandatory Consumer Rights

This Policy provides voluntary refund terms that supplement, rather than replace, mandatory consumer rights under applicable law.

Depending on the circumstances of the purchase and the applicable law, customers may have additional rights, including rights to withdraw from a distance contract, obtain a refund, or seek statutory remedies for defective or non-conforming products or services.

Different withdrawal, performance, and consent requirements may apply to digital content and services.

Whether separate consent is required for immediate digital product delivery depends on applicable law. This does not limit the voluntary right to a full SmartBudget refund within 14 calendar days, as described in Section 2 of this Policy.

Consultation cancellation terms apply separately from digital product supply rules.

If any provision of this Policy conflicts with mandatory applicable law, the relevant legal requirements prevail.

#### 8. Policy Updates

The current version of this Policy is published on the SmartBudget website, together with its last updated date.

We may revise this Policy to reflect changes in our products and services, applicable law, or customer service arrangements.

Changes apply to purchases made after the revised Policy takes effect. The terms of purchases already completed will not be made less favorable retroactively.

All mandatory consumer rights under applicable law remain unaffected by changes to this Policy.

#### 9. Seller Information and Contact Details

SmartBudget digital products and consultation services are provided by Andrey Alexandrovich Khokhlov, an individual registered under the Russian professional income tax regime (self-employed).

Full seller details, including the geographical address and contact telephone number, are available on the Legal Information (`/legal/seller-information`) page.

**Email:** support@neocitrix.com.

**General inquiries:** Contact form (`/feedback`).

**Purchase cancellations and refunds:** Refund request form (`/refund-request`).


## Приложение А. Полный сохранённый текст политики отмены и возвратов

Historical source material. The [approved publication candidate](#appendix-b--approved-refund-policy-publication-candidate) supersedes this October 28 revision.

Источник C: SmartBudget_Refund_Policy_RU_EN_2026-10-28.md. Ниже сохранён его полный текст, изменён только уровень Markdown-заголовков для вложения в настоящий документ. Это согласованное коммерческое содержание с исходной оговоркой о непроверенной юридической полноте. Новая правовая экспертиза при восстановлении не проводилась. Включение текста не разрешает считать открытые вопросы раздела 8 закрытыми.



### SmartBudget — Политика отмены и возвратов / Cancellation and Refund Policy

**Редакция:** 28 октября 2026 г. / October 28, 2026  
**Статус:** согласованное коммерческое содержание; юридическая полнота для конкретных рынков до первой продажи не подтверждена.  
**Конфиденциальность:** домашний адрес продавца намеренно не включён по явному решению владельца.

---

### Русская версия

#### 1. Общие положения

Настоящая Политика отмены и возвратов распространяется на все цифровые продукты линейки SmartBudget, персональные консультации и совместные покупки продукта и консультации, оформленные через сайт SmartBudget. Условия конкретного продукта или услуги определяются описанием предложения на момент покупки.

Продавец продуктов и исполнитель консультационных услуг — **Хохлов Андрей Александрович**, физическое лицо, Россия.

Мы заинтересованы в том, чтобы покупатели могли пользоваться приобретёнными продуктами и получать оплаченные услуги. Если возникает проблема, мы стремимся найти разумное решение: помочь с настройкой, восстановить доступ, перенести консультацию либо рассмотреть возврат.

Каждое обращение рассматривается индивидуально и добросовестно, с учётом обстоятельств покупки и применимого законодательства. Настоящая Политика не ограничивает обязательные права потребителей.

#### 2. Возврат за цифровые продукты

Цифровые продукты SmartBudget предоставляются в электронном виде. Состав, функциональные возможности, совместимость, срок использования и условия получения каждого продукта указываются в его описании на момент покупки.

##### 2.1. Технические проблемы и несоответствие описанию

Если приобретённый продукт не запускается, работает некорректно или не соответствует заявленным характеристикам, обратитесь в поддержку. Мы поможем разобраться в проблеме и, по возможности, устранить её.

Если недостаток или существенное несоответствие заявленным характеристикам не удаётся устранить в разумный срок, мы рассмотрим возврат оплаты или другое предусмотренное законом решение. Обращение в техническую поддержку не отменяет и не приостанавливает обязательные права и законные сроки покупателя.

Для диагностики могут потребоваться версия программного обеспечения, описание ошибки и снимок экрана. Предоставлять заполненный бюджет или личные финансовые сведения не требуется, если это не необходимо для решения вопроса.

##### 2.2. Изменение решения о покупке

После предоставления цифрового продукта покупатель может сохранить локальную копию. Поэтому мы не предоставляем дополнительную безусловную коммерческую гарантию возврата исключительно в случае, когда покупатель передумал использовать исправный продукт, соответствующий описанию.

При этом вы можете обратиться в поддержку: мы рассмотрим ситуацию добросовестно. Все предусмотренные законом права на отказ от дистанционной покупки, возврат оплаты и другие средства защиты сохраняются. Само скачивание или оплата не являются основанием для отклонения обязательного требования потребителя.

##### 2.3. Совместимость

Перед оплатой ознакомьтесь с опубликованными системными требованиями соответствующего продукта. Использование неподдерживаемой операционной системы или программного обеспечения само по себе не свидетельствует о недостатке, если ограничения были ясно и достоверно раскрыты до покупки. Если информация о совместимости оказалась неточной или неполной, мы рассмотрим обращение с учётом прав покупателя.

##### 2.4. Проблемы с доставкой и скачиванием

Если письмо с доступом не пришло, ссылка не работает или срок её действия истёк, обратитесь в поддержку. Мы проверим покупку и поможем получить оплаченный продукт, если соответствующее право сохраняется. Срок действия технической ссылки сам по себе не прекращает право использовать уже приобретённый продукт.

#### 3. Консультации

Формат, продолжительность и стоимость консультации указаны в предложении на момент покупки. Консультации проводятся онлайн.

##### 3.1. Перенос встречи

Если планы изменились, вы можете запросить перенос на другое доступное время — через функцию переноса в подтверждении бронирования, если она доступна, или через поддержку. Просим сообщать о переносе заблаговременно.

##### 3.2. Отмена до встречи

Если вы хотите отменить ещё не проведённую консультацию, направьте обращение в поддержку. Возможность и размер возврата рассматриваются с учётом применимого законодательства, фактически оказанных услуг и подтверждённых расходов, если их удержание допускается законом. Само бронирование времени не означает автоматического удержания всей стоимости встречи.

##### 3.3. После проведённой встречи

Если консультация надлежащим образом проведена, изменение решения покупателя само по себе обычно не является основанием для добровольного возврата. Если услуга не состоялась по нашей причине, оказана ненадлежащим образом или не соответствует согласованным условиям, сообщите об этом: мы рассмотрим претензию и предусмотренные законом способы решения вопроса.

##### 3.4. Технические проблемы со связью

Если встреча не состоялась или существенно прервалась из-за проблем со связью, сообщите нам. В зависимости от обстоятельств возможны повторное подключение, продолжение, перенос, частичный или полный возврат с учётом уже оказанной части услуги и законодательства.

#### 4. Совместная покупка продукта и консультации

Если продукт и консультация оплачены одним заказом, обращение может касаться всего заказа либо отдельной позиции. Мы рассматриваем такие обращения индивидуально с учётом приобретённых прав, уже оказанных услуг и требований закона.

При согласованном возврате только за одну позицию права на оставшиеся оплаченные позиции сохраняются, если законом не предусмотрено иное. При полном возврате за весь заказ ещё не проведённая консультация отменяется. Последствия возврата цифрового продукта описаны в разделе 7.

Платёжный сервис может устанавливать ограничения на количество операций возврата, но они не отменяют обязательные права покупателя.

#### 5. Порядок обращения

Направьте обращение через **форму обратной связи на сайте SmartBudget** или по адресу **support@neocitrix.com**. Укажите email, использованный при покупке, продукт или услугу и краткое описание ситуации. При необходимости мы запросим дополнительные сведения, разумно необходимые для рассмотрения вопроса.

Не отправляйте пароли, полные данные платёжных карт или личные финансовые сведения, не относящиеся к проблеме.

Мы рассматриваем обращения добросовестно и не стремимся создавать препятствий для обоснованного возврата. При объективных признаках недостоверных сведений или злоупотребления можем запросить разъяснения, не ограничивая обязательные права покупателя.

#### 6. Сроки ответа и возврата

Мы стремимся предоставить первый ответ **в течение 2 рабочих дней**, а обычное рассмотрение завершить **в течение 5 рабочих дней** с момента обращения, если не требуется дополнительная проверка. Для целей этих сроков рабочими считаются понедельник–пятница, кроме официальных нерабочих праздничных дней России.

Если потребуется дополнительное время, мы сообщим об этом. Указанные сроки — стандарты обслуживания; они не продлевают установленные законом сроки и не отменяют обязательные сроки платёжного сервиса.

Согласованный или предусмотренный законом возврат оформляется без необоснованной задержки, обычно первоначальным способом оплаты. По информации платёжного провайдера Lava.top, после оформления операции зачисление денег банком покупателя может занять **до 10 рабочих дней**. Этот банковский срок не изменяет законные сроки исполнения обязанности продавца.

Если деньги не поступили, обратитесь в поддержку для уточнения статуса.

#### 7. Использование цифрового продукта после возврата

Если в результате полного возврата прекращается право на использование соответствующего цифрового продукта, покупатель должен прекратить его использование и распространение согласно условиям приобретения и применимому законодательству. Это не затрагивает другие законно приобретённые продукты и услуги.

Мы не требуем доступа к личному компьютеру или финансовым данным для подтверждения прекращения использования.

#### 8. Обязательные права покупателей

Права покупателя определяются применимым законодательством, в том числе обязательными нормами защиты потребителей.

**ЕС / ЕЭЗ.** Если применяются правила ЕС о дистанционных договорах, потребитель обычно вправе отказаться от договора без объяснения причин в течение 14 календарных дней, за предусмотренными законом исключениями. Для цифрового содержимого без материального носителя утрата права на отказ после начала предоставления возможна только при соблюдении обязательных условий, в том числе предварительного явного согласия, признания последствий и требуемого подтверждения. Для услуг действуют отдельные правила начала исполнения, частично оказанной услуги и полного исполнения. Права при несоответствии цифрового продукта договору сохраняются.

**Великобритания.** При применимости британских правил дистанционных договоров действуют предусмотренные законом сроки отказа, как правило 14 календарных дней, и специальные требования к согласию на предоставление цифрового контента до окончания периода отказа. Права при недостатках цифрового продукта или ненадлежащих услугах сохраняются.

**Россия и другие страны.** Применяются соответствующие обязательные нормы о цифровом содержимом, программном обеспечении, услугах, недостатках и отказе от договора в случаях, когда они относятся к конкретной покупке.

Если положение настоящей Политики противоречит обязательным нормам применимого закона, преимущество имеет закон.

#### 9. Изменения Политики

Действующая редакция публикуется на сайте SmartBudget. Мы можем обновлять её при изменении законодательства, продуктов, услуг или платёжных процедур. Изменения не ограничивают ранее возникшие обязательные права покупателей.

#### 10. Контактные сведения

**Продавец и исполнитель:** Хохлов Андрей Александрович  
**Статус:** физическое лицо  
**Местонахождение:** Россия, г. Москва, г. Троицк  
**Поддержка:** support@neocitrix.com  
**Форма обратной связи:** на сайте SmartBudget

---

### English version

#### 1. General Provisions

This Cancellation and Refund Policy applies to all digital products in the SmartBudget range, personal consultations, and combined purchases made through the SmartBudget website. The scope and terms of each particular product or service are those presented at the time of purchase.

The seller of digital products and provider of consultations is **Khokhlov Andrey**, an individual based in Russia.

We want customers to be able to use the products they purchase and receive the services they pay for. If a problem occurs, we aim to find a reasonable solution: offer assistance, restore delivery access, reschedule a consultation, or review a refund request.

We consider each request fairly and individually, taking into account the circumstances and applicable law. Nothing in this Policy limits mandatory consumer rights.

#### 2. Digital Products

SmartBudget digital products are delivered electronically. Each product's contents, features, compatibility, duration of use, and delivery terms are described in its offer at the time of purchase.

##### 2.1. Technical Issues and Non-Conformity

If your product does not open, works incorrectly, or does not match its stated specifications, please contact support. We will help investigate the issue and, where possible, resolve it.

If a defect or material non-conformity cannot be remedied within a reasonable time, we will consider a refund or another remedy as required by applicable law. Contacting support does not waive or suspend statutory rights or deadlines.

We may ask for software versions, a description of the problem, or a screenshot. You do not need to disclose your completed budget or personal financial data unless genuinely necessary to resolve the issue.

##### 2.2. Change of Mind

A customer may retain a local copy after a digital product has been delivered. We therefore do not offer an additional unconditional voluntary money-back guarantee solely because the customer changes their mind about a functioning product that matches its description.

You may still contact support, and we will review the circumstances fairly. All mandatory rights of withdrawal, refunds, and other remedies remain available. Payment or downloading alone does not justify rejecting a mandatory consumer claim.

##### 2.3. Compatibility

Please review the published system requirements before buying. Use on an unsupported operating system or software version does not itself constitute a defect if the restrictions were clearly and accurately disclosed before purchase. If compatibility information was inaccurate or incomplete, we will review your request with regard to your rights.

##### 2.4. Delivery and Download Problems

If you do not receive your access email, the download link fails, or it expires, contact support. We will verify the purchase and help deliver the product where your entitlement remains valid. Expiry of a technical download link does not itself terminate your rights to a purchased product.

#### 3. Consultations

The format, duration, and price of consultations are provided in the offer at purchase. Consultations take place online.

##### 3.1. Rescheduling

If your plans change, you can request another available appointment using the rescheduling option in your booking confirmation, where available, or by contacting support. Please give notice as early as possible.

##### 3.2. Cancellation Before a Session

If you wish to cancel a consultation before it takes place, contact support. Refunds are considered under applicable law, taking into account services already provided and documented expenses where deductions are legally permitted. Reserving a time slot does not automatically make the entire consultation fee non-refundable.

##### 3.3. After a Completed Session

Where a consultation has been properly delivered, a subsequent change of mind alone does not normally entitle the customer to a voluntary refund. If a session did not take place due to circumstances on our side, was delivered improperly, or did not meet agreed terms, please contact support so we can review your concerns and the remedies provided by law.

##### 3.4. Connection Problems

If a consultation fails to take place or is substantially interrupted by connection issues, notify us. Depending on the circumstances, we may offer to reconnect, continue, reschedule, or provide a partial or full refund, taking into account the service already delivered and applicable law.

#### 4. Combined Product and Consultation Purchases

Where a product and a consultation are purchased together, a request may concern the whole order or a specific item. We assess requests individually, taking into account the purchased rights, services already performed, and applicable law.

If a refund for one item is agreed, rights to the remaining paid items are preserved unless mandatory law provides otherwise. A full refund of the order cancels consultations not yet delivered. Section 7 describes the effects of a digital product refund.

Payment providers may restrict the number of refund transactions, but such restrictions do not override mandatory consumer rights.

#### 5. How to Contact Us

Submit your request through the **SmartBudget website feedback form** or by emailing **support@neocitrix.com**. Include the email address used for purchase, the product or service, and a brief description of the situation. We may request additional information reasonably necessary to review the matter.

Do not send passwords, full payment card numbers, or unrelated personal financial information.

We assess requests fairly and aim not to create unnecessary barriers to justified refunds. Where there are objective indications of inaccurate information or misuse, we may seek clarification without restricting statutory rights.

#### 6. Response Times and Refund Payments

We aim to respond initially within **2 business days** and normally review a request within **5 business days** after receiving it, unless further investigation is needed. For these service targets, business days are Monday to Friday, excluding official public holidays in Russia.

We will notify you if additional time is needed. These service targets do not extend statutory deadlines or override binding payment provider requirements.

Refunds agreed or required by law will be processed without undue delay, normally using the original payment method. According to information provided by our payment provider Lava.top, the customer's bank may take **up to 10 business days** to credit the money after the refund is processed. This bank settlement estimate does not change any mandatory legal deadline applicable to the seller.

If the money has not arrived, please contact support to investigate the status.

#### 7. Using a Digital Product After a Refund

If a full refund terminates the right to use the corresponding digital product, the customer must stop using and distributing that product in accordance with the purchase terms and applicable law. This does not affect other lawfully purchased products and services.

We do not require access to your personal computer or financial data to verify that you have stopped using the product.

#### 8. Mandatory Consumer Rights

Customer rights are governed by applicable law, including mandatory consumer protection provisions.

**EU / EEA.** Where EU distance-contract rules apply, consumers generally have a 14-calendar-day withdrawal right, subject to statutory exceptions. For digital content not supplied on a tangible medium, loss of this right after supply begins requires compliance with applicable legal conditions, including prior express consent, acknowledgement of the consequences, and the required confirmation. Separate rules apply to services started or completed during the withdrawal period. Rights where digital content does not conform to the contract remain unaffected.

**United Kingdom.** Where UK distance-contract rules apply, statutory cancellation periods generally run for 14 calendar days, subject to specific rules. Supplying digital content during the cancellation period and any resulting loss of withdrawal rights require appropriate prior consent, acknowledgement, and confirmation. Rights relating to faulty digital content or poorly performed services remain unaffected.

**Russia and other countries.** Applicable mandatory laws govern rights relating to digital content, software, services, defects, and contract cancellations where relevant to the transaction.

If this Policy conflicts with mandatory applicable law, that law prevails.

#### 9. Policy Updates

The current Policy is published on the SmartBudget website. We may revise it to reflect changes in law, products, services, or payment arrangements. Changes do not retrospectively restrict mandatory rights already acquired by customers.

#### 10. Seller Contact Details

**Seller and service provider:** Khokhlov Andrey  
**Status:** Individual  
**Location:** Troitsk, Moscow, Russia  
**Support email:** support@neocitrix.com  
**Feedback form:** on the SmartBudget website
