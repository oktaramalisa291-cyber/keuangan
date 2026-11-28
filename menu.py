import streamlit as st
import mysql.connector
import certifi
import pandas as pd
from datetime import date


# KONEKSI DATABASE
def koneksi():
    return mysql.connector.connect(
        host=st.secrets["host"],
        port=int(st.secrets["port"]),
        user=st.secrets["user"],
        password=st.secrets["password"],
        database=st.secrets["database"],
        ssl_ca=certifi.where(),
        ssl_verify_cert=True
    )
    


# MENU APLIKASI
def tampilkan_menu():

    if "data_sementara" not in st.session_state:
        st.session_state.data_sementara = None

    st.sidebar.title("Aplikasi Keuangan Pribadi 💸")

    pilihan = st.sidebar.selectbox(
        "Pilih Menu",
        [
            "Dashboard",
            "Tambah Data",
            "Simpan Data",
            "Lihat Data",
            "Logout"
        ]
    )

    # DASHBOARD
    if pilihan == "Dashboard":

        st.title("Aplikasi Keuangan Pribadi 💸")

        st.success(
            "Selamat Datang, " +
            st.session_state.get("username", "Pengguna")
        )

        st.write(
            "Selamat menggunakan aplikasi keuangan pribadi."
        )

        st.balloons()

    # TAMBAH DATA
    elif pilihan == "Tambah Data":

        st.title("Tambah Data Keuangan")

        tanggal = st.date_input(
            "Tanggal",
            date.today()
        )

        jenis = st.selectbox(
            "Jenis Transaksi",
            ["Pemasukan", "Pengeluaran"]
        )

        kategori = st.text_input("Kategori")

        keterangan = st.text_input("Keterangan")

        nominal = st.number_input(
            "Nominal",
            min_value=0,
            step=1000
        )

        if st.button("Tambah Data"):

            if kategori.strip() == "" or keterangan.strip() == "" or nominal <= 0:

                st.warning("Semua data harus diisi!")

            else:

                st.session_state.data_sementara = (
                    tanggal,
                    jenis,
                    kategori.strip(),
                    keterangan.strip(),
                    nominal
                )

                st.success(
                    "Data berhasil ditambahkan. Silakan pilih menu Simpan Data."
                )

    # SIMPAN DATA
    elif pilihan == "Simpan Data":

        st.title("Simpan Data Keuangan")

        if st.session_state.data_sementara is not None:

            st.write("Data siap disimpan.")

            if st.button("Simpan"):

                db = koneksi()
                cursor = db.cursor()

                sql = """
                INSERT INTO keuangan_pribadi
                (tanggal, jenis_transaksi, kategori, keterangan, Nominal)
                VALUES (%s, %s, %s, %s, %s)
                """

                cursor.execute(
                    sql,
                    st.session_state.data_sementara
                )

                db.commit()

                cursor.close()
                db.close()

                st.session_state.data_sementara = None

                st.success("Data berhasil disimpan")

        else:

            st.info(
                "Belum ada data. Silakan isi data terlebih dahulu di menu Tambah Data."
            )

    # LIHAT DATA
    elif pilihan == "Lihat Data":

        st.title("Lihat Data Keuangan")

        db = koneksi()

        data = pd.read_sql(
            "SELECT * FROM keuangan_pribadi",
            db
        )

        db.close()

        if not data.empty:

            st.dataframe(
                data,
                use_container_width=True,
                hide_index=True
            )

            st.write("Jumlah Transaksi:", len(data))

        else:

            st.info("Belum ada data keuangan.")

    # LOGOUT
    elif pilihan == "Logout":

        st.session_state["login"] = False
        st.session_state["username"] = ""

        st.rerun()
