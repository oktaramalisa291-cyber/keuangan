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


# SESSION STATE
if "login" not in st.session_state:
    st.session_state.login = False

if "username" not in st.session_state:
    st.session_state.username = ""

if "data_sementara" not in st.session_state:
    st.session_state.data_sementara = None


# REGISTER
def register():

    st.title("Registrasi Akun")

    username = st.text_input("Buat Username")
    password = st.text_input("Buat Password", type="password")

    if st.button("Register"):

        if username.strip() == "" or password == "":
            st.warning("Semua data harus diisi!")

        else:
            db = koneksi()
            cursor = db.cursor()

            cursor.execute(
                "SELECT username FROM users WHERE username=%s",
                (username.strip(),)
            )

            hasil = cursor.fetchone()

            if hasil:
                st.error("Username sudah digunakan!")

            else:
                cursor.execute(
                    "INSERT INTO users (username, password) VALUES (%s, %s)",
                    (username.strip(), password)
                )

                db.commit()
                st.success("Registrasi berhasil! Silakan login.")

            cursor.close()
            db.close()


# LOGIN
def login():

    st.title("Login Aplikasi Keuangan")

    username = st.text_input("Username")
    password = st.text_input("Password", type="password")

    if st.button("Login"):

        db = koneksi()
        cursor = db.cursor()

        cursor.execute(
            "SELECT * FROM users WHERE username=%s AND password=%s",
            (username.strip(), password)
        )

        hasil = cursor.fetchone()

        cursor.close()
        db.close()

        if hasil:
            st.session_state.login = True
            st.session_state.username = hasil[0]
            st.session_state.data_sementara = None
            st.rerun()

        else:
            st.error("Username atau password salah!")


# MENU APLIKASI
def tampilkan_menu():

    st.sidebar.title("Aplikasi Keuangan Pribadi 💸")

    st.sidebar.write(
        "Pengguna: " + st.session_state.username
    )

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
            "Selamat Datang, " + st.session_state.username
        )

        st.write("Selamat menggunakan aplikasi keuangan pribadi.")

        st.balloons()

    # TAMBAH DATA
    elif pilihan == "Tambah Data":

        st.title("Tambah Data Keuangan")

        tanggal = st.date_input("Tanggal", date.today())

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
                    nominal,
                    st.session_state.username
                )

                st.success(
                    "Data berhasil ditambahkan. Silakan pilih Simpan Data."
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
                (tanggal, jenis_transaksi, kategori, keterangan, Nominal, username)
                VALUES (%s, %s, %s, %s, %s, %s)
                """

                cursor.execute(
                    sql,
                    st.session_state.data_sementara
                )

                db.commit()

                cursor.close()
                db.close()

                st.session_state.data_sementara = None

                st.success("Data berhasil disimpan!")

        else:
            st.info(
                "Belum ada data. Silakan isi di menu Tambah Data."
            )

    # LIHAT DATA
    elif pilihan == "Lihat Data":

        st.title("Lihat Data Keuangan")

        db = koneksi()

        data = pd.read_sql(
            """
            SELECT tanggal, jenis_transaksi, kategori,
            keterangan, Nominal
            FROM keuangan_pribadi
            WHERE username = %s
            """,
            db,
            params=(st.session_state.username,)
        )

        db.close()

        if not data.empty:

            st.subheader("Tabel Keuangan")

            st.dataframe(
                data,
                use_container_width=True,
                hide_index=True
            )

            st.write("Jumlah Transaksi:", len(data))

            st.subheader("Grafik Keuangan")

            grafik = data.groupby(
                "jenis_transaksi"
            )["Nominal"].sum()

            st.bar_chart(grafik)

        else:

            st.info("Belum ada data keuangan.")

    # LOGOUT
    elif pilihan == "Logout":

        st.session_state.login = False
        st.session_state.username = ""
        st.session_state.data_sementara = None

        st.rerun()


# HALAMAN UTAMA
if not st.session_state.login:

    menu = st.sidebar.selectbox(
        "Menu Akun",
        ["Login", "Register"]
    )

    if menu == "Login":
        login()

    elif menu == "Register":
        register()

else:
    tampilkan_menu()
