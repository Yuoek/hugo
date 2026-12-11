from fastapi import FastAPI, Query
import paho.mqtt.client as mqtt
import threading
import time
import random
from datetime import datetime
from typing import List, Optional, Dict, Any

app = FastAPI(title="家禽棚传感器后端服务")

# ===================== 内存数据库（项目演示用，重启丢失数据） =====================
sensor_data_list: List[Dict[str, Any]] = []

# ===================== 模拟器全局变量 =====================
sim_run = False
sim_thread: Optional[threading.Thread] = None

# ===================== MQTT配置（EMQX，连不上可忽略） =====================
mqtt_broker = "127.0.0.1"
mqtt_port = 1883
mqtt_topic = "poultry/sensor"

mqtt_client = mqtt.Client(protocol=mqtt.MQTTv5)

def on_connect(client, userdata, flags, rc):
    if rc == 0:
        print("MQTT连接成功")
        client.subscribe(mqtt_topic)
    else:
        print(f"MQTT连接失败(未安装EMQX可忽略):{rc}")

def on_message(client, userdata, msg):
    try:
        payload = msg.payload.decode()
        print("MQTT收到数据：", payload)
    except Exception as e:
        print("MQTT解析错误：", e)

mqtt_client.on_connect = on_connect
mqtt_client.on_message = on_message
try:
    mqtt_client.connect(mqtt_broker, mqtt_port, 60)
    mqtt_client.loop_start()
except Exception as e:
    print(f"MQTT连接失败(未安装EMQX可忽略):{e}")

# ===================== 数据保存函数 =====================
def save_sensor_data(temp: float, hum: float, nh3: float, co2: float, light: float):
    now = datetime.now()
    item = {
        "temperature": temp,
        "humidity": hum,
        "nh3": nh3,
        "co2": co2,
        "light": light,
        "create_time": now.strftime("%Y-%m-%d %H:%M:%S"),
        "ts": now.timestamp()
    }
   
    print(f"✅ 生成传感器数据：温度{temp}℃，湿度{hum}%，氨气{nh3}，CO2{co2}，光照{light}")

    sensor_data_list.append(item)


# ===================== 模拟器后台循环任务 =====================
def simulator_task():
    global sim_run
    while sim_run:
        # 家禽棚合理范围随机值
        temp = round(random.uniform(24, 29), 2)
        hum = round(random.uniform(60, 78), 2)
        nh3 = round(random.uniform(5, 20), 2)
        co2 = round(random.uniform(600, 1200), 2)
        light = round(random.uniform(100, 500), 2)
        save_sensor_data(temp, hum, nh3, co2, light)
        time.sleep(3)  # 每3秒一条

# ===================== 接口定义 =====================
@app.post("/api/simulator/start")
def start_simulator():
    global sim_run, sim_thread
    if sim_run:
        return {"code": 200, "msg": "模拟器已经在运行中"}
    sim_run = True
    sim_thread = threading.Thread(target=simulator_task, daemon=True)
    sim_thread.start()
    return {"code": 200, "msg": "模拟器已开启，开始自动生成家禽棚环境数据"}

@app.post("/api/simulator/stop")
def stop_simulator():
    global sim_run
    sim_run = False
    return {"code": 200, "msg": "模拟器已停止"}

@app.get("/api/sensor/latest")
def get_latest():
    if len(sensor_data_list) == 0:
        return {"code": 200, "data": None}
    return {"code": 200, "data": sensor_data_list[-1]}

@app.get("/api/sensor/history")
def get_history(
    start_time: str = Query(..., description="起始时间，格式：2026-11-18 22:30:00"),
    end_time: str = Query(..., description="结束时间，格式：2026-11-18 22:50:00")
):
    try:
        start_dt = datetime.strptime(start_time, "%Y-%m-%d %H:%M:%S")
        end_dt = datetime.strptime(end_time, "%Y-%m-%d %H:%M:%S")
        start_ts = start_dt.timestamp()
        end_ts = end_dt.timestamp()
        res = [x for x in sensor_data_list if start_ts <= x["ts"] <= end_ts]
        return {"code": 200, "count": len(res), "data": res}
    except Exception as e:
        return {"code": 400, "msg": f"时间格式错误！请使用 YYYY-MM-DD HH:mm:ss，错误：{str(e)}"}

if __name__ == "__main__":
    import uvicorn
    uvicorn.run("sensor_service:app", host="0.0.0.0", port=8000)
