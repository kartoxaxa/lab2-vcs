"""Проверка метрики up в Prometheus: CI падает, если цель недоступна."""

import json
import sys
import urllib.request

QUERY_URL = "http://localhost:9090/api/v1/query?query=up"


def main() -> int:
    """Запросить up и вернуть 0, только если все цели доступны."""
    with urllib.request.urlopen(QUERY_URL, timeout=10) as response:
        payload = json.load(response)

    results = payload.get("data", {}).get("result", [])
    print("GET", QUERY_URL)
    print(json.dumps(results, ensure_ascii=False, indent=2))

    if not results:
        print("ОШИБКА: Prometheus не вернул ни одной цели", file=sys.stderr)
        return 1

    failed = [
        item
        for item in results
        if float(item.get("value", [0, "0"])[1]) != 1.0
    ]
    for item in failed:
        print(
            "ОШИБКА: цель недоступна:", item.get("metric", {}).get("instance"),
            file=sys.stderr,
        )
    if failed:
        return 1

    print("Проверка метрики up пройдена: %d цель(ей) доступно" % len(results))
    return 0


if __name__ == "__main__":
    sys.exit(main())
