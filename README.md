# s3-object-size-report

Скрипт выгружает список объектов из Yandex S3 / S3-compatible бакета в `.csv`
и сортирует отчет по размеру файлов.

## Требования

1. Python 3.9+ (любой современный)
2. Установить зависимости:

```powershell
pip install -r requirements.txt
```

## Запуск (PowerShell)

Пример:

```powershell
python yandex_s3_export.py `
  --access-key-id "YOUR_ACCESS_KEY" `
  --secret-access-key "YOUR_SECRET_KEY" `
  --bucket "YOUR_BUCKET" `
  --output "C:\path\files.csv" `
  --sort-order desc
```

Если `--access-key-id` / `--secret-access-key` не указаны, скрипт запросит их интерактивно (secret ввод будет скрыт).

## Опционально: фильтр по папке

```powershell
python yandex_s3_export.py `
  --bucket "YOUR_BUCKET" `
  --prefix "folder/" `
  --output "C:\path\files.csv"
```

## Формат CSV

Колонки:

- `name` (basename файла)
- `folder` (иерархия папок в ключе S3, без имени файла)
- `size_gb` (размер в ГБ (GiB), округление до сотых)

CSV пишется как `;`-разделитель (и десятичная дробь с запятой), чтобы корректно открываться в русской версии Excel.

Пример результата лежит в `sample.csv`.

Реальные выгрузки, например `s3.csv`, не предназначены для хранения в git и
добавлены в `.gitignore`.

