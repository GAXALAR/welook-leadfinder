import shutil
import subprocess
from pathlib import Path

IMAGE = "gosom/google-maps-scraper"

def run_google_maps_scraper(query_file: Path, output_csv: Path, depth: int = 1):
    if not shutil.which("docker"):
        raise RuntimeError("Docker не найден. Установите Docker Desktop и запустите его.")
    output_csv.parent.mkdir(parents=True, exist_ok=True)
    command = [
        "docker", "run", "--rm",
        "--mount", f"type=bind,source={query_file.resolve()},target=/queries.txt,readonly",
        "--mount", f"type=bind,source={output_csv.parent.resolve()},target=/out",
        IMAGE,
        "-input", "/queries.txt",
        "-results", f"/out/{output_csv.name}",
        "-depth", str(depth),
        "-exit-on-inactivity", "3m",
    ]
    print("Запускаю Google Maps Scraper через Docker...")
    print("Команда:", " ".join(command))
    result = subprocess.run(command, text=True)
    if result.returncode != 0:
        raise RuntimeError(
            f"Google Maps Scraper завершился с кодом {result.returncode}. "
            "Проверьте, что Docker запущен и образ доступен."
        )
    if not output_csv.exists():
        raise RuntimeError("Сборщик завершился, но CSV-файл не найден.")
