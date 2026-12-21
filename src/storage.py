import csv
from datetime import datetime
from pathlib import Path

# CSV 儲存位置
FILE_NAME = Path(__file__).resolve().parent.parent / "data.csv"


def save_data(data, status):
    """將感測器資料寫入CSV檔案。"""

    try:
        # 判斷是否需要建立標題
        new_file = not FILE_NAME.exists() or FILE_NAME.stat().st_size == 0

        with open(FILE_NAME, "a",
                  newline="", encoding="utf-8-sig") as file:

            writer = csv.writer(file)

            # 第一次建立檔案時加入標題
            if new_file:
                writer.writerow([
                    "時間",
                    "溫度",
                    "濕度",
                    "距離",
                    "狀態"
                ])

            # 取得目前時間
            now = datetime.now().strftime("%Y-%m-%d %H:%M:%S")

            # 寫入感測器資料
            writer.writerow([
                now,
                data.get("temp"),
                data.get("hum"),
                data.get("distance"),
                status
            ])

        return True

    except OSError as e:
        print("CSV儲存失敗：", e)
        return False