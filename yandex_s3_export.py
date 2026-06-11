import argparse
import csv
import getpass
from dataclasses import dataclass

import boto3
from botocore.config import Config


@dataclass
class S3ObjectRow:
    name: str
    folder: str
    key: str
    size_bytes: int
    # Размер в ГБ (GiB) для отображения в CSV.
    # Используем 1024^3, чтобы соответствовать двоичным единицам.
    size_gb: float


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(
        description="Export object names from Yandex S3 bucket to CSV sorted by file size."
    )

    parser.add_argument("--bucket", required=True, help="Имя бакета (например, my-bucket)")
    parser.add_argument(
        "--output",
        required=True,
        help="Путь к CSV-файлу для сохранения (например, C:\\out\\files.csv)",
    )
    parser.add_argument(
        "--prefix",
        default="",
        help="Опционально: префикс (папка/каталог) для фильтрации объектов",
    )
    parser.add_argument(
        "--sort-order",
        choices=["asc", "desc"],
        default="desc",
        help="Сортировка по размеру: asc (по возрастанию) или desc (по убыванию)",
    )

    parser.add_argument(
        "--access-key-id",
        default=None,
        help="S3 access key. Если не задано — запросим интерактивно.",
    )
    parser.add_argument(
        "--secret-access-key",
        default=None,
        help="S3 secret key. Если не задано — запросим интерактивно (скрытый ввод).",
    )

    parser.add_argument(
        "--endpoint-url",
        default="https://storage.yandexcloud.net",
        help="Endpoint для Yandex S3 (по умолчанию storage.yandexcloud.net)",
    )
    parser.add_argument(
        "--region",
        default="ru-central1",
        help="Регион для подписи (обычно ru-central1)",
    )

    return parser.parse_args()


def get_credentials(args: argparse.Namespace) -> tuple[str, str]:
    access_key_id = args.access_key_id or input("Введите S3 access key: ").strip()
    secret_access_key = args.secret_access_key or getpass.getpass("Введите S3 secret key: ").strip()
    if not access_key_id or not secret_access_key:
        raise SystemExit("Ошибка: access key и secret key должны быть заданы.")
    return access_key_id, secret_access_key


def export_to_csv(
    s3,
    bucket: str,
    prefix: str,
    output_path: str,
    sort_order: str,
) -> int:
    paginator = s3.get_paginator("list_objects_v2")

    rows: list[S3ObjectRow] = []

    for page in paginator.paginate(Bucket=bucket, Prefix=prefix):
        for obj in page.get("Contents", []):
            key = obj.get("Key", "")
            if not key or key.endswith("/"):
                continue
            size = int(obj.get("Size", 0))
            size_gb = size / (1024 ** 3)
            parts = key.split("/")
            name = parts[-1]
            folder = "/".join(parts[:-1])
            rows.append(
                S3ObjectRow(
                    name=name,
                    folder=folder,
                    key=key,
                    size_bytes=size,
                    size_gb=size_gb,
                )
            )

    reverse = sort_order == "desc"
    rows.sort(key=lambda r: r.size_bytes, reverse=reverse)

    # utf-8-sig для корректной кодировки в Excel на Windows
    # На русской Windows Excel чаще ожидает разделитель ';', поэтому пишем его явно.
    with open(output_path, "w", newline="", encoding="utf-8-sig") as f:
        writer = csv.writer(f, delimiter=";")
        writer.writerow(["name", "folder", "size_gb"])
        for r in rows:
            # Округление до сотых, выводим как строку, чтобы Excel не “переоформлял” число.
            # Для совместимости с русским Excel заменяем десятичную точку на запятую.
            size_gb_text = f"{r.size_gb:.2f}".replace(".", ",")
            writer.writerow([r.name, r.folder, size_gb_text])

    return len(rows)


def main() -> None:
    args = parse_args()
    access_key_id, secret_access_key = get_credentials(args)

    s3 = boto3.client(
        "s3",
        region_name=args.region,
        endpoint_url=args.endpoint_url,
        aws_access_key_id=access_key_id,
        aws_secret_access_key=secret_access_key,
        config=Config(signature_version="s3v4"),
    )

    count = export_to_csv(
        s3=s3,
        bucket=args.bucket,
        prefix=args.prefix,
        output_path=args.output,
        sort_order=args.sort_order,
    )

    print(f"Готово. Объектов выгружено: {count}. CSV сохранён в: {args.output}")


if __name__ == "__main__":
    main()

