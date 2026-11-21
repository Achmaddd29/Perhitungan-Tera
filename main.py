
import streamlit as st
import pandas as pd
import plotly.express as px
from datetime import datetime
import locale

# ==========================================
# KONFIGURASI APLIKASI
# ==========================================

st.set_page_config(
    page_title="Rotary Dryer Calculator DMB",
    page_icon="🏭",
    layout="wide"
)

# Bahasa Indonesia
try:
    locale.setlocale(locale.LC_TIME, 'id_ID.UTF-8')
except locale.Error:
    try:
        locale.setlocale(locale.LC_TIME, 'Indonesian')
    except locale.Error:
        pass


# ==========================================
# FUNGSI PERHITUNGAN ROTARY DRYER
# ==========================================

def calculate_dryer_capacity(
    weight_gross,
    box_weight,
    mc_in,
    mc_out,
    fill_time
):

    # 1. Menghitung berat serbuk kering netto
    weight_dry = weight_gross - box_weight

    # 2. Menghitung berat serbuk basah
    weight_wet = weight_dry * (
        (1 - mc_out) / (1 - mc_in)
    )

    # 3. Menghitung jumlah kotak per jam
    boxes_per_hour = 3600 / fill_time

    # 4. Menghitung kapasitas serbuk kering
    capacity_kg_per_hour = (
        boxes_per_hour * weight_dry
    )

    # 5. Konversi kg ke ton
    capacity_ton_per_hour = (
        capacity_kg_per_hour / 1000
    )

    # 6. Menghitung kapasitas serbuk basah
    wet_capacity_kg_per_hour = (
        boxes_per_hour * weight_wet
    )

    debug_data = {
        "Berat Kotor Kotak + Serbuk (kg)": weight_gross,
        "Berat Kotak Kosong (kg)": box_weight,
        "Berat Serbuk Kering Netto (kg)": weight_dry,
        "Berat Serbuk Basah Estimasi (kg)": weight_wet,
        "MC Input (%)": mc_in * 100,
        "MC Output (%)": mc_out * 100,
        "Waktu Isi Kotak (detik)": fill_time,
        "Jumlah Kotak per Jam": boxes_per_hour,
        "Kapasitas Serbuk Kering (kg/jam)": capacity_kg_per_hour,
        "Kapasitas Serbuk Kering (ton/jam)": capacity_ton_per_hour,
        "Kapasitas Serbuk Basah (kg/jam)": wet_capacity_kg_per_hour
    }

    return (
        capacity_ton_per_hour,
        capacity_kg_per_hour,
        debug_data
    )


# ==========================================
# TAB APLIKASI
# ==========================================

tab1, tab2, tab3 = st.tabs([
    "ℹ️ Instruksi Pemakaian",
    "📊 Kalkulator",
    "📢 Laporan Hasil Pengeringan"
])


# ==========================================
# TAB 1: INSTRUKSI
# ==========================================

with tab1:

    st.title("🏭 Rotary Dryer Calculator DMB")

    st.markdown("""
    ### Instruksi Penggunaan

    **1. Pengukuran TERA**
    - Timbang kotak kosong.
    - Timbang kotak bersama serbuk kering.
    - Sistem akan menghitung berat netto secara otomatis.

    **2. Input Moisture Content**
    - Masukkan MC Input sebelum pengeringan.
    - Masukkan MC Output setelah pengeringan.

    **3. Waktu Pengisian**
    - Catat waktu yang dibutuhkan sampai kotak terisi penuh.
    - Masukkan waktu dalam satuan detik.

    **4. Hasil Perhitungan**
    - Berat serbuk kering netto.
    - Estimasi berat serbuk basah.
    - Jumlah kotak per jam.
    - Kapasitas serbuk kering kg/jam dan ton/jam.
    """)

    st.info(
        "Dasar perhitungan kapasitas menggunakan berat "
        "serbuk kering netto, bukan berat kotor kotak."
    )


# ==========================================
# TAB 2: KALKULATOR
# ==========================================

