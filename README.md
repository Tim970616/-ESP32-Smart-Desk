# 智慧電腦桌環境監測與距離提醒系統

## 一、專題基本資料

- 課程：115-1 基礎程式設計（一）
- 學系：人工智慧應用學士學位學程
- 姓名：蔡豐謄
- 學號：D1546691
- 開發工具：Thonny、VS Code、Node-RED、MQTT

## 二、專題介紹

我用esp32s接杜邦線、led、dht22、超音波感測器去做這樣東西，dht22是讓使用者知道環境的溫度與濕度適不適和看電腦以及用超音波感測距離配led讓眼睛知到甚麼是剛剛好的距離
## 三、使用者故事
我媽在我小時候就有跟我說不要看太近，但我又不知道哪個距離才算遠，剛好這個學程每個人都要使用電腦，如果太近的話就會讓眼睛有長久的傷害然後看不清楚，所以我想做這個來讓大家知道。

## 四、系統功能

- 即時溫度監測
- 即時濕度監測
- 超音波距離偵測
- RGB LED 自動變色提醒
- MQTT 即時資料傳輸
- Node-RED 儀表板顯示
- CSV 歷史資料紀錄
- 遞迴統計分析
- 網路異常重新連線

## 五、硬體設備清單

| 元件 | 數量 | 功能 |
|---|---|---|
| ESP32 | 1 | 系統控制 |
| DHT22 | 1 | 溫濕度偵測 |
| HC-SR04 | 1 | 距離偵測 |
| RGB LED | 1 | 距離提醒 |
| 麵包板 | 1 | 電路連接 |
| 杜邦線 | 多條 | 訊號傳輸 |
| 電阻 | 依實際配置 | 限流與電壓保護 |
| USB 傳輸線 | 1 | 供電與程式傳輸 |

## 六、硬體接線表

| 元件 | ESP32 腳位 | 電壓 |
|---|---|---|
| DHT22 DATA | GPIO 4 | 3.3V |
| HC-SR04 Trig | GPIO 5 | 3.3V 訊號 |
| HC-SR04 Echo | GPIO 18 | 需降壓至 3.3V |
| RGB 紅燈 | GPIO 23 | 3.3V |
| RGB 綠燈 | GPIO 22 | 3.3V |
| RGB 藍燈 | GPIO 21 | 3.3V |

標準 HC-SR04 使用 5V 供電，
Echo 需經過電平轉換或分壓保護。
RGB LED 各色腳位需串接限流電阻。

## 七、LED 控制邏輯

| 距離 | LED 顏色 | 狀態 |
|---|---|---|
| 50 cm 以上 | 🟢 綠色 | 正常 |
| 30～未滿50 cm | 🟡 黃色 | 距離偏近 |
| 小於30 cm | 🔴 紅色 | 距離過近 |
| 無有效回波 | 🔵 藍色 | 感測異常 |

## 八、系統架構圖

```mermaid
flowchart TD
    A[DHT22] --> C[ESP32]
    B[HC-SR04] --> C
    C --> D[RGB LED]
    C -->|Wi-Fi| E[MQTT Broker]
    E --> F[Node-RED]
    E --> G[Python]
    F --> H[Dashboard]
    G --> I[CSV]
    G --> J[統計分析]
```

## 九、裝置設備爆炸圖

![alt text](image.png)

## 十、MQTT 通訊規劃

| 項目 | 設定 |
|---|---|
| Broker | mqtt.clearsky.idv.tw |
| Port | 1883 |
| QoS | 0 |
| Retain | False |
| 傳輸間隔 | 約3秒 |

### MQTT Topic

| Topic | 方向 | 功能 |
|---|---|---|
| D1546691/aita/esp32/dht11 | ESP32 → Broker | 發布感測資料 |
| D1546691/aita/esp32/cmd | Broker → ESP32 | 接收控制指令 |

### JSON 資料格式

```json
{
    "temp": 26.5,
    "hum": 65.2,
    "distance": 42.15
}
```

由於感測資料會定期更新，因此採用 QoS 0，
降低資料傳輸負擔，並允許偶爾遺失單筆資料。

不使用 Retain，避免訂閱者接收到過期的感測數值。

## 十一、程式架構

| 檔案 | 功能 |
|---|---|
| esp32/main.py | ESP32 感測器控制 |
| src/main.py | MQTT 資料接收 |
| src/storage.py | CSV 資料儲存 |
| src/analysis.py | 遞迴與統計分析 |
| node-red/flow.json | Node-RED 流程設定 |

## 十二、安裝與執行方式

### 1. 安裝開發工具

- Python
- uv
- Thonny
- Node-RED
- MicroPython

### 2. 安裝 Python 套件

在專題根目錄開啟終端機並執行：

```bash
uv sync
```

### 3. 執行 ESP32

使用 Thonny 將 ESP32 程式與私人設定檔
儲存至開發板中，並設定 Wi-Fi 與 MQTT 帳密。

### 4. 執行電腦端 Python

```bash
uv run src/main.py
```

輸入警告距離30公分及 MQTT 帳號密碼。

### 5. 啟動 Node-RED

```bash
node-red
```

開啟以下網址：

http://localhost:1880

匯入 node-red/flow.json，
確認已安裝對應的 Dashboard 套件，
設定 MQTT 帳密後按下 Deploy。

### 6. 查看 Dashboard

使用傳統版 Dashboard 時開啟：

http://localhost:1880/ui

## 十三、資料儲存與分析

本系統使用 CSV 儲存以下資訊：

- 日期與時間
- 溫度
- 濕度
- 距離
- 距離狀態

透過遞迴函式 recursive_sum()，
將資料分割成較小的清單並計算總和，
進一步求出平均值。

另外使用 max() 與 min() 計算最大值及最小值。

## 十四、測試結果

| 測試項目 | 預期結果 | 實際結果 |
|---|---|---|
| 距離29.58cm | 距離過近 | 通過 |
| 距離49.51cm | 距離偏近 | 通過 |
| 距離132.09cm | 距離正常 | 通過 |
| MQTT資料接收 | 成功接收 | 通過 |
| CSV資料儲存 | 自動寫入 | 通過 |
| Wi-Fi斷線重連 | 自動重新連線 | 待測試 |

## 十五、已知問題與未來工作

### 已知問題

- 超音波可能受到其他物品干擾。
- 網路斷線時可能造成部分資料遺失。
- ESP32 與電腦端的警告門檻尚未自動同步。

### 未來工作

- 增加手機通知功能。
- 加入長時間使用電腦提醒。
- 增加歷史資料視覺化分析。
- 製作專用裝置外殼。

## 十六、參考資料

- 課程教材與期末專題說明
- https://docs.micropython.org/
- https://nodered.org/
- https://mqtt.org/

## 十七、AI 使用聲明

本專題使用 ChatGPT 
程式除錯、MQTT 通訊設定、
遞迴函式設計及文件內容整理。

我把的想法打成程式碼AI、際硬體接線、感測器測試、
GPIO 腳位調整、Node-RED 儀表板建置、
程式執行及資
- 遠端調整距離警告門檻。料紀錄驗證。