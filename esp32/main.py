import network
import time
import json
import dht

from machine import Pin, time_pulse_us
from umqtt.simple import MQTTClient
from wifi_config import WIFI_SSID, WIFI_PASS, MQTT_USER, MQTT_PASS

# =====================================
# 1. 基本設定
# =====================================

STUDENT_ID = "D1546691"

MQTT_BROKER = "mqtt.clearsky.idv.tw"
MQTT_PORT = 1883

CLIENT_ID = STUDENT_ID.encode()

TOPIC = (STUDENT_ID + "/aita/esp32/dht11").encode()
TOPIC_CMD = (STUDENT_ID + "/aita/esp32/cmd").encode()

INTERVAL = 3

# =====================================
# 2. 感測器設定
# =====================================

sensor = dht.DHT22(Pin(4))

trig = Pin(5, Pin.OUT)
echo = Pin(18, Pin.IN)

trig.off()

# RGB LED
red = Pin(23, Pin.OUT)
green = Pin(22, Pin.OUT)
blue = Pin(21, Pin.OUT)

red.off()
green.off()
blue.off()

led_enabled = True

# =====================================
# 3. LED 顏色控制
# =====================================

def set_color(r, g, b):
    """設定RGB LED的顏色。"""

    red.value(r)
    green.value(g)
    blue.value(b)


def control_led(distance):
    """根據距離控制LED並回傳狀態。"""

    if not led_enabled:
        set_color(0, 0, 0)
        return "LED關閉"

    if distance is None:
        set_color(0, 0, 1)
        return "感測異常"

    elif distance < 30:
        set_color(1, 0, 0)
        return "距離過近"

    elif distance < 50:
        set_color(1, 1, 0)
        return "距離偏近"

    else:
        set_color(0, 1, 0)
        return "距離正常"


# =====================================
# 4. 超音波距離測量
# =====================================

def read_distance():
    """測量超音波距離，單位為公分。"""

    try:
        trig.off()
        time.sleep_us(3)

        trig.on()
        time.sleep_us(10)
        trig.off()

        duration = time_pulse_us(echo, 1, 40000)

        if duration < 0:
            print("未收到有效回波")
            return None

        distance = duration * 0.0343 / 2

        if distance < 2 or distance > 400:
            return None

        return round(distance, 2)

    except Exception as e:
        print("超音波錯誤：", e)
        return None


# =====================================
# 5. 溫濕度測量
# =====================================

def read_dht():
    """讀取DHT22溫度與濕度。"""

    try:
        sensor.measure()

        temp = sensor.temperature()
        hum = sensor.humidity()

        return temp, hum

    except Exception as e:
        print("DHT22讀取失敗：", e)
        return None, None


# =====================================
# 6. Wi-Fi連線
# =====================================

def wifi_connect():
    """連接Wi-Fi並回傳網路物件。"""

    wlan = network.WLAN(network.STA_IF)

    if wlan.isconnected():
        return wlan

    wlan.active(False)
    time.sleep(2)

    wlan.active(True)
    time.sleep(2)

    wlan.connect(WIFI_SSID, WIFI_PASS)

    for i in range(30):

        if wlan.isconnected():
            print("Wi-Fi連線成功")
            print("IP：", wlan.ifconfig()[0])
            return wlan

        print("等待連線：", i + 1)
        time.sleep(1)

    raise RuntimeError("Wi-Fi連線失敗")


# =====================================
# 7. MQTT遠端控制
# =====================================

def mqtt_callback(topic, msg):
    """接收MQTT遠端控制指令。"""

    global led_enabled

    if topic == TOPIC_CMD:

        if msg == b"ON":
            led_enabled = True
            print("LED自動控制開啟")

        elif msg == b"OFF":
            led_enabled = False
            set_color(0, 0, 0)
            print("LED關閉")


# =====================================
# 8. MQTT連線
# =====================================

def mqtt_connect():
    """連接MQTT伺服器並訂閱控制主題。"""

    client = MQTTClient(
        CLIENT_ID,
        MQTT_BROKER,
        port=MQTT_PORT,
        user=MQTT_USER.encode(),
        password=MQTT_PASS.encode(),
        keepalive=60
    )

    client.set_callback(mqtt_callback)
    client.connect()
    client.subscribe(TOPIC_CMD, qos=0)

    print("MQTT連線成功")

    return client


# =====================================
# 9. 主程式
# =====================================

def main():
    """執行感測器讀取與MQTT資料傳輸。"""

    client = None
    wlan = network.WLAN(network.STA_IF)

    time.sleep(2)

    try:

        while True:

            temp, hum = read_dht()

            distance = read_distance()

            status = control_led(distance)

            print("======================")
            print("溫度：", temp)
            print("濕度：", hum)
            print("距離：", distance)
            print("狀態：", status)

            # 建立感測資料字典
            data = {
                "temp": temp,
                "hum": hum,
                "distance": distance
            }

            payload = json.dumps(data)

            try:

                if not wlan.isconnected():
                    client = None
                    wlan = wifi_connect()

                if client is None:
                    client = mqtt_connect()

                # 檢查控制指令
                client.check_msg()

                # 發布感測資料
                client.publish(
                    TOPIC,
                    payload.encode(),
                    retain=False,
                    qos=0
                )

                print("Published:", payload)

            except Exception as e:

                print("通訊錯誤：", e)

                if client is not None:
                    try:
                        client.disconnect()
                    except Exception:
                        pass

                client = None

            time.sleep(INTERVAL)

    except KeyboardInterrupt:
        print("程式停止")

    finally:

        set_color(0, 0, 0)

        if client is not None:
            try:
                client.disconnect()
            except Exception:
                pass


if __name__ == "__main__":
    main()