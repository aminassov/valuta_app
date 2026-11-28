import streamlit as st
import pandas as pd

st.set_page_config(page_title="Курсы Актау - 10 банков", layout="wide")
st.title("💱 Курсы валют в Актау — 10 банков")

# ТВОЯ ССЫЛКА - уже вставлена
SHEET_URL = "https://docs.google.com/spreadsheets/d/e/2PACX-1vT6g6lFu5Y0k4WoMayPqkJFH-PkBOqcnoXG6WzHomB9KJeavFQALqZsMNcRKKQBzjuCdGcPdLZR0eN_/pub?gid=0&single=true&output=csv"

@st.cache_data(ttl=300)
def load_rates():
    df = pd.read_csv(SHEET_URL)
    return df

try:
    df = load_rates()
    df = df.dropna(subset=["Банки"])
    df = df[df["Банки"].str.strip() != ""]
    # Вот эта строчка убирает None
    df = df.fillna("—")
except Exception as e:
    st.error("Не могу прочитать таблицу.")
    st.stop()

# --- ПРОВЕРКА НА ЧЕЛОВЕЧЕСКИЙ ФАКТОР ---
warnings = []
for _, row in df.iterrows():
    bank = row["Банки"]
    for cur in ["USD", "EUR", "RUB"]:
        buy = row.get(f"{cur}_buy")
        sell = row.get(f"{cur}_sell")
        if pd.notna(buy) and pd.notna(sell) and buy != 0 and sell != 0:
            if buy > sell:
                warnings.append(f"⚠️ {bank} {cur}: покупка {buy} больше продажи {sell} — опечатка!")
        if cur == "USD" and pd.notna(buy) and buy != 0 and (buy < 300 or buy > 650):
            warnings.append(f"⚠️ {bank} USD: {buy} — похоже на лишний ноль!")
        if cur == "RUB" and pd.notna(buy) and buy != 0 and (buy < 3 or buy > 8):
            warnings.append(f"⚠️ {bank} RUB: {buy} — проверь, обычно 4-6")

if warnings:
    st.warning("Нашли подозрительные цифры:")
    for w in warnings:
        st.write(w)
else:
    st.success("✅ Проверка пройдена — опечаток не найдено")

# --- ПОДСВЕТКА ЛУЧШЕГО ---
def highlight_best(s):
    is_buy = "_buy" in s.name
    valid = s.dropna()
    valid = valid[valid != 0]
    if len(valid) == 0:
        return [""] * len(s)
    best = valid.max() if is_buy else valid.min()
    return ["background-color: #d4edda; font-weight: bold" if v == best else "" for v in s]

st.dataframe(
    df.style.apply(highlight_best, subset=["USD_buy","EUR_buy","RUB_buy"])
              .apply(highlight_best, subset=["USD_sell","EUR_sell","RUB_sell"]),
    use_container_width=True,
    hide_index=True
)

st.caption("Зелёным — лучший курс. Покупка: чем выше, тем лучше. Продажа: чем ниже, тем лучше. Обновление каждые 5 минут.")
st.markdown("[🔍 Найти ближайшее отделение в 2ГИС](https://2gis.kz/aktau/search/Банки)")
