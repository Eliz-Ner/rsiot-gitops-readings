# rsiot-gitops-readings

Рабочий репозиторий ЛР 7 (РСиОТ, вариант 44): сервис телеметрии «СмартДома» `readings`,
конвейер GitHub Actions и манифесты, за которыми следит Argo CD.

| Каталог | Что внутри |
| --- | --- |
| `app/` | код сервиса (Python, только стандартная библиотека), тесты `test_app.py`, `Dockerfile` |
| `infra/` | `deployment.yaml` и `service.yaml` (namespace `gitops44`, 3 реплики, порт 8124) |
| `.github/workflows/ci.yml` | тесты → образ `ghcr.io/eliz-ner/readings:<sha>` → бамп тега в `infra/deployment.yaml` ботом |

Путь коммита: изменение в `app/` → push → workflow → новый образ в GHCR → коммит бота в `infra/` → Argo CD синхронизирует кластер.
Slug: `230263-v44`.
