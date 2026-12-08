import pandas as pd

COLUMNS = [
    "name", "category", "address", "phone", "website",
    "facebook_url", "zalo_url", "instagram_url", "whatsapp_url",
    "maps_url", "place_id", "rating", "reviews",
    "website_checked", "contact_sources", "lead_status",
]

def export_results(records, xlsx_path, csv_path):
    df = pd.DataFrame(records)
    for column in COLUMNS:
        if column not in df.columns:
            df[column] = ""
    df = df[COLUMNS]
    df.to_csv(csv_path, index=False, encoding="utf-8-sig")
    with pd.ExcelWriter(xlsx_path, engine="openpyxl") as writer:
        df.to_excel(writer, sheet_name="Leads", index=False)
        ws = writer.sheets["Leads"]
        ws.freeze_panes = "A2"
        ws.auto_filter.ref = ws.dimensions
        for column_cells in ws.columns:
            letter = column_cells[0].column_letter
            max_len = max((len(str(c.value or "")) for c in column_cells[:200]), default=10)
            ws.column_dimensions[letter].width = min(max(max_len + 2, 12), 48)
