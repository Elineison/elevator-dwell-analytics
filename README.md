# Elevator Dwell Analytics

## English — technical overview

A compact Python/FastAPI portfolio demo of **stateful event processing for elevator occupancy**. It models the analytics service downstream of a video worker rather than decoding a live camera stream or running a detection model itself.

### What this demonstrates

- Pydantic-validated detection inputs with track ID, confidence, bounding box and observed duration.
- Per-camera and per-track runtime, configurable dwell threshold, cooldown and duplicate-alert prevention.
- A paused-counter flag and a structured synthetic integration payload for an alert service.
- Frame-age health checks and a read-only view of operational events.

```mermaid
flowchart LR
    A[Synthetic detection payload] --> B[FastAPI ingestion]
    B --> C[Per-camera track state]
    C --> D{Dwell threshold and alert rules}
    D -->|Eligible| E[In-memory event list]
    C --> F[Runtime and health endpoints]
    E --> G[Example integration payload]
```

**Scope and limitations:** the upstream worker provides detection duration; this service does not run YOLO/OpenCV, perform live tracking or calculate polygon membership. The ROI and forbidden-zone coordinates are exposed as configuration. Runtime and events are held in memory, so this is a demonstration rather than a durable production deployment.

### Try the demo

Follow the installation commands below, then open [local API documentation](http://127.0.0.1:8011/docs), trigger the synthetic demo endpoint and inspect the event list:

```bash
curl -X POST http://127.0.0.1:8011/api/demo/elevator-dwell
curl http://127.0.0.1:8011/api/events
curl http://127.0.0.1:8011/api/system/health
```

Related: [AVM video analytics MVP](https://github.com/Elineison/portfolio-vms-analytics-demo) · [VMS health dashboard](https://github.com/Elineison/vms-ops-health-dashboard) · [Engineering portfolio](https://elineison.github.io/)

---

## Português — documentação técnica

Módulo FastAPI que representa a análise de permanência em câmeras de elevador dentro de uma operação VMS integrada.

## O Que Significa VMS Aqui

VMS significa Sistema de Gerenciamento de Vídeo: a camada que centraliza câmeras, DVRs/NVRs, streams ao vivo, gravações, eventos, alertas e integrações. Neste repositório, o VMS é a base operacional que fornece vídeo em tempo real e recebe eventos, métricas e health checks do módulo.

## O Que o Sistema Faz

- Recebe payloads sintéticos de detecção vindos de um worker de stream em tempo real conectado ao VMS.
- Mantém runtime por câmera: ROI, último frame, tracks ativos, limite de permanência e cooldown.
- Gera evento quando uma pessoa permanece no elevador acima do tempo configurado.
- Expõe health check para diferenciar falha técnica de ausência real de evento.
- Modela payload de integração para camada de alertas sem expor endpoints reais.

## Contexto Representado

- Câmeras Hikvision em ambiente VMS.
- Workers de vídeo consumindo stream em tempo real.
- Módulo de analytics separado da camada de visualização.
- Integração com operação por eventos e health checks.

## Endpoints

- `GET /` - página simples com links do módulo.
- `GET /api/cameras` - câmeras e runtime atual.
- `GET /api/cameras/{camera_id}` - runtime de uma câmera.
- `POST /api/cameras/{camera_id}/detections` - ingere uma detecção sintética.
- `POST /api/demo/elevator-dwell` - cria um evento sintético de permanência.
- `GET /api/events` - lista eventos gerados.
- `GET /api/system/health` - saúde do módulo.

## Rodar Localmente

```bash
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
uvicorn app.main:app --reload --port 8011
```

## Testar

```bash
curl http://127.0.0.1:8011/api/cameras
curl -X POST http://127.0.0.1:8011/api/demo/elevator-dwell
curl http://127.0.0.1:8011/api/events
curl http://127.0.0.1:8011/api/system/health
```

## Escopo Público

Este repositório usa dados sintéticos. Não inclui IPs reais, nomes de clientes, gravações, SDKs proprietários, credenciais, URLs de alerta ou regras internas de produção.

## Engineering verification / Verificação técnica

Run from the repository root in a Python 3.12 virtual environment (execute na raiz do repositório):

```bash
python -m pip install -r requirements-dev.txt
python -m unittest discover -s tests -v
```

Tests use synthetic inputs and do not require production credentials, external camera feeds or model downloads. / Os testes utilizam entradas sintéticas, sem credenciais de produção, câmeras externas ou download de modelos.

[Architecture decision record / Decisão de arquitetura (ADR)](docs/adr/0001-public-demo-boundaries.md)
