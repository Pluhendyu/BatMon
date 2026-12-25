"""Локальное приложение BatMon. Запускать только на 127.0.0.1."""
from io import BytesIO

import numpy as np
import pandas as pd

from processing import process_signal, simulate_adc
from signal_model import generate_signal


from diagnostics import SCENARIOS, manual, trace_report


def demo(scenario=next(iter(SCENARIOS))):
    t, u = generate_signal()
    rest, low, running = SCENARIOS[scenario]
    if scenario != next(iter(SCENARIOS)):
        u[t < 5] += rest - 12.6
        u[(t >= 5) & (t < 6)] += low - 9.5
        after = t >= 6
        decay = np.exp(-(t[after] - 6) / 0.8)
        u[after] += (running - 14.2) * (1 - decay) + (low - 9.5) * decay
    time, raw, codes, adc = simulate_adc(t, u, fs=20, bits=10, v_ref=16.0)
    ema, _ = process_signal(adc, alpha=0.15)
    return pd.DataFrame(dict(time_s=time, voltage_v=raw, code=codes, adc_v=adc, ema_v=ema))


def parse_csv(content):
    if len(content) > 5_000_000:
        raise ValueError("Размер файла превышает 5 МБ.")
    header = content.split(b'\n', 1)[0]
    sep = ';' if b';' in header else ','
    frame = pd.read_csv(BytesIO(content), sep=sep, encoding='utf-8-sig',
                        dtype=str, usecols=['time_s', 'voltage_v'], nrows=50001)
    if not 2 <= len(frame) <= 50000:
        raise ValueError("Нужно от 2 до 50 000 измерений.")
    for col in ['time_s', 'voltage_v']:
        frame[col] = pd.to_numeric(frame[col].str.replace(',', '.', regex=False), errors='coerce')
    if not np.isfinite(frame.to_numpy(dtype=float)).all():
        raise ValueError("Есть пустые или нечисловые значения.")
    t = frame.time_s.to_numpy(dtype=float)
    if t[0] < 0 or np.any(np.diff(t) <= 0):
        raise ValueError("Время должно возрастать без повторов и начинаться с нуля или позже.")
    frame['ema_v'], _ = process_signal(frame.voltage_v.to_numpy(dtype=float), alpha=0.15)
    return frame


def read_db(st):
    import database
    import psycopg
    st.caption("Локальная база batmon · Только чтение")
    with st.form("archive", clear_on_submit=True):
        sid = st.number_input("Номер сеанса", min_value=1, value=1, step=1)
        password = st.text_input("Пароль postgres", type="password")
        key = st.text_input("Секретная фраза сеанса", type="password")
        submitted = st.form_submit_button("Открыть сеанс")
    if submitted:
        st.session_state.pop("record", None)
        try:
            with database.connect(password) as db:
                points = database.load_session(db, int(sid), key)
            st.session_state.record = (sid, pd.DataFrame([
                dict(time_s=p.time_ms / 1000, voltage_v=p.raw_v, code=p.code,
                     adc_v=p.adc_v, ema_v=p.ema_v) for p in points]))
        except (psycopg.Error, ValueError):
            st.error("Проверь подключение, номер сеанса, пароль и секретную фразу.")
    if "record" not in st.session_state:
        st.stop()
    sid, frame = st.session_state.record
    st.write(f"Открыт сеанс № {sid}")
    if st.button("Закрыть сеанс"):
        del st.session_state.record
        st.rerun()
    return frame


def main():
    import streamlit as st
    import plotly.graph_objects as go
    st.set_page_config(page_title="BatMon · Напряжение АКБ", layout="wide")
    st.sidebar.title("BatMon")
    mode = st.sidebar.radio("Источник данных", ["Модель АКБ", "Файл CSV", "PostgreSQL", "Ручной ввод"])
    if mode != "PostgreSQL":
        st.session_state.pop("record", None)
    st.title("Напряжение аккумулятора")
    if mode == "Ручной ввод":
        manual(st)
        return
    if mode == "Модель АКБ":
        scenario = st.sidebar.selectbox("Сценарий", list(SCENARIOS))
        st.subheader(scenario)
        st.caption("Моделирование запуска двигателя · 20 Гц · АЦП 10 бит · EMA 0,15")
        frame = demo(scenario)
    elif mode == "Файл CSV":
        st.caption("Столбцы time_s и voltage_v · секунды и вольты · UTF-8 · до 5 МБ · EMA по входным данным")
        upload = st.file_uploader("Запись напряжения", type=["csv"])
        if upload is None:
            st.stop()
        try:
            frame = parse_csv(upload.getvalue())
        except (ValueError, UnicodeError, pd.errors.ParserError) as err:
            st.error(f"Проверь формат CSV. {err}")
            st.stop()
    else:
        frame = read_db(st)

    idx = frame.voltage_v.idxmin()
    items = [("Измерений", str(len(frame))), ("Минимум на входе", f"{frame.voltage_v.min():.4f} В"),
             ("Время минимума", f"{frame.time_s.loc[idx]:.3f} с")]
    if "adc_v" in frame:
        items.append(("Минимум АЦП", f"{frame.adc_v.min():.3f} В"))
    items.append(("Минимум EMA", f"{frame.ema_v.min():.3f} В"))
    for col, (name, value) in zip(st.columns(len(items)), items):
        col.metric(name, value)

    fig = go.Figure()
    for col, name, color in [('voltage_v', 'Вход', '#508ac2'), ('adc_v', 'АЦП', '#079974'),
                             ('ema_v', 'EMA', '#e88926')]:
        if col in frame:
            fig.add_scatter(x=frame.time_s.to_list(), y=frame[col].to_list(), name=name,
                            mode="lines", line=dict(color=color, width=3 if col=='ema_v' else 1.5,
                            shape='hv' if col=='adc_v' else 'linear'))
    fig.update_layout(xaxis_title="Время, с", yaxis_title="Напряжение, В",
                      hovermode="x unified", legend_orientation="h",
                      margin=dict(l=25, r=20, t=15, b=20), height=440)
    st.plotly_chart(fig, width='stretch')
    st.caption("Минимум на входе рассчитан по доступным отсчётам. EMA сглаживает резкие изменения.")
    trace_report(st, frame, mode)
    with st.expander("Таблица измерений"):
        st.dataframe(frame, hide_index=True)
    if mode != "PostgreSQL":
        st.download_button("Скачать CSV", frame.to_csv(index=False).encode("utf-8-sig"),
                           "batmon.csv", "text/csv")


if __name__ == "__main__":
    main()
