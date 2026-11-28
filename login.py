import streamlit as st
import mysql.connector
import menu

if "login" not in st.session_state:
    st.session_state["login"] = False

if not st.session_state["login"]:
    st.title("Aplikasi Keuangan Pribadi 💸")

    pilihan = st.radio(
        "Pilih Aktivitas",
        ["Login", "Register"],
        horizontal=True
    )

    if pilihan == "Login":
        st.subheader("Login Pengguna")

        username = st.text_input("Username")
        password = st.text_input("Password", type="password")

        if st.button("Masuk"):
            db = mysql.connector.connect(
                host="localhost",
                port=3306,
                user="root",
                password="",
                database="db_keuangan"
            )
            cursor = db.cursor()

            sql = "SELECT * FROM users WHERE username=%s AND password=%s"
            cursor.execute(sql, (username.strip(), password))
            hasil = cursor.fetchone()

            cursor.close()
            db.close()

            if hasil:
                st.session_state["login"] = True
                st.session_state["username"] = username.strip()
                st.rerun()
            else:
                st.error("Login Gagal!")

    elif pilihan == "Register":
        st.subheader("Pendaftaran Pengguna Baru")

        nama = st.text_input("Nama")
        username = st.text_input("Username Baru")
        no_telepon = st.text_input("Nomor Telepon")
        password = st.text_input("Password Baru", type="password")

        if st.button("Daftar"):
            if not nama.strip() or not username.strip() or not password.strip():
                st.warning("Nama, username, dan password tidak boleh kosong!")
            else:
                db = mysql.connector.connect(
                    host="localhost",
                    port=3306,
                    user="root",
                    password="",
                    database="db_keuangan"
                )
                cursor = db.cursor()

                username_bersih = username.strip()

                cursor.execute(
                    "SELECT 1 FROM users WHERE username = %s LIMIT 1",
                    (username_bersih,)
                )

                if cursor.fetchone():
                    st.error("Username sudah digunakan, silakan pilih yang lain!")
                else:
                    sql = """
                        INSERT INTO users (nama, username, no_telepon, password)
                        VALUES (%s, %s, %s, %s)
                    """
                    cursor.execute(
                        sql,
                        (nama.strip(), username_bersih, no_telepon.strip(), password)
                    )
                    db.commit()
                    st.success("Register Berhasil!")

                cursor.close()
                db.close()

# =====================
# HALAMAN MENU
# =====================

else:
    menu.tampilkan_menu()