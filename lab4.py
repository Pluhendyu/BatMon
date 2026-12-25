"""BatMon, ЛР 4. Локальная демонстрация PostgreSQL и pgcrypto."""
from getpass import getpass
import json

import psycopg
from signal_model import generate_signal
from processing import simulate_adc, process_signal


def prepare(db):
    db.execute("CREATE EXTENSION IF NOT EXISTS pgcrypto")
    db.execute("""
        CREATE TABLE IF NOT EXISTS sensors (
            id integer GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
            name text UNIQUE NOT NULL
        )
    """)
    db.execute("""
        CREATE TABLE IF NOT EXISTS sessions (
            id bigint GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
            sensor_id integer NOT NULL REFERENCES sensors(id),
            created_at timestamptz NOT NULL DEFAULT now(),
            frequency_hz integer NOT NULL CHECK (frequency_hz > 0),
            adc_bits integer NOT NULL CHECK (adc_bits > 0)
        )
    """)
    db.execute("""
        CREATE TABLE IF NOT EXISTS measurements (
            session_id bigint NOT NULL REFERENCES sessions(id),
            time_ms integer NOT NULL CHECK (time_ms >= 0),
            payload bytea NOT NULL,
            PRIMARY KEY (session_id, time_ms)
        )
    """)


def model_rows(fs, bits):
    t, u = generate_signal()
    times, sampled, codes, quantized = simulate_adc(t, u, fs=fs, bits=bits)
    filtered, _ = process_signal(quantized, alpha=0.15)
    rows = []
    for sec, raw, code, adc, ema in zip(times, sampled, codes, quantized,
                                        filtered, strict=True):
        data = dict(raw_v=float(raw), code=int(code), adc_v=float(adc),
                    ema_v=float(ema))
        rows.append((round(float(sec) * 1000), json.dumps(data, allow_nan=False)))
    return rows


def save_and_check(db, key):
    fs, bits = 20, 10
    rows = model_rows(fs, bits)
    if len(rows) != 400:
        raise ValueError("Для модели ЛР 3 ожидается 400 измерений")
    sensor_id = db.execute("""
        INSERT INTO sensors(name) VALUES ('BatMon simulation')
        ON CONFLICT (name) DO UPDATE SET name = EXCLUDED.name RETURNING id
    """).fetchone()[0]
    sid = db.execute("""
        INSERT INTO sessions(sensor_id, frequency_hz, adc_bits)
        VALUES (%s, %s, %s) RETURNING id
    """, (sensor_id, fs, bits)).fetchone()[0]
    with db.cursor() as cur:
        cur.executemany("""
            INSERT INTO measurements(session_id, time_ms, payload)
            VALUES (%s, %s, pgp_sym_encrypt(%s, %s, 'cipher-algo=aes256'))
        """, ((sid, ms, data, key) for ms, data in rows))
    restored = db.execute("""
        SELECT time_ms, pgp_sym_decrypt(payload, %s)
        FROM measurements WHERE session_id = %s ORDER BY time_ms
    """, (key, sid)).fetchall()
    if restored != rows:
        raise RuntimeError("Данные не совпали. Запись отменена.")
    return sid, len(restored), restored[0]


def main():
    password = getpass("Пароль PostgreSQL для postgres: ")
    key = getpass("Отдельная секретная фраза для измерений: ")
    if len(key) < 16 or key == password:
        raise SystemExit("Выбери отдельную фразу длиной от 16 символов.")
    if getpass("Повтори секретную фразу: ") != key:
        raise SystemExit("Фразы не совпадают.")
    config = dict(host="127.0.0.1", port=5432, user="postgres",
                  password=password, connect_timeout=5)
    with psycopg.connect(dbname="postgres", autocommit=True, **config) as db:
        if not db.execute("SELECT 1 FROM pg_database WHERE datname='batmon'").fetchone():
            db.execute("CREATE DATABASE batmon")
    with psycopg.connect(dbname="batmon", **config) as db:
        prepare(db)
        sid, count, first = save_and_check(db, key)
    print(f"База batmon | Сеанс {sid} | Измерений {count}")
    print("Проверка расшифровки: OK")
    print("Первое измерение (мс, данные):", first)


if __name__ == "__main__":
    main()
