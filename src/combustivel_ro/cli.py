"""`python -m combustivel_ro update`: baixa semanas novas da ANP e regrava os JSON do site."""

from __future__ import annotations

import argparse
import sys
from pathlib import Path

from . import anp, build, parse

ROOT = Path(__file__).resolve().parents[2]


def update(data_dir: Path, cache_dir: Path, max_new: int | None = None) -> bool:
    """Retorna True se algo mudou (semana nova)."""
    hist_path = data_dir / "history.json"
    latest_path = data_dir / "latest.json"
    state = build.read_json(hist_path, {"weeks": [], "done": [], "skipped": {}})
    weeks: list[dict] = state["weeks"]

    try:
        files = anp.list_files(anp.fetch_page())
    except Exception as exc:  # fonte fora do ar: mantém os últimos dados bons
        print(f"AVISO: página da ANP indisponível ({exc}); dados mantidos.", file=sys.stderr)
        return False
    if not files["resumo"] or not files["revendas"]:
        print("AVISO: nenhum arquivo encontrado na página da ANP; dados mantidos.", file=sys.stderr)
        return False

    seen = set(state["done"]) | set(state["skipped"])
    todo = [u for u in files["resumo"] if u not in seen]
    if max_new:
        todo = todo[:max_new]
    changed = False
    for url in todo:
        try:
            path = anp.download(url, cache_dir)
        except Exception as exc:  # rede: tenta de novo na próxima execução
            print(f"download falhou {url.rsplit('/', 1)[-1]}: {exc}", file=sys.stderr)
            continue
        try:
            summary = parse.parse_summary(path)
        except Exception as exc:
            print(f"pulado {url.rsplit('/', 1)[-1]}: {exc}", file=sys.stderr)
            state["skipped"][url] = str(exc)[:120]
            changed = True
            continue
        state["done"].append(url)
        if build.add_week(weeks, {**build.week_record(summary), "src": url}):
            print(f"semana nova: {summary['start']} a {summary['end']}")
        changed = True
    if not weeks:
        print("ERRO: sem histórico.", file=sys.stderr)
        return False

    latest = max(weeks, key=lambda w: w["end"])
    old = build.read_json(latest_path, {})
    if old.get("week", {}).get("end") != latest["end"]:
        rev_url = files["revendas"][0]
        stations_file = anp.download(rev_url, cache_dir)
        _, end = parse.stations_period(stations_file)
        if end.isoformat() != latest["end"]:
            print(
                f"AVISO: revendas ({end}) não corresponde ao resumo ({latest['end']}); semana não publicada.",
                file=sys.stderr,
            )
        else:
            sources = {"resumo": latest["src"], "revendas": rev_url, "pagina": anp.PAGE_URL}
            prev = build.previous_week(weeks, latest["end"])
            data = build.build_latest(latest, prev, parse.parse_stations(stations_file), sources)
            build.write_json(latest_path, data)
            changed = True
    if changed:
        build.write_json(hist_path, state)
    return changed


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(prog="combustivel_ro")
    ap.add_argument("command", choices=["update"])
    ap.add_argument("--data-dir", type=Path, default=ROOT / "docs" / "data")
    ap.add_argument("--cache-dir", type=Path, default=ROOT / ".cache")
    ap.add_argument("--max-new", type=int, default=None, help="limita semanas baixadas por execução")
    args = ap.parse_args(argv)
    changed = update(args.data_dir, args.cache_dir, args.max_new)
    print("alterado" if changed else "sem novidades")
    return 0


if __name__ == "__main__":
    sys.exit(main())
