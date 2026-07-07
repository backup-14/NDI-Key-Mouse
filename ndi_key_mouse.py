import asyncio
from contextlib import asynccontextmanager

from fastapi import FastAPI, WebSocket, WebSocketDisconnect
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import HTMLResponse
from pynput import keyboard, mouse
import uvicorn
import threading

# Companion 默认占用 8000，overlay 使用独立端口
PORT = 8765

connected_clients: set[WebSocket] = set()
pressed_keys: set[str] = set()
main_loop: asyncio.AbstractEventLoop | None = None

KEY_ALIASES = {
    "SHIFT_L": "SHIFT",
    "SHIFT_R": "SHIFT",
    "CTRL_L": "CTRL",
    "CTRL_R": "CTRL",
    "ALT_L": "ALT",
    "ALT_GR": "ALT",
    "ALT_R": "ALT",
}


def normalize_key(key) -> str:
    try:
        key_name = key.char.upper()
    except AttributeError:
        key_name = str(key).replace("Key.", "").upper()
    return KEY_ALIASES.get(key_name, key_name)


async def _send_all(data: dict) -> None:
    dead = []
    for client in list(connected_clients):
        try:
            await client.send_json(data)
        except Exception:
            dead.append(client)
    for client in dead:
        connected_clients.discard(client)


def broadcast(data: dict) -> None:
    if not connected_clients or main_loop is None:
        return
    asyncio.run_coroutine_threadsafe(_send_all(data), main_loop)


def on_press(key) -> None:
    key_name = normalize_key(key)
    if key_name not in pressed_keys:
        pressed_keys.add(key_name)
        broadcast({"type": "keydown", "key": key_name})


def on_release(key) -> None:
    key_name = normalize_key(key)
    if key_name in pressed_keys:
        pressed_keys.remove(key_name)
        broadcast({"type": "keyup", "key": key_name})


def on_click(x, y, button, pressed) -> None:
    btn_name = str(button).replace("Button.", "")
    broadcast({"type": "mousedown" if pressed else "mouseup", "button": btn_name})


def start_listeners() -> None:
    keyboard.Listener(on_press=on_press, on_release=on_release).start()
    mouse.Listener(on_click=on_click).start()


@asynccontextmanager
async def lifespan(app: FastAPI):
    global main_loop
    main_loop = asyncio.get_running_loop()
    threading.Thread(target=start_listeners, daemon=True).start()
    yield
    main_loop = None


app = FastAPI(lifespan=lifespan)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


@app.websocket("/ws")
async def websocket_endpoint(websocket: WebSocket):
    await websocket.accept()
    connected_clients.add(websocket)
    try:
        while True:
            await websocket.receive_text()
    except WebSocketDisconnect:
        pass
    finally:
        connected_clients.discard(websocket)


@app.get("/", response_class=HTMLResponse)
def read_root():
    return HTMLResponse(content=HTML_TEMPLATE.strip(), media_type="text/html; charset=utf-8")


