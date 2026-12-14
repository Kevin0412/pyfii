# 《弓弦》Arco · PyFii 编队仿真示例

《D 大调卡农》九机编队，6 米仿真场，展示视频约 66 秒。编舞实验由 GPT‑6.3 Astra High 使用 PyFii 完成；PyFii 项目由 Kevin0412 开发。本例用于展示编排、Fii 工程回读和原版评委视角，**仅用于离线仿真，不是实飞验证或许可**。

- **直接打开**：将 `Arco.fii.zip` 上传至 [PyFii 网页工作台](https://pyfii.cn/)，或解压后保留 `Arco/Arco.fii` 和同目录下整个动作组目录。
- **编辑/复现**：`design.py` 为可读的分段编舞源稿；使用仓库里的 PyFii 和编舞辅助函数。运行后生成独立的 `Arco-generated/`，不改压缩包中的工程。
- **固定评委视角**：方位角 90°、俯仰 0°，投影 `(600, 450)`。可检查箭头展开、错时波浪汇成十字、折扇收成菱形等队形变化。

从仓库根目录运行：

```bash
PYTHONPATH=src python examples/arco/design.py
```

或用已安装的 PyFii 回读解压后的工程：

```python
import pyfii as pf
from pyfii.fiiRead import from_fii

track = from_fii("Arco", fps=60, ignore_acc=False, workers=1)
pf.show(track, max_fps=60, FPS=30, save="Arco-Judge",
        ThreeD=True, imshow=[90, 0], d=(600, 450))
```

公开示例包未附第三方演奏录音，工程可无声预览；动作与灯光时间轴和原版一致。原参考曲为帕赫贝尔《D 大调卡农》。原版使用的[录音来源](https://commons.wikimedia.org/wiki/File:Canon_(2004)_-_Strolling_Strings_-_United_States_Air_Force_Band.mp3)另列在此，未将录音纳入本仓库或其许可证范围。

已使用原版 PyFii 200 Hz 回读：距离过近 0、动作未完成 0；最小水平间距约 59.97 厘米。这只描述仿真结果，不代表实飞可用。
