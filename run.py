import config
from src.analyzer import OrderAnalyzer


def main():
    analyzer = OrderAnalyzer(
        data_dir=config.DATA_DIR,
        reports_dir=config.REPORTS_DIR,
        logs_dir=config.LOGS_DIR,
        report_filename=config.REPORT_FILENAME,
        log_filename=config.LOG_FILENAME,
        status_column=config.STATUS_COLUMN,
        target_status=config.TARGET_STATUS,
        amount_column=config.AMOUNT_COLUMN,
        required_columns=config.REQUIRED_COLUMNS,
    )

    processed_count, error_count = analyzer.process_all()

    print("Обработка завершена.")
    print(f"Успешно обработано файлов: {processed_count}")
    print(f"Файлов с ошибками (пропущено): {error_count}")


if __name__ == "__main__":
    main()
