# -*- coding: utf-8 -*-
from datetime import datetime, timedelta
import json
import os

# 存储所有事件
events = {}

# 加载数据
if os.path.exists("data.json"):
    with open("data.json", "r") as f:
        raw_data = json.load(f)
        for name, date_list in raw_data.items():
            events[name] = [datetime.strptime(d, "%Y-%m-%d") for d in date_list]

while True:
    print("\n====== 事件记录系统 ======")
    print("1. 添加记录")
    print("2. 查看分析")
    print("3. 退出")

    choice = input("请选择操作：")

    # 添加记录
    if choice == "1":
        user_input = input("请输入事件和日期（例如：剪指甲 2026-04-01）：")
        try:
            parts = user_input.strip().split()
            name = parts[0]
            date_input = parts[1]
        except:
            print("❌ 输入格式错误，请用：事件名 空格 日期")
            continue
        try:
            date = datetime.strptime(date_input, "%Y-%m-%d")
        except:
            print("❌ 日期格式错误")
            continue

        if name not in events:
            events[name] = []

        events[name].append(date)
        events[name].sort()

        print("✅ 记录成功")

        # 保存数据
        with open("data.json", "w") as f:
            save_data = {k: [d.strftime("%Y-%m-%d") for d in v] for k, v in events.items()}
            json.dump(save_data, f)

    # 查看分析
    elif choice == "2":
        name = input("请输入要查看的事件名称：")

        if name not in events or len(events[name]) < 2:
            print("❌ 数据不足（至少需要2条记录）")
            continue

        dates = events[name]

        # 计算间隔
        intervals = []
        for i in range(len(dates) - 1):
            diff = (dates[i+1] - dates[i]).days
            intervals.append(diff)

        # 最近3次
        recent_intervals = intervals[-3:]

        avg_interval = sum(recent_intervals) / len(recent_intervals)

        # 趋势分析
        trend = "稳定"
        if len(recent_intervals) >= 2:
            if recent_intervals[-1] > recent_intervals[0]:
                trend = "变长 📈"
            elif recent_intervals[-1] < recent_intervals[0]:
                trend = "变短 📉"

        # 预测
        next_date = dates[-1] + timedelta(days=avg_interval)

        # 提醒
        if avg_interval <= 7:
            reminder_days = 1
        else:
            reminder_days = 2

        reminder_date = next_date - timedelta(days=reminder_days)

        # 状态判断
        today = datetime.today()
        days_since_last = (today - dates[-1]).days

        if days_since_last > avg_interval:
            status = "⚠️ 已超过正常周期！"
        else:
            status = "✅ 正常范围内"

        # 输出
        print(f"\n📌 事件：{name}")
        print(f"平均周期：{avg_interval:.0f} 天")
        print("下一次时间：", next_date.strftime("%Y-%m-%d"))
        print("提醒时间：", reminder_date.strftime("%Y-%m-%d"))
        print("周期趋势：", trend)
        print("当前状态：", status)

    elif choice == "3":
        # 退出前保存数据
        with open("data.json", "w") as f:
            save_data = {k: [d.strftime("%Y-%m-%d") for d in v] for k, v in events.items()}
            json.dump(save_data, f)
        print("👋 退出程序")
        break

    else:
        print("❌ 无效选择")