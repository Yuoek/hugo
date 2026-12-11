import requests
import csv

# 不填时间筛选，直接拿全部数据
resp = requests.get("http://127.0.0.1:8000/api/sensor/history", params={
    "start_time": "2020-01-01 00:00:00",
    "end_time": "2099-12-31 23:59:59"
})
res_json = resp.json()
data = res_json["data"]

if not data:
    print("没有采集到数据！检查模拟器是否启动采集、服务有没有关")
else:
    with open("sensor_result.csv", "w", newline="", encoding="utf-8-sig") as f:
        header = data[0].keys()
        writer = csv.DictWriter(f, fieldnames=header)
        writer.writeheader()
        writer.writerows(data)
    print(f"导出成功！一共 {len(data)} 条数据，文件：sensor_result.csv")
