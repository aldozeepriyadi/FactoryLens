from pathlib import Path
from urllib.request import urlretrieve

SOURCES = {
    "doe_om_best_practices.pdf": "https://www.energy.gov/sites/default/files/2020/04/f74/omguide_complete_w-eo-disclaimer.pdf",
    "osha_lockout_tagout_fact_sheet.pdf": "https://www.osha.gov/sites/default/files/publications/OSHAFS3529.pdf",
}


def main() -> None:
    target = Path(__file__).resolve().parents[1] / "sample_data" / "reference_docs"
    target.mkdir(parents=True, exist_ok=True)
    for filename, url in SOURCES.items():
        output = target / filename
        if output.exists():
            print(f"Exists: {output}")
            continue
        print(f"Downloading {url}")
        urlretrieve(url, output)
        print(f"Saved: {output}")


if __name__ == "__main__":
    main()
