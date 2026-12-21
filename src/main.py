import json
import math
from getpass import getpass

import paho.mqtt.client as mqtt

from storage import save_data
from analysis import check_distance, show_statistics


# =====================================
# MQTT 基本設定
# =====================================

BROKER = "mqtt.clearsky.idv.tw"
PORT = 1883

TOPIC = "D1546691/aita/esp32/dht11"

# 電腦端ID必須與ESP32不同
CLIENT_ID = "D1546691_PC"

# 歷史資料
history = []

# 預設警告距離
limit = 30


# =====================================
# 使用者輸入
# =====================================

def input_limit():
    """要求使用者輸入有效的警告距離。"""

    while True:

        try:
            value = float(input("請輸入警告距離（1～49cm）："))

            if 1 <= value <= 49:
                return value

            print("請輸入1～49之間的數字")

        except ValueError:
            print("輸入錯誤，請輸入數字")


# =====================================
# MQTT 連線成功
# =====================================

def on_connect(client, userdata, flags,
               reason_code, properties):
    """MQTT連線成功後訂閱感測器資料。"""

    if reason_code == 0:

        print("MQTT連線成功")

        client.subscribe(TOPIC, qos=0)

        print("訂閱成功：", TOPIC)

    else:
        print("MQTT連線失敗：", reason_code)


# =====================================
# MQTT 接收資料
# =====================================

def on_message(client, userdata, msg):
    """接收ESP32資料並儲存至CSV。"""

    try:

        # 將JSON轉換為Python字典
        data = json.loads(msg.payload.decode("utf-8"))

        if not isinstance(data, dict):
            raise ValueError("資料格式錯誤")

        # 驗證感測器欄位
        for key in ["temp", "hum", "distance"]:

            if key not in data:
                raise ValueError(f"缺少欄位：{key}")

            value = data[key]

            if value is not None:
                if type(value) not in (int, float):
                    raise ValueError("感測資料不是數字")

                if not math.isfinite(value):
                    raise ValueError("感測資料異常")

        temp = data["temp"]
        hum = data["hum"]
        distance = data["distance"]

        # 判斷距離狀態
        status = check_distance(distance, limit)

        print("\n==========================")
        print("智慧電腦桌環境監測系統")
        print("==========================")

        if temp is not None:
            print(f"溫度：{temp:.1f} °C")
        else:
            print("溫度：讀取失敗")

        if hum is not None:
            print(f"濕度：{hum:.1f} %")
        else:
            print("濕度：讀取失敗")

        if distance is not None:
            print(f"距離：{distance:.2f} cm")
        else:
            print("距離：未收到回波")

        print(f"狀態：{status}")

        # 儲存歷史紀錄
        history.append(data)

        # 保留最近100筆資料
        if len(history) > 100:
            history.pop(0)

        # 寫入CSV
        if save_data(data, status):
            print("CSV儲存成功")

        # 顯示統計結果
        print("--------------------------")
        print("歷史資料統計")

        show_statistics(history)

        print("==========================")

    except Exception as e:
        print("資料處理錯誤：", e)


# =====================================
# 主程式
# =====================================

def main():
    """啟動電腦端監測系統。"""

    global limit

    print("智慧電腦桌環境監測系統")
    print("學號：D1546691")

    # 使用者輸入警告距離
    limit = input_limit()

    # 輸入MQTT帳號密碼
    username = input("MQTT帳號：")
    password = getpass("MQTT密碼：")

    # 建立MQTT用戶端
    client = mqtt.Client(
        mqtt.CallbackAPIVersion.VERSION2,
        client_id=CLIENT_ID
    )

    client.username_pw_set(username, password)

    client.on_connect = on_connect
    client.on_message = on_message

    # 設定重新連線等待時間
    client.reconnect_delay_set(
        min_delay=1,
        max_delay=30
    )

    try:

        print("正在連接MQTT...")

        client.connect_async(BROKER, PORT, 60)

        client.loop_forever(retry_first_connection=True)

    except KeyboardInterrupt:
        print("\n程式已停止")

    except Exception as e:
        print("連線錯誤：", e)

    finally:
        client.disconnect()


if __name__ == "__main__":
    main()