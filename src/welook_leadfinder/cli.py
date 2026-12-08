import argparse
from pathlib import Path
from datetime import datetime

from .scraper import run_google_maps_scraper
from .normalize import normalize_records
from .enrich import enrich_from_official_sites
from .export import export_results

ROOT = Path(__file__).resolve().parents[2]

def main():
    parser = argparse.ArgumentParser(description="WE LOOK LeadFinder MVP")
    parser.add_argument("--city", help="Один город, например Da Lat")
    parser.add_argument("--cities", help="Список городов через запятую")
    parser.add_argument("--categories", default="hotels,motorbike rental,restaurants",
                        help="Категории через запятую")
    parser.add_argument("--depth", type=int, default=1, help="Глубина Google Maps Scraper")
    parser.add_argument("--skip-enrichment", action="store_true",
                        help="Не посещать сайты компаний для поиска публичных соцссылок")
    args = parser.parse_args()

    cities = [x.strip() for x in (args.cities or args.city or "Da Lat").split(",") if x.strip()]
    categories = [x.strip() for x in args.categories.split(",") if x.strip()]
    queries = [f"{category} in {city}, Vietnam" for city in cities for category in categories]

    input_dir = ROOT / "data" / "input"
    output_dir = ROOT / "data" / "output"
    input_dir.mkdir(parents=True, exist_ok=True)
    output_dir.mkdir(parents=True, exist_ok=True)

    stamp = datetime.now().strftime("%Y%m%d_%H%M%S")
    query_file = input_dir / f"queries_{stamp}.txt"
    raw_csv = output_dir / f"raw_{stamp}.csv"
    query_file.write_text("\n".join(queries), encoding="utf-8")

    print(f"[1/4] Подготовлено поисковых запросов: {len(queries)}")
    run_google_maps_scraper(query_file, raw_csv, args.depth)

    print("[2/4] Нормализация и удаление дубликатов...")
    records = normalize_records(raw_csv)

    if not args.skip_enrichment:
        print("[3/4] Поиск публичных соцссылок на официальных сайтах...")
        records = enrich_from_official_sites(records)
    else:
        print("[3/4] Обогащение пропущено.")

    print("[4/4] Экспорт...")
    xlsx = output_dir / f"welook_leads_{stamp}.xlsx"
    csv = output_dir / f"welook_leads_{stamp}.csv"
    export_results(records, xlsx, csv)
    print(f"Готово. Компаний: {len(records)}")
    print(f"Excel: {xlsx}")
    print(f"CSV:   {csv}")

if __name__ == "__main__":
    main()
