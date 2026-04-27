import streamlit as st
from datetime import datetime, timedelta
import json
import os
import pandas as pd

st.title("🧠 智能周期预测助手")

# ===== 数据加载 =====
if os.path.exists("data.json"):
    with open("data.json", "r") as f:
        data = json.load(f)
else:
    data = {}

# ===== 添加记录 =====
st.header("➕ 添加记录")
col1, col2 = st.columns(2)

with col1:
    event_name = st.text_input("事件名称（例如：剪指甲）")
with col2:
    date_input = st.date_input("选择日期")

if st.button("添加记录"):
    if not event_name or not date_input:
        st.warning("请输入完整信息")
    else:
        date = datetime.combine(date_input, datetime.min.time())

        if event_name not in data:
            data[event_name] = []

        data[event_name].append(date.strftime("%Y-%m-%d"))

        with open("data.json", "w") as f:
            json.dump(data, f)

        st.success("✅ 记录成功")

# ===== 一键记录今天 =====
st.markdown("---")
st.subheader("⚡ 一键记录今天")

quick_event = st.selectbox("选择要记录的事件", ["（新建事件）"] + list(data.keys()))
new_event_name = ""

if quick_event == "（新建事件）":
    new_event_name = st.text_input("输入新事件名称")

if st.button("今天做了"):
    if quick_event == "（新建事件）":
        if not new_event_name:
            st.warning("请输入新事件名称")
            st.stop()
        event_to_use = new_event_name
    else:
        event_to_use = quick_event

    today_str = datetime.today().strftime("%Y-%m-%d")

    if event_to_use not in data:
        data[event_to_use] = []

    data[event_to_use].append(today_str)

    with open("data.json", "w") as f:
        json.dump(data, f)

    st.success(f"✅ 已记录：{event_to_use}（{today_str}）")

# ===== 查看分析 =====
st.markdown("---")
st.header("📊 查看分析")

if len(data) == 0:
    st.info("还没有数据，请先添加")
else:
    selected_event = st.selectbox("选择事件", list(data.keys()))

    dates_str = data[selected_event]
    dates = [datetime.strptime(d, "%Y-%m-%d") for d in dates_str]

    if len(dates) < 2:
        st.warning("至少需要2条记录")
    else:
        intervals = []
        for i in range(len(dates) - 1):
            diff = (dates[i+1] - dates[i]).days
            intervals.append(diff)

        recent_intervals = intervals[-3:]
        avg_interval = sum(recent_intervals) / len(recent_intervals)

        trend = "稳定"
        if len(recent_intervals) >= 2:
            if recent_intervals[-1] > recent_intervals[0]:
                trend = "变长 📈"
            elif recent_intervals[-1] < recent_intervals[0]:
                trend = "变短 📉"

        next_date = dates[-1] + timedelta(days=avg_interval)

        reminder_days = 1 if avg_interval <= 7 else 2
        reminder_date = next_date - timedelta(days=reminder_days)

        today = datetime.today()
        days_since_last = (today - dates[-1]).days

        if days_since_last > avg_interval:
            status = "⚠️ 已超过正常周期！"
        else:
            status = "✅ 正常范围内"

        st.markdown("### 📌 " + selected_event)

        c1, c2 = st.columns(2)

        with c1:
            st.metric("平均周期", f"{avg_interval:.0f} 天")
            st.metric("周期趋势", trend)

        with c2:
            st.metric("下一次时间", next_date.strftime('%Y-%m-%d'))
            st.metric("提醒时间", reminder_date.strftime('%Y-%m-%d'))

        st.markdown(f"### 当前状态：{status}")

        # ===== 可视化 =====
        st.markdown("### 📈 周期变化趋势图")

        df = pd.DataFrame({
            "日期": dates[1:],
            "间隔天数": intervals
        })

        df.set_index("日期", inplace=True)

        st.line_chart(df)

        # ===== 删除记录 =====
        st.markdown("### 🗑 删除记录")

        delete_date = st.selectbox("选择要删除的日期", dates_str)

        if st.button("删除这条记录"):
            data[selected_event].remove(delete_date)

            with open("data.json", "w") as f:
                json.dump(data, f)

            st.success(f"已删除：{delete_date}")
            st.experimental_rerun()

        # ===== 删除整个事件（带确认） =====
        st.markdown("### ❌ 删除整个事件")

        confirm = st.checkbox("确认删除该事件（不可恢复）")

        if st.button("删除当前事件"):
            if not confirm:
                st.warning("请先勾选确认删除")
                st.stop()

            del data[selected_event]

            with open("data.json", "w") as f:
                json.dump(data, f)

            st.success(f"已删除事件：{selected_event}")
            st.experimental_rerun()

        # ===== 首页今日推荐（全局） =====
        st.markdown("---")
        st.header("📌 今日推荐")

        global_suggestions = []

        for event, date_list in data.items():
            dts = [datetime.strptime(d, "%Y-%m-%d") for d in date_list]
            if len(dts) < 2:
                continue

            intervals_tmp = [(dts[i+1] - dts[i]).days for i in range(len(dts)-1)]
            avg_tmp = sum(intervals_tmp[-3:]) / len(intervals_tmp[-3:])

            days_passed = (datetime.today() - dts[-1]).days

            if days_passed > avg_tmp:
                global_suggestions.append(f"🔴 {event}（已超 {int(days_passed-avg_tmp)} 天）")
            elif avg_tmp - days_passed <= 1:
                global_suggestions.append(f"🟡 {event}（即将到期）")

        if global_suggestions:
            for s in global_suggestions:
                st.write(s)
        else:
            st.write("暂无需要处理的事项 ✅")

        # ===== 智能建议 =====
        st.markdown("### 🤖 今日建议")

        suggestions = []

        for event, date_list in data.items():
            dts = [datetime.strptime(d, "%Y-%m-%d") for d in date_list]
            if len(dts) < 2:
                continue

            intervals_tmp = [(dts[i+1] - dts[i]).days for i in range(len(dts)-1)]
            avg_tmp = sum(intervals_tmp[-3:]) / len(intervals_tmp[-3:])

            days_passed = (datetime.today() - dts[-1]).days

            if days_passed > avg_tmp:
                suggestions.append(f"🔴 {event}（已超 {int(days_passed-avg_tmp)} 天）")
            elif avg_tmp - days_passed <= 1:
                suggestions.append(f"🟡 {event}（即将到期）")

        if suggestions:
            for s in suggestions:
                st.write(s)
        else:
            st.write("暂无需要处理的事项 ✅")