"""Adquisicion reproducible del dataset JTH para SmartRecruit AI."""

import hashlib
import json
from datetime import datetime, timezone

import requests


if __package__:
    from .paths import resolve_workspace
else:
    from paths import resolve_workspace


ROOT = resolve_workspace()
BRONZE = ROOT / "data" / "bronze"

RECORD_ID = "21390581"
API_URL = f"https://zenodo.org/api/records/{RECORD_ID}"

EXPECTED_FILES = {
    "candidates.csv",
    "jobs.csv",
    "history.csv",
    "dataset_card.md",
    "README.md",
}


def calculate_md5(path):
    """Calcula el checksum MD5 de un archivo."""
    digest = hashlib.md5()

    with path.open("rb") as file:
        for chunk in iter(lambda: file.read(8192), b""):
            digest.update(chunk)

    return digest.hexdigest()


def download_dataset():
    """Descarga y verifica los archivos originales de Zenodo."""
    BRONZE.mkdir(parents=True, exist_ok=True)

    print("=" * 60)
    print("SMARTRECRUIT AI - CAPA BRONZE")
    print("=" * 60)

    response = requests.get(API_URL, timeout=60)
    response.raise_for_status()
    record = response.json()

    metadata = record["metadata"]
    license_id = metadata["license"]["id"]

    print(f"Dataset: {metadata['title']}")
    print(f"Licencia: {license_id}")

    if license_id != "cc-by-nc-4.0":
        raise ValueError("La licencia del dataset ha cambiado.")

    available = {item["key"] for item in record["files"]}
    missing = EXPECTED_FILES - available

    if missing:
        raise ValueError(f"Archivos no disponibles: {missing}")

    manifest = {
        "dataset": metadata["title"],
        "record_id": RECORD_ID,
        "source": f"https://zenodo.org/records/{RECORD_ID}",
        "license": license_id,
        "downloaded_at": datetime.now(timezone.utc).isoformat(),
        "files": [],
    }

    for item in record["files"]:
        filename = item["key"]

        if filename not in EXPECTED_FILES:
            continue

        destination = BRONZE / filename
        temporary = BRONZE / f"{filename}.part"

        expected_md5 = item["checksum"].split(":", 1)[1]

        if (
            destination.exists()
            and destination.stat().st_size == item["size"]
            and calculate_md5(destination) == expected_md5
        ):
            print(f"[OK] {filename}: ya disponible y verificado")

        else:
            print(f"Descargando {filename}...")

            try:
                with requests.get(
                    item["links"]["self"],
                    stream=True,
                    timeout=(30, 120),
                ) as download:
                    download.raise_for_status()

                    with temporary.open("wb") as file:
                        for chunk in download.iter_content(
                            chunk_size=65536
                        ):
                            if chunk:
                                file.write(chunk)

                if temporary.stat().st_size != item["size"]:
                    raise ValueError(f"Tamano incorrecto: {filename}")

                if calculate_md5(temporary) != expected_md5:
                    raise ValueError(f"Checksum incorrecto: {filename}")

                temporary.replace(destination)

                print(f"[OK] {filename}: integridad verificada")

            finally:
                temporary.unlink(missing_ok=True)

        manifest["files"].append({
            "filename": filename,
            "size_bytes": destination.stat().st_size,
            "md5": calculate_md5(destination),
            "verified": True,
        })

    manifest_path = BRONZE / "manifest.json"

    manifest_path.write_text(
        json.dumps(manifest, indent=4, ensure_ascii=False),
        encoding="utf-8",
    )

    print("=" * 60)
    print("Descarga completada correctamente.")
    print(f"Archivos verificados: {len(manifest['files'])}")
    print(f"Manifest: {manifest_path}")
    print("=" * 60)


if __name__ == "__main__":
    download_dataset()
