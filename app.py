# app.py —— CSV 数据看板：上传 CSV，自动生成指标卡、筛选与汇总图
import io

import numpy as np
import pandas as pd
import streamlit as st

st.set_page_config(page_title="CSV 数据看板", page_icon="📊", layout="wide")


@st.cache_data
def read_csv(data: bytes) -> pd.DataFrame:
    """把上传的 CSV 字节解析成 DataFrame，并做基础清洗。"""
    df = pd.read_csv(io.BytesIO(data))
    df["日期"] = pd.to_datetime(df["日期"], errors="coerce")
    df["金额"] = pd.to_numeric(df["金额"], errors="coerce")
    return df.dropna(subset=["日期", "金额"]).sort_values("日期")


@st.cache_data
def gen_demo(n: int = 120) -> pd.DataFrame:
    """生成一份内置演示数据，没上传文件时也能直接看到效果。"""
    rng = np.random.default_rng(2025)
    cats = ["餐饮", "交通", "购物", "娱乐", "居住"]
    dates = pd.to_datetime("2026-01-01") + pd.to_timedelta(rng.integers(0, 181, n), unit="D")
    amounts = rng.gamma(2.0, 45.0, n).round(2)
    df = pd.DataFrame({"日期": dates, "类别": rng.choice(cats, n), "金额": amounts})
    return df.sort_values("日期").reset_index(drop=True)


st.title("CSV 数据看板")
st.caption("上传一个包含「日期、类别、金额」三列的 CSV，自动生成指标卡与汇总图；不上传时展示内置演示数据。")

with st.sidebar:
    st.header("数据源")
    uploaded = st.file_uploader("上传 CSV 文件", type=["csv"])
    st.divider()
    st.header("筛选条件")

if uploaded is not None:
    try:
        raw = read_csv(uploaded.getvalue())
    except Exception as exc:  # 列缺失、编码错误等都在这里给出可读提示
        st.error(f"读取失败：{exc}。请确认文件含「日期、类别、金额」三列且为 UTF-8 编码。")
        st.stop()
    source = f"已上传：{uploaded.name}"
else:
    raw = gen_demo()
    source = "内置演示数据（上传 CSV 可替换）"

if raw.empty:
    st.warning("没有可用的数据行，请检查文件内容。")
    st.stop()

with st.sidebar:
    cats = sorted(raw["类别"].astype(str).unique())
    picked = st.multiselect("类别", cats, default=cats)
    d_min, d_max = raw["日期"].min().date(), raw["日期"].max().date()
    start = st.date_input("开始日期", value=d_min, min_value=d_min, max_value=d_max)
    end = st.date_input("结束日期", value=d_max, min_value=d_min, max_value=d_max)
    top_n = st.slider("图表显示前 N 个类别", 3, max(3, len(cats)), min(8, max(3, len(cats))))

df = raw[raw["类别"].isin(picked)].copy()
if start > end:
    st.error("开始日期晚于结束日期，请调整日期范围。")
    st.stop()
df = df[(df["日期"] >= pd.Timestamp(start)) & (df["日期"] <= pd.Timestamp(end))]

st.info(f"当前数据：{source}，筛选后共 **{len(df)}** 行。")

if df.empty:
    st.warning("当前筛选条件下没有记录，请放宽条件。")
    st.stop()

c1, c2, c3, c4 = st.columns(4)
c1.metric("记录数", f"{len(df):,}")
c2.metric("总金额", f"{df['金额'].sum():,.2f}")
c3.metric("平均金额", f"{df['金额'].mean():,.2f}")
c4.metric("类别数", f"{df['类别'].nunique()}")

st.subheader("各类别金额汇总")
summary = (
    df.groupby("类别", as_index=False)["金额"]
    .agg(金额="sum", 笔数="count")
    .sort_values("金额", ascending=False)
    .head(top_n)
)
left, right = st.columns([3, 2])
with left:
    st.bar_chart(summary.set_index("类别")["金额"], horizontal=True)
with right:
    st.dataframe(summary, hide_index=True, width="stretch")

st.subheader("月度金额趋势")
monthly = df.set_index("日期")["金额"].resample("MS").sum()
st.line_chart(monthly)

st.subheader("明细数据")
st.dataframe(df.sort_values("日期", ascending=False), hide_index=True, width="stretch")
st.download_button(
    "下载筛选结果 CSV",
    df.to_csv(index=False).encode("utf-8-sig"),
    file_name="filtered.csv",
    mime="text/csv",
)