with tab2:

    st.title("📊 Kalkulator Kapasitas Rotary Dryer")

    col1, col2 = st.columns(2)

    with col1:

        st.subheader("⚖️ Data Penimbangan")

        weight_gross = st.number_input(
            "Berat Kotor Kotak + Serbuk (kg)",
            min_value=0.1,
            value=11.0,
            step=0.1
        )

        box_weight = st.number_input(
            "Berat Kotak Kosong (kg)",
            min_value=0.0,
            value=4.0,
            step=0.1
        )

        fill_time = st.number_input(
            "Waktu Kotak Terisi Penuh (detik)",
            min_value=1.0,
            value=14.0,
            step=1.0
        )

    with col2:

        st.subheader("💧 Moisture Content")

        mc_in = st.number_input(
            "MC Input (%)",
            min_value=0.0,
            max_value=99.9,
            value=55.0,
            step=0.1
        ) / 100

        mc_out = st.number_input(
            "MC Output (%)",
            min_value=0.0,
            max_value=99.9,
            value=15.0,
            step=0.1
        ) / 100

    st.divider()

    # Validasi input
    if weight_gross <= box_weight:

        st.error(
            "Berat kotor harus lebih besar "
            "daripada berat kotak kosong."
        )

    elif mc_in <= mc_out:

        st.error(
            "MC Input harus lebih besar daripada MC Output."
        )

    else:

        if st.button(
            "🔍 HITUNG KAPASITAS",
            use_container_width=True
        ):

            capacity_ton, capacity_kg, debug_data = (
                calculate_dryer_capacity(
                    weight_gross,
                    box_weight,
                    mc_in,
                    mc_out,
                    fill_time
                )
            )

            st.success("Perhitungan berhasil!")

            # HASIL UTAMA
            col1, col2, col3 = st.columns(3)

            with col1:
                st.metric(
                    "Kapasitas Dryer",
                    f"{capacity_ton:.2f} Ton/Jam"
                )

            with col2:
                st.metric(
                    "Kapasitas Kg/Jam",
                    f"{capacity_kg:,.2f} Kg"
                )

            with col3:
                st.metric(
                    "Berat Serbuk Kering",
                    f"{weight_gross - box_weight:.2f} Kg"
                )

            st.divider()

            # DETAIL PERHITUNGAN
            st.subheader("📋 Detail Hasil Perhitungan")

            debug_df = pd.DataFrame(
                debug_data.items(),
                columns=["Parameter", "Nilai"]
            )

            st.dataframe(
                debug_df,
                use_container_width=True,
                hide_index=True
            )

            # GRAFIK MC
            st.subheader("📊 Perbandingan Moisture Content")

            mc_data = pd.DataFrame({
                "Parameter": ["MC Input", "MC Output"],
                "Moisture Content": [
                    mc_in * 100,
                    mc_out * 100
                ]
            })

            fig = px.bar(
                mc_data,
                x="Parameter",
                y="Moisture Content",
                text="Moisture Content",
                title="Perbandingan MC Sebelum dan Sesudah Dryer"
            )

            fig.update_traces(
                texttemplate="%{text:.1f}%",
                textposition="outside"
            )

            fig.update_layout(
                yaxis_title="Moisture Content (%)",
                xaxis_title="Tahapan Pengeringan"
            )

            st.plotly_chart(
                fig,
                use_container_width=True
            )

            # RUMUS
            st.subheader("🧮 Dasar Rumus")

            st.latex(
                r"W_{kering}=W_{kotor}-W_{kotak}"
            )

            st.latex(
                r"Capacity=\frac{3600}{FillTime}"
                r"\times W_{kering}"
            )

            st.write(
                f"Berat Netto = {weight_gross} - "
                f"{box_weight} = "
                f"{weight_gross - box_weight:.2f} kg"
            )

            st.write(
                f"Kapasitas = 3600 / {fill_time} "
                f"× {weight_gross - box_weight:.2f}"
            )


