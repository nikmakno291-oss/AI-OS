#!/usr/bin/env python3
"""Refresh the public OpenRouter :free model snapshot without an API key.

This only downloads public catalog metadata. It never sends prompts, never makes
inference calls, and never purchases credits.
"""
from __future__ import annotations

import json
import sys
from datetime import datetime, timezone
from pathlib import Path
from urllib.request import Request, urlopen

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "web" / "data" / "openrouter-free.json"
URL = "https://openrouter.ai/api/v1/models"


def main() -> int:
    req = Request(URL, headers={"User-Agent": "AI-OS-free-catalog/1.0", "Accept": "application/json"})
    try:
        with urlopen(req, timeout=25) as response:
            payload = json.loads(response.read(12_000_000).decode("utf-8"))
    except Exception as exc:
        print(f"Не удалось обновить каталог: {exc}", file=sys.stderr)
        return 1

    models = []
    for item in payload.get("data", []):
        model_id = str(item.get("id", ""))
        if not model_id.endswith(":free"):
            continue
        pricing = item.get("pricing") or {}
        try:
            prompt_price = float(pricing.get("prompt", "1"))
            completion_price = float(pricing.get("completion", "1"))
        except (TypeError, ValueError):
            continue
        if prompt_price != 0 or completion_price != 0:
            continue
        arch = item.get("architecture") or {}
        models.append({
            "id": model_id,
            "name": item.get("name") or model_id,
            "description": item.get("description") or "",
            "context_length": item.get("context_length"),
            "input_modalities": arch.get("input_modalities", []),
            "output_modalities": arch.get("output_modalities", []),
            "publisher": model_id.split("/", 1)[0] if "/" in model_id else "OpenRouter",
            "price": "0",
            "requires_api_key": True,
            "requires_provider_account": True,
            "auto_enabled": False,
            "source_url": "https://openrouter.ai/" + model_id.replace(":", "%3A"),
        })

    models.sort(key=lambda x: (x["publisher"].lower(), x["name"].lower()))
    result = {
        "schema_version": 1,
        "checked_at": datetime.now(timezone.utc).isoformat(timespec="seconds"),
        "source_url": URL,
        "note_ru": "Обнаружены только публичные варианты с суффиксом :free и нулевой ценой входа/выхода. Наличие модели не гарантирует доступность, скорость или отсутствие лимитов провайдера.",
        "free_limits": "Лимиты OpenRouter и отдельных провайдеров меняются; смотри официальные условия перед использованием.",
        "models": models,
    }
    OUT.parent.mkdir(parents=True, exist_ok=True)
    OUT.write_text(json.dumps(result, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print(f"Обновлено моделей: {len(models)}")
    print(f"Файл: {OUT.relative_to(ROOT)}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
