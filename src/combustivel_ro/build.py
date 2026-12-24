"""Monta os JSON do site (histórico e semana atual) a partir das planilhas da ANP."""

from __future__ import annotations

import json
from datetime import UTC, date, datetime, timedelta
from pathlib import Path

from .products import PRODUCTS, title_case


def change(current: dict | None, previous: dict | None) -> dict | None:
    """Variação semanal de um produto: {'delta': R$, 'pct': %}."""
    if not current or not previous or not previous.get("avg"):
        return None
    delta = round(current["avg"] - previous["avg"], 2)
    return {"delta": delta, "pct": round(delta / previous["avg"] * 100, 1)}


def previous_week(history: list[dict], end: str) -> dict | None:
    target = (date.fromisoformat(end) - timedelta(days=7)).isoformat()
    return next((w for w in history if w["end"] == target), None)


def add_week(history: list[dict], week: dict) -> bool:
    """Insere a semana (chave: data final). Retorna False se já existia."""
    if any(w["end"] == week["end"] for w in history):
        return False
    history.append(week)
    history.sort(key=lambda w: w["end"])
    return True


def week_record(summary: dict) -> dict:
    return {
        "start": summary["start"].isoformat(),
        "end": summary["end"].isoformat(),
        "state": summary["state"],
        "cities": summary["cities"],
    }


def build_latest(week: dict, prev: dict | None, stations: dict, sources: dict) -> dict:
    cities: dict[str, dict] = {}
    for city, summ in sorted(week["cities"].items()):
        cities[city] = {
            "name": title_case(city),
            "summary": summ,
            "change": {
                p: change(s, (prev or {}).get("cities", {}).get(city, {}).get(p)) for p, s in summ.items()
            },
            "stations": [],
        }
    for st in stations["stations"]:
        if st["city"] in cities:
            cities[st["city"]]["stations"].append(st)
    for c in cities.values():
        c["stations"].sort(key=lambda s: s["name"])
    present = [p for p in PRODUCTS if p in week["state"]]
    return {
        "week": {"start": week["start"], "end": week["end"]},
        "collect": {"first": stations["first_collect"], "last": stations["last_collect"]},
        "generated_at": datetime.now(UTC).strftime("%Y-%m-%dT%H:%MZ"),
        "sources": sources,
        "products": {p: PRODUCTS[p] for p in present},
        "state": {
            "summary": week["state"],
            "change": {p: change(s, (prev or {}).get("state", {}).get(p)) for p, s in week["state"].items()},
        },
        "cities": cities,
    }


def write_json(path: Path, data) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(
        json.dumps(data, ensure_ascii=False, separators=(",", ":"), sort_keys=True) + "\n", encoding="utf-8"
    )


def read_json(path: Path, default):
    return json.loads(path.read_text(encoding="utf-8")) if path.exists() else default
