"""One HTTPS check of the new GigaPlatform AI Studio API key."""
import getpass
import json
import re
import subprocess
import sys
import warnings

URL = "https://api.aistudio.giga.chat/v1/models"

def main():
    if not sys.stdin.isatty():
        print("Запустите проверку в Терминале, где ввод ключа можно скрыть.")
        return 2
    try:
        with warnings.catch_warnings():
            warnings.simplefilter("error", getpass.GetPassWarning)
            key = getpass.getpass("Ключ GigaPlatform AI Studio (ввод скрыт): ").strip()
    except (getpass.GetPassWarning, EOFError, KeyboardInterrupt):
        print("\nКлюч не введён.")
        return 2
    if not re.fullmatch(r"[A-Za-z0-9._~+/=-]{12,}", key):
        print("Вставьте значение ключа целиком, без пробелов и слова Bearer.")
        return 2

    curl_config = f'header = "Authorization: Bearer {key}"\n'
    result = subprocess.run(
        [
            "/usr/bin/curl", "--disable", "--config", "-", "--silent", "--show-error",
            "--connect-timeout", "10", "--max-time", "25", "--proto", "=https",
            "--write-out", "\n%{http_code}", URL,
        ],
        input=curl_config,
        text=True,
        encoding="utf-8",
        errors="replace",
        capture_output=True,
        check=False,
    )
    if result.returncode:
        if result.returncode in (51, 60, 77):
            print("Ошибка проверки HTTPS-сертификата. Сначала проверьте доверенные сертификаты по инструкции сервиса.")
        else:
            print(f"Соединение с AI Studio не установлено. Код curl: {result.returncode}.")
        return 1

    body, _, status = result.stdout.rpartition("\n")
    if status == "200":
        try:
            models = json.loads(body)["data"]
            assert isinstance(models, list)
        except (KeyError, TypeError, ValueError, AssertionError):
            print("HTTP 200 получен, но формат списка моделей не подтверждён.")
            return 1
        print(f"HTTP 200. Ключ принят, получен список моделей: {len(models)}.")
        return 0
    outcomes = {
        "401": "Сервис отклонил авторизацию. Проверьте, что это ключ именно из нового AI Studio.",
        "403": "В доступе отказано. Уточните статус в кабинете AI Studio.",
        "429": "Превышен лимит запросов. Повторите проверку позже.",
    }
    print(f"HTTP {status or 'неизвестен'}. {outcomes.get(status, 'Проверьте доступность AI Studio.')}")
    return 1

if __name__ == "__main__":
    raise SystemExit(main())
