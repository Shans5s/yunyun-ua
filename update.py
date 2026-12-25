"""Оновлює переклад у репозиторії та надсилає його на GitHub.

    py update.py "Переклав пролог"     зібрати, зберегти (commit), надіслати (push)
    py update.py --no-git              тільки зібрати файли

Робочі файли беруться з ../yunyun-syndrome-patch/Patches.
До репозиторію потрапляє лише переклад, без оригінального тексту гри.
"""
import json
import re
import subprocess
import sys
from pathlib import Path

BASE = Path(__file__).resolve().parent
SRC = BASE.parent / "yunyun-syndrome-patch" / "Patches"
OUT = BASE / "Patches"

NAMES = re.compile(r"Намистинк\w*|Юн-Юн|Qtie|Yunyun", re.IGNORECASE)
CYRILLIC = re.compile(r"[а-яіїєґ]", re.IGNORECASE)
LETTER = re.compile(r"[^\W\d_]")


def is_ready(row):
    """Рядок перекладено, а не лише замінено ім'я в англійській фразі."""
    if row["translated"] == row["original"]:
        return False
    # У «зламаних» англійських фразах гри трапляється літера Я, її не рахуємо.
    new = set(CYRILLIC.findall(NAMES.sub("", row["translated"])))
    if new - set(CYRILLIC.findall(row["original"])):
        return True
    return not LETTER.search(NAMES.sub("", row["original"]))


def load(name):
    path = SRC / name
    try:
        return json.loads(path.read_text(encoding="utf-8-sig"))
    except FileNotFoundError:
        sys.exit(f"Не знайдено файл: {path}")
    except json.JSONDecodeError as e:
        sys.exit(f"Помилка у {name}, рядок {e.lineno}: {e.msg}. Нічого не надіслано.")


def export(name, rows_key, id_key):
    result, done, total = [], 0, 0
    for block in load(name):
        rows = block[rows_key]
        total += len(rows)
        # Порожнє original потрібне патчеру: так він бачить, що рядок змінено.
        ready = [{id_key: r[id_key], "original": "", "translated": r["translated"]}
                 for r in rows if is_ready(r)]
        done += len(ready)
        if ready:
            result.append({"path_id": block["path_id"], "name": block["name"], rows_key: ready})
    return result, done, total


def update_progress(stats):
    """Оновлює таблицю прогресу в README між позначками progress."""
    stats = [*stats, ("**Разом**", sum(s[1] for s in stats), sum(s[2] for s in stats))]
    rows = ["| Частина | Прогрес | Рядків |", "|---|---|---|"]
    for title, done, total in stats:
        filled = round(done / total * 20)
        rows.append(f"| {title} | `{'█' * filled}{'░' * (20 - filled)}` {done / total:.1%} | {done} / {total} |")
    readme = BASE / "README.md"
    text = readme.read_text(encoding="utf-8")
    block = "<!-- progress -->\n" + "\n".join(rows) + "\n<!-- /progress -->"
    new = re.sub(r"<!-- progress -->.*?<!-- /progress -->", lambda _: block, text, flags=re.S)
    readme.write_text(new, encoding="utf-8", newline="\n")


def git(*args):
    return subprocess.run(["git", *args], cwd=BASE).returncode


def main():
    files, stats = {}, []
    for name, rows_key, id_key, title in (
        ("strings.json", "entries", "m_Id", "Інтерфейс"),
        ("lang_strings.json", "lines", "key", "Діалоги"),
    ):
        files[name], done, total = export(name, rows_key, id_key)
        stats.append((title, done, total))
        print(f"{title}: {done} з {total} рядків")

    OUT.mkdir(exist_ok=True)
    for name, data in files.items():
        text = json.dumps(data, ensure_ascii=False, indent=2) + "\n"
        (OUT / name).write_text(text, encoding="utf-8", newline="\n")

    update_progress(stats)

    if "--no-git" in sys.argv:
        return
    message = " ".join(sys.argv[1:]) or "Оновлено переклад"
    git("add", "-A")
    if git("diff", "--cached", "--quiet") == 0:
        print("Нових змін немає.")
    elif git("commit", "-m", message) != 0:
        sys.exit("Не вдалося зробити commit, дивись повідомлення вище.")
    if git("push") != 0:
        sys.exit("Збережено на комп'ютері, але не надіслано на GitHub, дивись повідомлення вище.")
    print("Готово, GitHub оновлено.")


if __name__ == "__main__":
    main()
