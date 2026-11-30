import logging
from pathlib import Path
from typing import Dict, Any, Tuple
import pandas as pd


class OrderAnalyzer:
    """Класс для пакетного анализа CSV-файлов с заказами интернет-магазина."""

    def __init__(
        self,
        data_dir: Path,
        reports_dir: Path,
        logs_dir: Path,
        report_filename: str,
        log_filename: str,
        status_column: str = "status",
        target_status: str = "Delivered",
        amount_column: str = "total_amount",
        required_columns: set = None,
    ):
        self.data_dir = Path(data_dir)
        self.reports_dir = Path(reports_dir)
        self.logs_dir = Path(logs_dir)
        self.report_filename = report_filename
        self.status_column = status_column
        self.target_status = target_status
        self.amount_column = amount_column
        self.required_columns = required_columns or {status_column, amount_column}

        self.data_dir.mkdir(parents=True, exist_ok=True)
        self.reports_dir.mkdir(parents=True, exist_ok=True)
        self.logs_dir.mkdir(parents=True, exist_ok=True)

        self.logger = self._setup_logger(self.logs_dir / log_filename)

    def _setup_logger(self, log_path: Path) -> logging.Logger:
        logger = logging.getLogger("OrderAnalyzerLogger")
        logger.setLevel(logging.ERROR)

        if logger.hasHandlers():
            logger.handlers.clear()

        handler = logging.FileHandler(log_path, encoding="utf-8")
        formatter = logging.Formatter("%(asctime)s - %(levelname)s - %(message)s")
        handler.setFormatter(formatter)
        logger.addHandler(handler)
        return logger

    def load_file(self, file_path: Path) -> pd.DataFrame:
        df = pd.read_csv(file_path, on_bad_lines="error")

        if df.empty:
            raise ValueError("Файл пуст (нет строк с данными).")

        missing_cols = self.required_columns - set(df.columns)
        if missing_cols:
            raise ValueError(f"Отсутствуют обязательные колонки: {missing_cols}")

        if not pd.api.types.is_numeric_dtype(df[self.amount_column]):
            converted = pd.to_numeric(df[self.amount_column], errors="coerce")
            if converted.isna().any():
                raise ValueError(
                    f"Колонка '{self.amount_column}' содержит нечисловые значения или пустые ячейки."
                )
            df[self.amount_column] = converted

        return df

    def filter_delivered(self, df: pd.DataFrame) -> pd.DataFrame:
        return df[df[self.status_column] == self.target_status]

    def calculate_metrics(self, df: pd.DataFrame) -> Dict[str, Any]:
        orders_count = len(df)
        if orders_count == 0:
            return {"total_revenue": 0.0, "average_check": 0.0, "orders_count": 0}

        return {
            "total_revenue": round(float(df[self.amount_column].sum()), 2),
            "average_check": round(float(df[self.amount_column].mean()), 2),
            "orders_count": orders_count,
        }

    def process_single_file(self, file_path: Path) -> Dict[str, Any]:
        df = self.load_file(file_path)
        delivered_df = self.filter_delivered(df)
        metrics = self.calculate_metrics(delivered_df)
        return {"file_name": file_path.name, **metrics}

    def process_all(self) -> Tuple[int, int]:
        results = []
        processed_count = 0
        error_count = 0

        for file_path in sorted(self.data_dir.glob("*.csv")):
            try:
                file_metrics = self.process_single_file(file_path)
                results.append(file_metrics)
                processed_count += 1
            except Exception as e:
                error_count += 1
                self.logger.error(f"Ошибка при обработке '{file_path.name}': {e}")

        if results:
            report_df = pd.DataFrame(results)
            report_df.to_csv(self.reports_dir / self.report_filename, index=False, encoding="utf-8")

        return processed_count, error_count
