# Cook Assistance — C4 container diagram (level 2)

Status: increment 0 (walking skeleton), as built on 2026-10-26 · Context: Cook Assistance

![Cook Assistance container diagram](07-c4-container-diagram.svg)

The diagram above is the rendered view (`07-c4-container-diagram.svg`). The Mermaid source below carries the same
elements and relationships, so it can be edited and re-rendered where Mermaid is supported. Dashed / "[planned]" marks
what the specs and ADRs foresee but increment 0 does not build.

```mermaid
C4Container
  title Cook Assistance — Container diagram (increment 0)

  Person(cook, "Cook", "Asks for help with one step of a recipe; accepts or rejects helps")
  Person(helper, "Community Cook / Chef", "Answers help requests of other cooks")
  Person(operator, "Operator", "Runs the service; rebuilds read models")

  Container_Ext(mealUis, "Meal Planning / Meal Preparation micro-UIs", "Micro-UIs in Larder AppShell", "Call the Help API on behalf of the cook (ADR0004, ADR-CA-019)")

  System_Boundary(ca, "Cook Assistance (bounded context, separate service — ADR-CA-002)") {
    Container(caUi, "Cook Assistance micro-UI [planned]", "Micro-UI in AppShell", "Later run (ADR-CA-019)")
    Container(service, "Cook Assistance Service", "Node.js 22, TypeScript, NestJS 11", "REST API (OpenAPI 2.0.0), JWT checks, use cases and aggregates (hexagonal), Grandma Avatar consumer (ACL), transactional outbox and relay")
    ContainerDb(db, "Cook Assistance DB", "PostgreSQL 16, schema cook_assistance", "help_request, help, outbox, processed_message, help_request_view, help_view")
    Container(rebuild, "rebuild-views", "Node.js CLI (npm run rebuild-views)", "Empties and rebuilds the views from the outbox (ADR-CA-012)")
  }

  System_Ext(keycloak, "Keycloak", "OIDC identity provider; issues tokens, publishes JWKS")
  System_Ext(recipeCatalog, "Recipe Catalog", "Larder context: recipes, how-to steps, ingredients")
  ContainerQueue_Ext(broker, "Larder Message Broker", "RabbitMQ 3.13, shared (ADR0003)", "Exchange cook-assistance (topic, owned); queue cook-assistance.grandma-avatar-help-provided (quorum, DLX)")
  System_Ext(grandma, "Grandma Avatar AI", "Larder context: answers help requests addressed to it")
  System_Ext(notification, "Notification", "Larder context: informs addressed helpers and requesters")

  Rel(cook, mealUis, "Asks for help, reads answers")
  Rel(cook, caUi, "Manages own help requests [planned]")
  Rel(helper, caUi, "Answers help requests [planned]")
  Rel(operator, rebuild, "Runs")
  Rel(mealUis, service, "POST /help-requests, GET help requests and helps", "JSON/HTTPS, bearer token")
  Rel(caUi, service, "Uses API [planned]", "JSON/HTTPS")
  Rel(service, db, "Reads and writes aggregates, outbox, views", "SQL, Kysely")
  Rel(rebuild, db, "Replays outbox into views", "SQL")
  Rel(service, keycloak, "Fetches JWKS to verify bearer tokens", "HTTPS")
  Rel(service, recipeCatalog, "Looks up step / ingredient", "HTTPS, 150 ms, circuit breaker")
  Rel(service, broker, "Publishes help.requested, help.provided (outbox relay)", "AMQP 0-9-1, publisher confirms")
  Rel(broker, service, "Delivers grandma-avatar.help.provided", "AMQP, manual ack, at most 5 tries")
  Rel(broker, grandma, "help.requested", "AMQP")
  Rel(grandma, broker, "grandma-avatar.help.provided", "AMQP")
  Rel(broker, notification, "help.requested, help.provided", "AMQP")

  UpdateLayoutConfig($c4ShapeInRow="3", $c4BoundaryInRow="1")
```

## Containers of Cook Assistance

| Container | Technology | Responsibility | Built in increment 0 | Source |
|---|---|---|---|---|
| Cook Assistance Service | Node.js ≥ 22.12, TypeScript, NestJS 11, Express 5 | One process: HTTP API (`POST /help-requests`, `GET /help-requests`, `/help-requests/{id}`, `/help-requests/{id}/helps`, `/helps/{id}`), JWT verification, use cases and aggregates in a hexagonal layout, Grandma Avatar consumer with anticorruption layer, outbox relay polling every 500 ms | yes | `src/main.ts`, `src/cook-assistance/service.ts`, ADR-CA-001, ADR-CA-002 |
| Cook Assistance DB | PostgreSQL 16, schema `cook_assistance`, own DB user, on the shared Larder instance | State-stored aggregates (`help_request`, `help`), `outbox`, `processed_message` (idempotent consumer), read models `help_request_view`, `help_view`; forward-only migrations at start | yes | `adapter/out/persistence/migrations.ts`, ADR-CA-003, ADR-CA-012 |
| rebuild-views | Node.js CLI (`npm run rebuild-views`) | Operator command: empties both views and replays the outbox in one transaction | yes | `src/rebuild-views.ts`, ADR-CA-012 |
| Cook Assistance micro-UI | Micro-UI in the Larder AppShell | Screens of Cook Assistance itself | planned (later run) | ADR-CA-019 |

## Neighbours

| Element | Kind | Interaction | Source |
|---|---|---|---|
| Meal Planning / Meal Preparation micro-UIs | external containers | call the Help API synchronously on behalf of the cook | ADR-CA-019 (G3), ADR0004 |
| Keycloak | external system | issues bearer tokens (audience `cook-assistance`); the service fetches the JWKS | ADR-CA-008 |
| Recipe Catalog | Larder context | step / ingredient lookup over HTTPS behind a circuit breaker; answers 503 until a client-credentials token provider exists | ADR-CA-015 (amended) |
| Larder Message Broker | shared RabbitMQ | Cook Assistance owns exchange `cook-assistance`, its queue and the dead-letter exchange/queue | ADR-CA-004, `adapter/out/messaging/rabbitmq.ts` |
| Grandma Avatar AI | Larder context | consumes `help.requested`; publishes `grandma-avatar.help.provided` on its own exchange | AsyncAPI 2.0.0 |
| Notification | Larder context | consumes `help.requested` and `help.provided` | AsyncAPI 2.0.0 |

## Not shown yet
- The in-process read cache of ADR-CA-013 (`Age` header when the database is unreachable): no `lru-cache` in the
  code of increment 0.
- Publishing of `help.request.cancelled`, `help.request.closed`, `help.request.chef-review-requested`,
  `help.accepted` and `help.rejected`: in the AsyncAPI spec, planned for later increments
  (`tools/intent-coverage/planned.json`).