# ==========================================
# TAB 3: LAPORAN HASIL PENGERINGAN
# ==========================================

with tab3:

    st.title("📢 Laporan Hasil Pengeringan")

    # DATA LAPORAN
    tanggal = st.date_input(
        "📅 Pilih Tanggal Laporan",
        datetime.now().date()
    )

    shift = st.selectbox(
        "🕒 Pilih Shift",
        ["Shift 1 - Pagi", "Shift 2 - Malam"]
    )

    col1, col2 = st.columns(2)

    with col1:

        start_time = st.time_input(
            "⏰ Waktu Mulai",
            value=datetime.strptime(
                "08:00", "%H:%M"
            ).time()
        )

    with col2:

        end_time = st.time_input(
            "⏰ Waktu Selesai",
            value=datetime.strptime(
                "12:00", "%H:%M"
            ).time()
        )

    st.divider()

    st.subheader("📊 Data Produksi")

    col1, col2 = st.columns(2)

    with col1:

        density = st.number_input(
            "🧪 Density Serbuk (kg/m³)",
            min_value=0.1,
            value=89.0,
            step=0.1
        )

        selected_tera = st.selectbox(
            "📌 Pilih Hasil TERA",
            [
                "TERA 1",
                "TERA 2",
                "TERA 3",
                "TERA 4",
                "TERA 5"
            ]
        )

        one_hour_production = st.number_input(
            f"Produksi per Jam {selected_tera} (kg)",
            min_value=0.0,
            value=0.0,
            step=1.0
        )

    with col2:

        total_production = st.number_input(
            "Total Produksi Operasional (kg)",
            min_value=0.0,
            value=0.0,
            step=1.0
        )

        total_hours = st.number_input(
            "Total Jam Operasional",
            min_value=0.1,
            value=4.0,
            step=0.5
        )

    st.divider()

    # DURASI OPERASIONAL
    start_dt = datetime.combine(
        tanggal,
        start_time
    )

    end_dt = datetime.combine(
        tanggal,
        end_time
    )

    if end_dt < start_dt:
        from datetime import timedelta
        end_dt += timedelta(days=1)

    duration_hours = (
        end_dt - start_dt
    ).total_seconds() / 3600

    # GENERATE LAPORAN
    if st.button(
        "📄 GENERATE LAPORAN",
        use_container_width=True
    ):

        if duration_hours <= 0 or total_hours <= 0:
            st.error("Periksa kembali waktu operasional.")
        else:

            avg_production = (
                total_production / total_hours
            )

            formatted_date = tanggal.strftime(
                "%d-%m-%Y"
            )

            st.success("Laporan berhasil dibuat!")

            report = f"""
### 📅 LAPORAN HASIL PENGERINGAN
**Tanggal:** {formatted_date}  
**Shift:** {shift}

**1. HASIL TERA**
- Pengujian: {selected_tera}
- Waktu pengukuran: {start_time.strftime('%H:%M')} - {end_time.strftime('%H:%M')}
- Berat kotor: {weight_gross:.2f} kg
- Berat kotak kosong: {box_weight:.2f} kg
- Berat serbuk kering netto: {weight_gross - box_weight:.2f} kg
- Waktu pengisian: {fill_time:.0f} detik
- Kapasitas teoritis: {one_hour_production:.2f} kg/jam

**2. HASIL PRODUKSI**
- Durasi pengukuran: {duration_hours:.2f} jam
- Total jam operasional: {total_hours:.2f} jam
- Total produksi: {total_production:.2f} kg
- Rata-rata produksi: {avg_production:.2f} kg/jam

**3. PARAMETER BAHAN**
- Density serbuk: {density:.2f} kg/m³
- MC Input: {mc_in * 100:.2f}%
- MC Output: {mc_out * 100:.2f}%

"""

            st.markdown(report)

            st.download_button(
                "⬇️ Download Laporan TXT",
                data=report,
                file_name=f"Laporan_Dryer_{formatted_date}.txt",
                mime="text/plain"
            )

