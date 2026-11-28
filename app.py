import streamlit as st
import pandas as pd

st.set_page_config(page_title="Курсы Актау - 10 банков", layout="wide")
st.title("💱 Курсы валют в Актау — 10 банков")

# --- ВОТ ТУТ КНОПКА ОБНОВЛЕНИЯ СВЕРХУ ---
if st.button("🔄 Обновить курсы", use_container_width=True):
    st.cache_data.clear()
    st.rerun()

st.caption("Нажми кнопку, если только что поменял цифры в таблице")

SHEET_URL = "https://docs.google.com/spreadsheets/d/e/2PACX-1vT6g6lFu5Y0k4WoMayPqkJFH-PkBOqcnoXG6WzHomB9KJeavFQALqZsMNcRKKQBzjuCdGcPdLZR0eN_/pub?gid=0&single=true&output=csv"

@st.cache_data(ttl=300)
def load_rates():
    return pd.read_csv(SHEET_URL)

try:
    df = load_rates()
    df = df.dropna(subset=["Банки"])
    df = df[df["Банки"].astype(str).str.strip() != ""]
    for col in ["USD_buy","USD_sell","EUR_buy","EUR_sell","RUB_buy","RUB_sell"]:
        df[col] = pd.to_numeric(df[col], errors="coerce")
except:
    st.error("Не могу прочитать таблицу.")
    st.stop()

warnings = []
for _, row in df.iterrows():
    bank = row["Банки"]
    for cur in ["USD", "EUR", "RUB"]:
        buy = row[f"{cur}_buy"]
        sell = row[f"{cur}_sell"]
        if pd.notna(buy) and pd.notna(sell) and buy > sell:
            warnings.append(f"⚠️ {bank} {cur}: покупка {buy} больше продажи {sell} — опечатка!")
        if cur == "USD" and pd.notna(buy) and (buy < 300 or buy > 650):
            warnings.append(f"⚠️ {bank} USD: {buy} — похоже на лишний ноль!")
        if cur == "RUB" and pd.notna(buy) and (buy < 3 or buy > 8):
            warnings.append(f"⚠️ {bank} RUB: {buy} — проверь!")

if warnings:
    st.warning("Нашли подозрительные цифры:")
    for w in warnings:
        st.write(w)
else:
    st.success("✅ Проверка пройдена — опечаток не найдено")

# --- ВОТ ТУТ ЯРКИЙ ЗЕЛЁНЫЙ ---
def highlight_best(s):
    numeric = pd.to_numeric(s, errors="coerce")
    valid = numeric.dropna()
    if len(valid) == 0:
        return [""] * len(s)
    is_buy = "_buy" in s.name
    best = valid.max() if is_buy else valid.min()
    # Яркий зеленый + белый жирный текст - видно даже на солнце
    return ["background-color: #00A651; color: #FFFFFF; font-weight: bold; font-size: 16px" if v == best else "" for v in numeric]

df_display = df.copy()
for col in ["USD_buy","USD_sell","EUR_buy","EUR_sell","RUB_buy","RUB_sell"]:
    df_display[col] = df_display[col].map(lambda x: f"{x:.2f}" if pd.notna(x) else "—")

styled = df_display.style.apply(highlight_best, subset=["USD_buy","EUR_buy","RUB_buy"])
styled = styled.apply(highlight_best, subset=["USD_sell","EUR_sell","RUB_sell"])

st.dataframe(styled, use_container_width=True, hide_index=True)

st.caption("Зелёным — лучший курс. Покупка: чем выше, тем лучше. Продажа: чем ниже, тем лучше.")
st.markdown("### 📍 Отделения рядом")
st.markdown("[🔍 Найти ближайшее отделение в 2ГИС](https://2gis.kz/aktau/search/Банки)")
