把 Ollama 的监听地址和端口写进 **`OLLAMA_HOST`** 环境变量（默认是 `127.0.0.1:11434`），重启 Ollama 服务生效后，再用 Python 通过 `os.getenv("OLLAMA_HOST")` 读取并拼成请求地址即可。

1. 设置 `OLLAMA_HOST` 环境变量

- **Windows（图形界面）**：搜索“编辑账户的环境变量”，在用户变量或系统变量中新建 `OLLAMA_HOST`，值填如 `0.0.0.0:11434` 或 `127.0.0.1:11435`。先退出系统托盘里的 Ollama，再重新启动。详细步骤可参考 [Ollama 环境变量与 API 调用实战指南](https://blog.csdn.net/weixin_29253711/article/details/158625209)。
- **macOS**：终端执行 `launchctl setenv OLLAMA_HOST "0.0.0.0:11434"`，然后完全退出并重启 Ollama 应用。
- **Linux（systemd）**：执行 `sudo systemctl edit ollama.service`，在 `[Service]` 下添加 `Environment="OLLAMA_HOST=0.0.0.0:11434"`，随后重载并重启服务。 

#### 这里设置端口为11480

![image-20261224201119045](./如何把ollama服务的url设置到环境变量，然后用python代码获取.assets/image-20261224201119045.png)

#### 还可以设置OLLAMA_HOST_OPENAI,方便ChatOpenAI调用

![image-20261224201738315](./如何把ollama服务的url设置到环境变量，然后用python代码获取.assets/image-20261224201738315.png)



更多跨平台细节可看 [菜鸟教程 - Ollama 环境变量与服务配置](https://www.runoob.com/ollama/ollama-server-config.html)。

2. 用 Python 获取端口 / 拼接 base_url

`OLLAMA_HOST` 通常是 `host:port` 格式（有时也会带 `http://` 或只写端口），建议做一层兼容解析：

python

```
import os
from urllib.parse import urlparse


def get_ollama_endpoint(default_host: str = "127.0.0.1", default_port: int = 11434):
    raw = (os.getenv("OLLAMA_HOST") or "").strip()
    if not raw:
        return default_host, default_port, f"http://{default_host}:{default_port}"

    if raw.isdigit():
        port = int(raw)
        return default_host, port, f"http://{default_host}:{port}"

    candidate = raw if "://" in raw else f"http://{raw}"
    parsed = urlparse(candidate)

    host = parsed.hostname or default_host
    # 绑定 0.0.0.0 时，客户端本机连接通常改用 127.0.0.1
    connect_host = "127.0.0.1" if host == "0.0.0.0" else host
    port = parsed.port or default_port
    scheme = parsed.scheme or "http"
    base_url = f"{scheme}://{connect_host}:{port}"
    return host, port, base_url


host, port, base_url = get_ollama_endpoint()
print(f"host={host}, port={port}, base_url={base_url}")
```

请谨慎使用此类代码。

如果本地有 `.env` 文件，在读取前先调用 `load_dotenv(override=True)` 即可让 Python 读到项目级配置；如果是直接接 `ollama` 官方 SDK 或 OpenAI 兼容客户端，把 `base_url` 传进去就行。