import streamlit as st
import pandas as pd
import plotly.express as px
from datetime import datetime
import locale
import math

# ==========================================
# KONFIGURASI APLIKASI
# ==========================================

st.set_page_config(
    page_title="Rotary Dryer Calculator DMB",
    layout="wide"
)

# Format tanggal Indonesia
try:
    locale.setlocale(locale.LC_TIME, 'id_ID.UTF-8')
except locale.Error:
    try:
        locale.setlocale(locale.LC_TIME, 'Indonesian')
    except locale.Error:
        pass


# ==========================================
# FUNGSI PERHITUNGAN KAPASITAS DRYER
# ==========================================

def calculate_dryer_capacity(
    weight_dry,
    mc_in,
    mc_out,
    fill_time,
    height,
    reference_height
):

    # Validasi input
    if weight_dry <= 0:
        raise ValueError("Berat netto harus lebih dari 0 kg.")

    if fill_time <= 0:
        raise ValueError("Waktu pengisian harus lebih dari 0 detik.")

    if height <= 0 or height > 3:
        raise ValueError("Ketinggian pengukuran harus 0-3 meter.")

    if reference_height <= 0:
        raise ValueError("Ketinggian referensi harus lebih dari 0.")

    if mc_in >= 1 or mc_out >= 1:
        raise ValueError("MC harus kurang dari 100%.")

    if mc_in <= mc_out:
        raise ValueError("MC Input harus lebih tinggi dari MC Output.")

    # 1. Faktor koreksi ketinggian
    height_factor = math.sqrt(height / reference_height)

    # 2. Waktu pengisian normalisasi
    corrected_time = fill_time * height_factor

    # 3. Berat serbuk kering
    dry_weight = weight_dry

    # 4. Konversi berat serbuk kering ke serbuk basah
    wet_equivalent = (
        dry_weight * (1 - mc_out) / (1 - mc_in)
    )

    # 5. Jumlah pengisian per jam
    boxes_per_hour = 3600 / corrected_time

    # 6. Kapasitas serbuk kering
    capacity_kg_hour = boxes_per_hour * dry_weight

    capacity_ton_hour = capacity_kg_hour / 1000

    # 7. Perkiraan kapasitas ekuivalen serbuk basah
    wet_capacity_kg_hour = boxes_per_hour * wet_equivalent

    debug_data = {
        "Berat Netto Serbuk Kering (kg)": dry_weight,
        "MC Input (%)": mc_in * 100,
        "MC Output (%)": mc_out * 100,
        "Ketinggian Pengukuran (m)": height,
        "Ketinggian Referensi (m)": reference_height,
        "Faktor Koreksi Ketinggian": height_factor,
        "Waktu Pengisian Aktual (detik)": fill_time,
        "Waktu Pengisian Normalisasi (detik)": corrected_time,
        "Pengisian per Jam": boxes_per_hour,
        "Berat Ekuivalen Serbuk Basah (kg)": wet_equivalent,
        "Kapasitas Serbuk Kering (kg/jam)": capacity_kg_hour,
        "Kapasitas Serbuk Kering (ton/jam)": capacity_ton_hour,
        "Kapasitas Ekuivalen Serbuk Basah (kg/jam)": wet_capacity_kg_hour
    }

    return capacity_ton_hour, capacity_kg_hour, debug_data


# ==========================================
# TABS APLIKASI
# ==========================================

tab1, tab2, tab3 = st.tabs([
    "ℹ️ Instruksi Pemakaian",
    "📊 Kalkulator TERA",
    "📢 Laporan Hasil Pengeringan"
])


# ==========================================
# TAB 1: INSTRUKSI
# ==========================================

