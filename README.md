# CSV 数据看板（Streamlit Web 应用）

> 《Python 数据采集与处理》综合实验：使用 Streamlit 构建 Web 应用，通过 GitHub 部署到 Streamlit Community Cloud。

- **线上地址**：<https://dpj91-csv-dashboard.streamlit.app>
- **GitHub 仓库**：<https://github.com/DPJ-91/streamlit-demo>

## 线上效果

![云端运行效果](screenshots/app_cloud.png)

## 功能

| 功能 | 说明 |
| --- | --- |
| 上传 CSV | 支持上传含「日期、类别、金额」三列的 CSV 文件，UTF-8 编码 |
| 内置演示数据 | 未上传文件时自动展示 120 行演示数据，打开即可看到效果 |
| 侧边栏筛选 | 按类别多选、起止日期、图表显示的类别数量筛选 |
| 指标卡 | 记录数、总金额、平均金额、类别数 |
| 图表 | 各类别金额汇总横向柱状图 + 月度金额趋势折线图 |
| 数据导出 | 明细表格展示，并可下载筛选后的 CSV |

## 本地运行

```bash
# 1. 创建并激活虚拟环境
python -m venv .venv
.venv\Scripts\activate        # Windows
# source .venv/bin/activate   # macOS / Linux

# 2. 安装依赖
pip install -r requirements.txt

# 3. 启动应用（默认 http://localhost:8501）
streamlit run app.py
```

## 目录结构

```
streamlit-demo/
├── app.py              # 主程序（部署入口）
├── requirements.txt    # 依赖清单
├── README.md           # 项目说明与访问地址
├── .gitignore          # 排除虚拟环境、缓存与密钥
├── data/
│   └── sample.csv      # 示例数据
└── screenshots/        # 本地与云端运行截图
```

## CSV 格式

| 日期 | 类别 | 金额 |
| --- | --- | --- |
| 2026-01-01 | 娱乐 | 178.39 |
| 2026-01-03 | 居住 | 74.80 |

## 技术要点

- `@st.cache_data` 缓存 CSV 解析与演示数据生成，交互时不重复计算；
- 控件改动会让脚本从头重跑，因此按「读取 → 筛选 → 展示」顺序写在顶层；
- 统一使用相对路径，无本地绝对路径；不依赖任何密钥，`requirements.txt` 只保留 3 个库，构建快。
