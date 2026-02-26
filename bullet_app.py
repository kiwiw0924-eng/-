import streamlit as st
import pandas as pd
import sqlite3
from datetime import datetime
import matplotlib.pyplot as plt

# --- 1. 資料庫初始化 ---
def init_db():
    conn = sqlite3.connect('market_data.db')
    c = conn.cursor()
    c.execute('''CREATE TABLE IF NOT EXISTS bullet_prices
                 (date TEXT, bullet_type TEXT, price INTEGER)''')
    conn.commit()
    conn.close()

def add_data(date, bullet_type, price):
    conn = sqlite3.connect('market_data.db')
    c = conn.cursor()
    c.execute("INSERT INTO bullet_prices (date, bullet_type, price) VALUES (?, ?, ?)", (date, bullet_type, price))
    conn.commit()
    conn.close()

def load_data():
    conn = sqlite3.connect('market_data.db')
    df = pd.read_sql_query("SELECT * FROM bullet_prices", conn)
    conn.close()
    return df

# 初始化資料庫
init_db()

# --- 2. 網頁介面設計 ---
st.set_page_config(page_title="三角洲子彈行情追蹤器", layout="wide")
st.title("🏹 三角洲行動：子彈交易所價格追蹤")

# 側邊欄：輸入當天價格
st.sidebar.header("📝 每日價格回報")
bullet_options = ["5.45mm 7N24 (五級)", "5.45mm 7N39 (六級)", "6.8mm 戰術彈", "7.62mm 專用彈"]
selected_bullet = st.sidebar.selectbox("選擇子彈類型", bullet_options)
input_price = st.sidebar.number_input("今日單發價格 (哈夫幣)", min_value=0, value=1000)
report_date = st.sidebar.date_input("報告日期", datetime.now())

if st.sidebar.button("提交數據"):
    add_data(report_date.strftime("%Y-%m-%d"), selected_bullet, input_price)
    st.sidebar.success(f"已記錄 {selected_bullet} 的價格！")

# --- 3. 數據分析與展示 ---
df = load_data()

if not df.empty:
    # 過濾當前選擇的子彈
    bullet_df = df[df['bullet_type'] == selected_bullet].sort_values(by='date')
    
    # 計算平均價格
    avg_price = bullet_df['price'].mean()
    current_price = bullet_df.iloc[-1]['price'] if not bullet_df.empty else 0
    
    # 顯示指標
    col1, col2, col3 = st.columns(3)
    col1.metric("歷史平均價格", f"{int(avg_price)} 幣")
    col2.metric("最後紀錄價格", f"{current_price} 幣")
    
    # --- 4. 推薦販賣時機邏輯 ---
    with col3:
        st.subheader("💡 販賣建議")
        if current_price > avg_price * 1.1:
            st.success("💰 高於平均 10%！建議立即出貨。")
        elif current_price < avg_price * 0.9:
            st.warning("📉 低於平均 10%！建議囤貨，等待回升。")
        else:
            st.info("➖ 價格平穩，建議按需買賣。")

    # --- 5. 繪製趨勢圖 ---
    st.divider()
    st.subheader(f"📈 {selected_bullet} 價格趨勢圖")
    if len(bullet_df) > 1:
        fig, ax = plt.subplots(figsize=(10, 4))
        ax.plot(bullet_df['date'], bullet_df['price'], marker='o', linestyle='-', color='#00FFAA')
        ax.axhline(avg_price, color='red', linestyle='--', label='平均線')
        plt.xticks(rotation=45)
        plt.legend()
        st.pyplot(fig)
    else:
        st.info("數據量不足，請持續記錄幾天以生成趨勢圖。")

    # 顯示原始數據表
    with st.expander("查看所有原始紀錄"):
        st.write(df)
else:
    st.warning("目前資料庫尚無數據，請從左側輸入第一筆資料。")