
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