with tab1:

    st.title("ℹ️ Instruksi Penggunaan")

    st.markdown("""
    ### Langkah Penggunaan Kalkulator TERA

    1. Masukkan berat netto serbuk kering.
    2. Masukkan MC Input dan MC Output.
    3. Masukkan waktu pengisian kotak hingga penuh.
    4. Masukkan ketinggian posisi pengukuran.
    5. Masukkan ketinggian referensi yang ditetapkan.
    6. Klik tombol Hitung Kapasitas.

    ### Dasar Perhitungan

    - Berat netto serbuk kering menjadi dasar kapasitas.
    - Ketinggian referensi menjadi titik normalisasi.
    - Waktu pengisian dikoreksi menggunakan faktor ketinggian.
    - Hasil kapasitas ditampilkan dalam kg/jam dan ton/jam.

    **Catatan:** Faktor ketinggian merupakan model pendekatan
    yang perlu divalidasi melalui pengujian lapangan.
    """)


# ==========================================
# TAB 2: KALKULATOR TERA
# ==========================================

with tab2:

    st.title("📌 Kalkulator Kapasitas Rotary Dryer")
    st.caption("DMB - TERA Capacity Measurement")

    col1, col2 = st.columns(2)

    with col1:

        weight_dry = st.number_input(
            "⚖️ Berat Netto Serbuk Kering (kg)",
            min_value=0.1,
            value=11.0,
            step=0.1
        )

        mc_in = st.number_input(
            "💧 Moisture Content Input (%)",
            min_value=0.0,
            max_value=99.9,
            value=55.0,
            step=0.1
        )

        height = st.number_input(
            "📏 Ketinggian Pengukuran (meter)",
            min_value=0.01,
            max_value=3.0,
            value=1.0,
            step=0.1
        )

    with col2:

        mc_out = st.number_input(
            "🔥 Moisture Content Output (%)",
            min_value=0.0,
            max_value=99.9,
            value=15.0,
            step=0.1
        )

        fill_time = st.number_input(
            "⏳ Waktu Pengisian Kotak (detik)",
            min_value=0.1,
            value=14.0,
            step=0.1
        )

        reference_height = st.number_input(
            "📐 Ketinggian Referensi (meter)",
            min_value=0.01,
            max_value=3.0,
            value=1.0,
            step=0.1
        )

    st.info(
        "Berat netto adalah berat serbuk kering saja, "
        "tanpa berat kotak."
    )

    if st.button("🔍 HITUNG KAPASITAS", type="primary"):

        try:

            capacity_ton, capacity_kg, debug_data = (
                calculate_dryer_capacity(
                    weight_dry,
                    mc_in / 100,
                    mc_out / 100,
                    fill_time,
                    height,
                    reference_height
                )
            )

            st.success(
                f"✅ Kapasitas Dryer: {capacity_ton:.2f} ton/jam"
            )

            # Hasil utama
            col1, col2, col3 = st.columns(3)

            col1.metric(
                "Kapasitas Serbuk Kering",
                f"{capacity_kg:,.2f} kg/jam"
            )

            col2.metric(
                "Kapasitas Ton/Jam",
                f"{capacity_ton:.2f} ton/jam"
            )

            col3.metric(
                "Waktu Normalisasi",
                f"{debug_data['Waktu Pengisian Normalisasi (detik)']:.2f} detik"
            )

            st.subheader("📋 Detail Perhitungan")

            debug_df = pd.DataFrame(
                debug_data.items(),
                columns=["Parameter", "Nilai"]
            )

            st.dataframe(
                debug_df,
                use_container_width=True,
                hide_index=True
            )

            # Grafik MC
            data = pd.DataFrame({
                "Parameter": ["MC Input", "MC Output"],
                "Moisture Content": [mc_in, mc_out]
            })

            fig = px.bar(
                data,
                x="Parameter",
                y="Moisture Content",
                text="Moisture Content",
                title="📊 Perbandingan Moisture Content"
            )

            st.plotly_chart(
                fig,
                use_container_width=True
            )

            # Simpan hasil untuk laporan
            st.session_state["tera_result"] = {
                "weight_dry": weight_dry,
                "mc_in": mc_in,
                "mc_out": mc_out,
                "height": height,
                "reference_height": reference_height,
                "fill_time": fill_time,
                "capacity_kg": capacity_kg,
                "capacity_ton": capacity_ton,
                "debug_data": debug_data
            }

        except ValueError as e:

            st.error(str(e))


# ==========================================
# TAB 3: LAPORAN HASIL PENGERINGAN
# ==========================================

