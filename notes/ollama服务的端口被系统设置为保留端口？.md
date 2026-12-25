***\*是的，在 Windows 下确实可能出现这种情况\****——最常见的是启用了 **Hyper-V**、WSL2 或 Docker Desktop 后，系统动态端口/保留端口段恰好把 Ollama 默认的 `11434` 划走，导致普通进程绑定失败。更多关于 Hyper-V 保留端口的冲突细节可以参考 [CSDN 的 Ollama 启动失败问题解析](https://blog.csdn.net/qq_27492797/article/details/148826945)。 [[1](https://www.runoob.com/ollama/ollama-troubleshooting.html), [2](https://segmentfault.com/a/1190000047863648), [3](https://blog.csdn.net/qq_27492797/article/details/148826945)]

1. 先确认是不是“保留端口”

打开 PowerShell 运行：

powershell

```
netsh interface ipv4 show excludedportrange protocol=tcp
```

请谨慎使用此类代码。

如果输出范围覆盖了 `11434`，基本就能坐实是系统保留段冲突；如果没在里面，再查是不是已有进程/后台实例占着（`netstat -ano | findstr :11434`）。 [[1](https://juejin.cn/post/7560649120610123828), [2](https://www.cnblogs.com/geekbruce/articles/18928022), [3](https://segmentfault.com/a/1190000047863648)]

2. 最快解法：改 `OLLAMA_HOST` 端口

不用折腾系统虚拟化组件，直接给 Ollama 换个端口最省事（社区里也常改到 `11435` 或 `12434`）： [[1](https://www.reddit.com/r/ollama/comments/1ghuf01/port_blocked/?tl=zh-hans), [2](https://segmentfault.com/a/1190000047863648)]

- **临时测试（当前终端）**：

  powershell

  ```
  $env:OLLAMA_HOST="127.0.0.1:11435"
  ollama serve
  ```

  请谨慎使用此类代码。

- **Windows 持久化（用户环境变量）**：

  powershell

  ```
  [System.Environment]::SetEnvironmentVariable("OLLAMA_HOST", "127.0.0.1:11435", "User")
  ```

  请谨慎使用此类代码。

  设好后完全退出任务栏里的 Ollama 再重新启动。更多环境变量配置方式可看 [Ollama 常见问题文档](https://ollama.readthedocs.io/faq/)。

   [[1](https://ollama.readthedocs.io/faq/), [2](https://segmentfault.com/a/1190000047863648)]

- 如果必须死磕 `11434`

- **重启网络/虚拟化相关服务**（有时能重新分配保留段，但重启后仍可能再撞上）。
- **排除端口**：在管理员 PowerShell 中尝试把 `11434` 加入排除/保留前先确认未被占用；若受 Hyper-V/WinNAT 机制限制无法释放，还是建议改端口或把调用方（客户端 / LangGraph / 脚本）的 `base_url` 同步指向新端口