HTML_TEMPLATE = """<!DOCTYPE html>
<html>
<head>
    <meta charset="UTF-8">
    <meta http-equiv="Content-Type" content="text/html; charset=utf-8">
    <style>
        * { box-sizing: border-box; }
        :root {
            /* 标准键帽单位，约等于物理键盘 1U */
            --u: 42px;
            --g: 4px;
            --border: 2px;
            --scale: 1;
            --panel-bg-opacity: 0.72;
        }
        body {
            margin: 0;
            background: transparent;
            font-family: Arial, sans-serif;
            overflow: hidden;
        }
        .overlay-root {
            display: inline-block;
            transform: scale(var(--scale));
            transform-origin: top left;
        }
        .wrapper {
            display: inline-flex;
            align-items: flex-end;
            gap: calc(var(--u) * 0.75);
            padding: 14px 16px;
            background: rgba(0, 0, 0, var(--panel-bg-opacity));
            border-radius: 14px;
        }
        .key, .mouse-btn {
            border: var(--border) solid #ffffff;
            border-radius: 7px;
            color: #ffffff;
            background: rgba(255, 255, 255, 0.08);
            display: flex;
            align-items: center;
            justify-content: center;
            font-weight: bold;
            line-height: 1;
            transition: background-color 0.05s ease, transform 0.05s ease;
            user-select: none;
        }
        .key {
            width: var(--u);
            height: var(--u);
            font-size: 17px;
        }
        .keyboard-block {
            display: flex;
            flex-direction: column;
            gap: var(--g);
        }
        /* WASD 原生十字布局：W 在 S 正上方 */
        .wasd {
            display: flex;
            flex-direction: column;
            align-items: center;
            gap: var(--g);
        }
        .wasd-row {
            display: flex;
            gap: var(--g);
        }
        .wasd-row.top {
            width: calc(var(--u) * 3 + var(--g) * 2);
            justify-content: center;
        }
        /* 底行：左 Shift + 空格，比例接近真实键盘 (2.25U + 6U) */
        .bottom-row {
            display: flex;
            gap: var(--g);
            margin-top: var(--g);
        }
        .key.shift {
            width: calc(var(--u) * 2.25 + var(--g));
            height: var(--u);
            font-size: 13px;
        }
        .key.space {
            width: calc(var(--u) * 4.5 + var(--g) * 4);
            height: var(--u);
            font-size: 13px;
        }
        /* 鼠标：按键区在顶部，比例接近常见右手鼠标 */
        .mouse-block {
            display: flex;
            flex-direction: column;
            align-items: center;
            gap: 6px;
        }
        .mouse-label {
            color: rgba(255, 255, 255, 0.55);
            font-size: 11px;
            letter-spacing: 0.05em;
        }
        .mouse-body {
            width: calc(var(--u) * 1.55);
            height: calc(var(--u) * 2.35);
            border: var(--border) solid #ffffff;
            border-radius: 22px 22px 28px 28px;
            background: rgba(255, 255, 255, 0.05);
            display: flex;
            flex-direction: column;
            overflow: hidden;
        }
        .mouse-buttons {
            display: flex;
            height: 38%;
            border-bottom: 1px solid rgba(255, 255, 255, 0.45);
        }
        .mouse-btn {
            flex: 1;
            height: 100%;
            border: none;
            border-radius: 0;
            font-size: 14px;
        }
        .mouse-btn:first-child {
            border-right: 1px solid rgba(255, 255, 255, 0.45);
        }
        .mouse-palm {
            flex: 1;
        }
        .active {
            background-color: #c8102e !important;
            color: #ffffff;
            transform: scale(0.96);
        }
        .status {
            position: fixed;
            top: 6px;
            right: 8px;
            width: 10px;
            height: 10px;
            border-radius: 50%;
            background: #666;
        }
        .status.connected { background: #22c55e; }
        .status.error { background: #ef4444; }
        .settings-toggle {
            position: fixed;
            top: 8px;
            left: 8px;
            z-index: 20;
            border: 1px solid rgba(255, 255, 255, 0.35);
            background: rgba(0, 0, 0, 0.65);
            color: #fff;
            border-radius: 8px;
            padding: 6px 10px;
            font-size: 12px;
            cursor: pointer;
        }
        .settings-toggle:hover { background: rgba(0, 0, 0, 0.85); }
        .settings-panel {
            position: fixed;
            top: 40px;
            left: 8px;
            z-index: 20;
            width: 240px;
            padding: 12px 14px;
            border-radius: 10px;
            border: 1px solid rgba(255, 255, 255, 0.25);
            background: rgba(20, 20, 20, 0.92);
            color: #fff;
            font-size: 12px;
            box-shadow: 0 8px 24px rgba(0, 0, 0, 0.35);
        }
        .settings-panel.hidden { display: none; }
        .settings-panel h3 {
            margin: 0 0 10px;
            font-size: 13px;
            font-weight: 600;
        }
        .setting-row {
            margin-bottom: 12px;
        }
        .setting-row label {
            display: flex;
            justify-content: space-between;
            margin-bottom: 6px;
        }
        .setting-row input[type="range"] {
            width: 100%;
            accent-color: #c8102e;
        }
        .setting-actions {
            display: flex;
            gap: 8px;
            margin-top: 4px;
        }
        .setting-actions button {
            flex: 1;
            border: 1px solid rgba(255, 255, 255, 0.25);
            background: rgba(255, 255, 255, 0.08);
            color: #fff;
            border-radius: 6px;
            padding: 6px 8px;
            font-size: 11px;
            cursor: pointer;
        }
        .setting-actions button:hover {
            background: rgba(255, 255, 255, 0.16);
        }
        body.hide-settings .settings-toggle,
        body.hide-settings .settings-panel {
            display: none !important;
        }
    </style>
</head>
<body>
    <div class="status" id="status" title="WebSocket 未连接"></div>
    <button class="settings-toggle" id="settingsToggle" type="button">⚙ 设置</button>
    <div class="settings-panel" id="settingsPanel">
        <h3>画面设置</h3>
        <div class="setting-row">
            <label>
                <span>缩放比例</span>
                <strong id="scaleValue">100%</strong>
            </label>
            <input type="range" id="scaleSlider" min="50" max="200" step="5" value="100">
        </div>
        <div class="setting-row">
            <label>
                <span>背景透明度</span>
                <strong id="opacityValue">72%</strong>
            </label>
            <input type="range" id="opacitySlider" min="0" max="100" step="1" value="72">
        </div>
        <div class="setting-actions">
            <button type="button" id="resetSettings">恢复默认</button>
            <button type="button" id="hideSettingsBar">隐藏设置栏</button>
        </div>
    </div>
    <div class="overlay-root" id="overlayRoot">
    <div class="wrapper">
        <div class="keyboard-block">
            <div class="wasd">
                <div class="wasd-row top">
                    <div class="key" id="W">W</div>
                </div>
                <div class="wasd-row">
                    <div class="key" id="A">A</div>
                    <div class="key" id="S">S</div>
                    <div class="key" id="D">D</div>
                </div>
            </div>
            <div class="bottom-row">
                <div class="key shift" id="SHIFT">Shift</div>
                <div class="key space" id="SPACE">Space</div>
            </div>
        </div>
        <div class="mouse-block">
            <div class="mouse-label">MOUSE</div>
            <div class="mouse-body">
                <div class="mouse-buttons">
                    <div class="mouse-btn" id="mouse_left">L</div>
                    <div class="mouse-btn" id="mouse_right">R</div>
                </div>
                <div class="mouse-palm"></div>
            </div>
        </div>
    </div>
    </div>

    <script>
        const statusEl = document.getElementById("status");
        const overlayRoot = document.getElementById("overlayRoot");
        const settingsPanel = document.getElementById("settingsPanel");
        const settingsToggle = document.getElementById("settingsToggle");
        const scaleSlider = document.getElementById("scaleSlider");
        const opacitySlider = document.getElementById("opacitySlider");
        const scaleValue = document.getElementById("scaleValue");
        const opacityValue = document.getElementById("opacityValue");
        const STORAGE_KEY = "ndi_key_mouse_settings";
        let ws;

        const defaults = { scale: 100, opacity: 72, panelOpen: true, hideSettings: false };

        function loadSettings() {
            try {
                return { ...defaults, ...JSON.parse(localStorage.getItem(STORAGE_KEY) || "{}") };
            } catch {
                return { ...defaults };
            }
        }

        function saveSettings(settings) {
            localStorage.setItem(STORAGE_KEY, JSON.stringify(settings));
        }

        function applySettings(settings) {
            document.documentElement.style.setProperty("--scale", (settings.scale / 100).toFixed(2));
            document.documentElement.style.setProperty("--panel-bg-opacity", (settings.opacity / 100).toFixed(2));
            scaleSlider.value = settings.scale;
            opacitySlider.value = settings.opacity;
            scaleValue.textContent = settings.scale + "%";
            opacityValue.textContent = settings.opacity + "%";
            settingsPanel.classList.toggle("hidden", !settings.panelOpen);
            document.body.classList.toggle("hide-settings", settings.hideSettings);
            settingsToggle.textContent = settings.panelOpen ? "⚙ 设置" : "⚙ 显示设置";
        }

        function currentSettings() {
            return {
                scale: Number(scaleSlider.value),
                opacity: Number(opacitySlider.value),
                panelOpen: !settingsPanel.classList.contains("hidden"),
                hideSettings: document.body.classList.contains("hide-settings"),
            };
        }

        let settings = loadSettings();
        if (new URLSearchParams(window.location.search).get("settings") === "1") {
            settings.hideSettings = false;
            settings.panelOpen = true;
        }
        applySettings(settings);
        saveSettings(settings);

        settingsToggle.addEventListener("click", function() {
            settings.panelOpen = settingsPanel.classList.contains("hidden");
            settingsPanel.classList.toggle("hidden");
            settingsToggle.textContent = settingsPanel.classList.contains("hidden") ? "⚙ 显示设置" : "⚙ 设置";
            saveSettings({ ...settings, ...currentSettings() });
        });

        scaleSlider.addEventListener("input", function() {
            settings = { ...settings, ...currentSettings() };
            applySettings(settings);
            saveSettings(settings);
        });

        opacitySlider.addEventListener("input", function() {
            settings = { ...settings, ...currentSettings() };
            applySettings(settings);
            saveSettings(settings);
        });

        document.getElementById("resetSettings").addEventListener("click", function() {
            settings = { ...defaults, hideSettings: settings.hideSettings, panelOpen: settings.panelOpen };
            applySettings(settings);
            saveSettings(settings);
        });

        document.getElementById("hideSettingsBar").addEventListener("click", function() {
            settings = { ...settings, ...currentSettings(), hideSettings: true, panelOpen: false };
            applySettings(settings);
            saveSettings(settings);
        });

        function setStatus(state, title) {
            statusEl.className = "status " + state;
            statusEl.title = title;
        }

        function applyEvent(data) {
            if (data.type === "keydown") {
                const el = document.getElementById(data.key);
                if (el) el.classList.add("active");
            } else if (data.type === "keyup") {
                const el = document.getElementById(data.key);
                if (el) el.classList.remove("active");
            } else if (data.type === "mousedown") {
                const el = document.getElementById("mouse_" + data.button);
                if (el) el.classList.add("active");
            } else if (data.type === "mouseup") {
                const el = document.getElementById("mouse_" + data.button);
                if (el) el.classList.remove("active");
            }
        }

        function connect() {
            ws = new WebSocket("ws://" + window.location.host + "/ws");
            ws.onopen = function() {
                setStatus("connected", "WebSocket 已连接");
            };
            ws.onmessage = function(event) {
                applyEvent(JSON.parse(event.data));
            };
            ws.onclose = function() {
                setStatus("error", "WebSocket 断开，3 秒后重连");
                setTimeout(connect, 3000);
            };
            ws.onerror = function() {
                setStatus("error", "WebSocket 连接失败");
            };
        }

        connect();
    </script>
</body>
</html>
"""


if __name__ == "__main__":
    import multiprocessing
    multiprocessing.freeze_support()
    print(f"Overlay 服务: http://127.0.0.1:{PORT}/")
    print(f"TriCaster Browser 填: http://本机IP:{PORT}/")
    print("若按键无反应，请确认已安装 websockets: pip install websockets")
    uvicorn.run(app, host="0.0.0.0", port=PORT)