with tab3:

    st.title("📢 Laporan Hasil Pengeringan")

    col1, col2 = st.columns(2)

    with col1:

        tanggal = st.date_input(
            "📅 Tanggal Laporan",
            datetime.now()
        )

        shift = st.selectbox(
            "🕒 Pilih Shift",
            ["Shift 1 - Pagi", "Shift 2 - Malam"]
        )

        start_time = st.time_input(
            "⏰ Waktu Mulai",
            value=datetime.strptime(
                "08:00", "%H:%M"
            ).time()
        )

        end_time = st.time_input(
            "⏰ Waktu Selesai",
            value=datetime.strptime(
                "12:00", "%H:%M"
            ).time()
        )

    with col2:

        density = st.number_input(
            "🧪 Density Serbuk (kg/m³)",
            min_value=0.1,
            value=89.0,
            step=0.1
        )

        selected_tera = st.selectbox(
            "📌 Pilih Hasil TERA",
            ["TERA 1", "TERA 2", "TERA 3", "TERA 4", "TERA 5"]
        )

        one_hour_production = st.number_input(
            f"📊 Produksi per Jam {selected_tera} (kg)",
            min_value=0.0,
            step=1.0
        )

        total_production = st.number_input(
            "📌 Total Produksi Operasional (kg)",
            min_value=0.0,
            step=1.0
        )

        total_hours = st.number_input(
            "⏳ Total Jam Operasional",
            min_value=0.1,
            step=0.5,
            value=1.0
        )

    # Durasi operasi, termasuk melewati tengah malam
    start_dt = datetime.combine(
        tanggal, start_time
    )

    end_dt = datetime.combine(
        tanggal, end_time
    )

    if end_dt < start_dt:
        from datetime import timedelta
        end_dt += timedelta(days=1)

    duration_hours = (
        end_dt - start_dt
    ).total_seconds() / 3600

    avg_production = (
        total_production / total_hours
        if total_hours > 0 else 0
    )

    if st.button("📄 GENERATE LAPORAN"):

        tera = st.session_state.get("tera_result")

        if tera is None:

            st.warning(
                "Silakan hitung kapasitas TERA terlebih dahulu "
                "pada Tab Kalkulator."
            )

        else:

            formatted_date = tanggal.strftime(
                "%A, %d %B %Y"
            ).capitalize()

            st.markdown(f"""
            ### 📅 {formatted_date} ({shift})

            **1. HASIL PENGUKURAN TERA**

            - Jenis pengukuran: {selected_tera}
            - Berat netto serbuk kering: {tera['weight_dry']:.2f} kg
            - Waktu pengisian aktual: {tera['fill_time']:.2f} detik
            - Ketinggian pengukuran: {tera['height']:.2f} meter
            - Ketinggian referensi: {tera['reference_height']:.2f} meter
            - Faktor koreksi ketinggian: {tera['debug_data']['Faktor Koreksi Ketinggian']:.3f}
            - Waktu pengisian normalisasi: {tera['debug_data']['Waktu Pengisian Normalisasi (detik)']:.2f} detik

            **2. HASIL KAPASITAS ROTARY DRYER**

            - Kapasitas TERA: {tera['capacity_kg']:,.2f} kg/jam
            - Kapasitas TERA: {tera['capacity_ton']:.2f} ton/jam
            - Produksi per jam input laporan: {one_hour_production:,.2f} kg
            - Total produksi aktual: {total_production:,.2f} kg
            - Rata-rata produksi aktual: {avg_production:,.2f} kg/jam

            **3. PARAMETER BAHAN**

            - Density serbuk: {density:.2f} kg/m³
            - MC Input: {tera['mc_in']:.2f}%
            - MC Output: {tera['mc_out']:.2f}%

            **4. WAKTU OPERASIONAL**

            - Waktu mulai: {start_time.strftime('%H:%M')}
            - Waktu selesai: {end_time.strftime('%H:%M')}
            - Durasi berdasarkan jam: {duration_hours:.2f} jam
            """)

            st.caption(
                "Laporan menggunakan hasil TERA terakhir yang "
                "dihitung pada Tab Kalkulator."
            )
