import cv2
import threading
import time
from collections import deque
import numpy as np

class PoultryCoopVideoCapture:
    """家禽棚视频采集模块：支持RTSP/USB摄像头/本地视频，断线自动重连，多线程取最新帧"""
    def __init__(self, source, reconnect_delay=2.0, max_reconnect=10):
        self.source = source
        self.reconnect_delay = reconnect_delay
        self.max_reconnect = max_reconnect
        self.cap = None
        self.running = False
        self.latest_frame = None
        self.lock = threading.Lock()
        # 统计指标
        self.frame_cnt = 0
        self.drop_cnt = 0
        self.reconnect_cnt = 0
        self.fps_window = deque(maxlen=30)
        self.last_t = time.time()

    def _open_stream(self):
        """打开视频流，RTSP设置TCP传输，减小缓冲区，丢弃损坏帧"""
        if isinstance(self.source, str) and self.source.startswith("rtsp"):
            self.cap = cv2.VideoCapture(self.source, cv2.CAP_FFMPEG)
            self.cap.set(cv2.CAP_PROP_RTSP_TRANSPORT, cv2.CAP_RTSP_TRANSPORT_TCP)
            self.cap.set(cv2.CAP_PROP_BUFFERSIZE, 1)
            self.cap.set(cv2.CAP_PROP_TIMEOUT, 3000)
        else:
            self.cap = cv2.VideoCapture(self.source)
        return self.cap.isOpened()

    def _capture_thread(self):
        """后台采集线程：持续读帧，断线自动重连"""
        while self.running:
            if self.cap is None or not self.cap.isOpened():
                if self.reconnect_cnt >= self.max_reconnect:
                    break
                time.sleep(self.reconnect_delay)
                ok = self._open_stream()
                if not ok:
                    self.reconnect_cnt += 1
                    continue
                self.reconnect_cnt = 0
            ret, frame = self.cap.read()
            if not ret or frame is None:
                self.cap.release()
                self.cap = None
                self.drop_cnt += 1
                continue
            # 滑动窗口fps统计
            now = time.time()
            delta = now - self.last_t
            self.last_t = now
            self.fps_window.append(1.0 / delta if delta > 1e-6 else 0)
            self.frame_cnt += 1
            with self.lock:
                self.latest_frame = frame.copy()

    def start(self):
        self.running = True
        if not self._open_stream():
            self.reconnect_cnt += 1
        th = threading.Thread(target=self._capture_thread, daemon=True)
        th.start()

    def get_frame(self):
        """对外获取最新帧，给YOLO26/InsightFace分析模块调用"""
        with self.lock:
            if self.latest_frame is None:
                return None, False
            return self.latest_frame.copy(), True

    def get_status(self):
        avg_fps = float(np.mean(list(self.fps_window))) if len(self.fps_window) > 0 else 0.0
        return {
            "is_connected": (self.cap is not None and self.cap.isOpened()),
            "avg_fps": round(avg_fps, 2),
            "frame_total": self.frame_cnt,
            "drop_frames": self.drop_cnt,
            "reconnect_count": self.reconnect_cnt
        }

    def generate_mjpeg(self):
        """生成MJPEG流，供Web前端实时预览"""
        while self.running:
            frame, ok = self.get_frame()
            if not ok:
                time.sleep(0.2)
                continue
            ret, jpeg = cv2.imencode('.jpg', frame, [cv2.IMWRITE_JPEG_QUALITY, 70])
            yield (b'--frame\r\nContent-Type: image/jpeg\r\n\r\n' + jpeg.tobytes() + b'\r\n')

    def stop(self):
        self.running = False
        if self.cap is not None:
            self.cap.release()

if __name__ == "__main__":
    # 本地测试示例；无真实IP摄像头时可替换为本地视频文件路径
    vid = PoultryCoopVideoCapture(source=0)
    vid.start()
    try:
        while True:
            frm, ok = vid.get_frame()
            status = vid.get_status()
            print(f"status:{status}")
            if ok:
                cv2.imshow("Poultry-Camera", frm)
            if cv2.waitKey(1) & 0xFF == ord('q'):
                break
    finally:
        vid.stop()
        cv2.destroyAllWindows()
