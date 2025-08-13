# ConvertToBatchSql

**EN / TR / DE** — This repository/script converts large CSV/TSV files into batched SQL `INSERT` statements suitable for bulk importing into a database.

---

## English

### What it does
- Converts CSV/TSV to `.sql` files containing batched `INSERT` statements.
- Auto-detects file encoding (or you can set it explicitly).
- Handles NULL-like values and escapes quotes/backslashes for SQL safety.
- Lets you tweak: batch size, rows per `INSERT`, delimiter, output directory/prefix.
- Works on Windows, macOS, and Linux.

### Key function
`convert_to_sql_batches(input_file, table_name, columns, output_prefix='output', output_dir='.', batch_size=1_000_000, rows_per_insert=1_000, delimiter='\t', has_header=True, encoding='auto')`

### Quick start
```bash
python ConvertToBatchSql.py
```
Update the settings in the `__main__` block (input path, table name, columns, etc.).

### Output
Multiple `.sql` files (e.g., `output_1.sql`, `output_2.sql`, ...) will be created under your chosen `output_dir`.

---

## Türkçe

### Ne yapar?
- CSV/TSV dosyalarını, toplu içe aktarıma uygun olacak şekilde `INSERT` ifadeleri içeren `.sql` dosyalarına dönüştürür.
- Dosya kodlamasını otomatik algılar (isterseniz manuel de belirtebilirsiniz).
- NULL benzeri değerleri yönetir, tırnak ve ters bölü karakterlerini SQL güvenliği için kaçar.
- Şunları özelleştirebilirsiniz: batch boyutu, `INSERT` başına satır sayısı, ayırıcı, çıktı dizini/önek.
- Windows, macOS ve Linux üzerinde çalışır.

### Ana fonksiyon
`convert_to_sql_batches(input_file, table_name, columns, output_prefix='output', output_dir='.', batch_size=1_000_000, rows_per_insert=1_000, delimiter='\t', has_header=True, encoding='auto')`

### Hızlı başlangıç
```bash
python ConvertToBatchSql.py
```
`__main__` bloğundaki ayarları (girdi yolu, tablo adı, sütunlar vb.) güncelleyin.

### Çıktı
Seçtiğiniz `output_dir` altında birden fazla `.sql` dosyası (örn. `output_1.sql`, `output_2.sql`, ...) oluşturulur.

---

## Deutsch

### Was macht das Skript?
- Konvertiert CSV/TSV in `.sql`-Dateien mit gebündelten `INSERT`-Anweisungen für Massenimporte.
- Erkennt die Dateikodierung automatisch (oder manuell festlegbar).
- Behandelt NULL-ähnliche Werte und escaped Anführungszeichen sowie Backslashes für SQL-Sicherheit.
- Anpassen möglich: Batch-Größe, Zeilen pro `INSERT`, Trennzeichen, Ausgabeverzeichnis/-präfix.
- Funktioniert unter Windows, macOS und Linux.

### Hauptfunktion
`convert_to_sql_batches(input_file, table_name, columns, output_prefix='output', output_dir='.', batch_size=1_000_000, rows_per_insert=1_000, delimiter='\t', has_header=True, encoding='auto')`

### Schnellstart
```bash
python ConvertToBatchSql.py
```
Aktualisieren Sie die Einstellungen im `__main__`-Block (Eingabepfad, Tabellenname, Spalten usw.).

### Ausgabe
Mehrere `.sql`-Dateien (z. B. `output_1.sql`, `output_2.sql`, ...) werden im angegebenen `output_dir` erzeugt.
