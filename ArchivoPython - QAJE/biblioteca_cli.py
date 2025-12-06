#!/usr/bin/env python3
# ============================================================
#     SISTEMA DE BIBLIOTECA - CLI (PYTHON + MYSQL)
# ============================================================

import mysql.connector
from datetime import date

# -------------------------------------
# CONFIGURACIÓN DE CONEXIÓN A LA BD
# -------------------------------------
def get_conn():
    return mysql.connector.connect(
        host="localhost",
        user="root",
        password="",     # ← tu contraseña si tenés
        database="BibliotecaDB"
    )

# -------------------------------------
# MENÚ PRINCIPAL
# -------------------------------------
def menu_principal():
    print("\n===== MENÚ PRINCIPAL =====")
    print("1) Gestión de Usuarios")
    print("2) Gestión de Libros")
    print("3) Gestión de Préstamos")
    print("4) Búsqueda y Filtrado")
    print("5) Reporte de Morosos")
    print("6) Modificar Cuota")
    print("0) Salir")
    return input("Elegí una opción: ")

# ============================================================
#           MÓDULO DE USUARIOS
# ============================================================

def agregar_usuario():
    nombre = input("Nombre: ")
    email = input("Email: ")
    telefono = input("Teléfono: ")
    direccion = input("Dirección: ")
    fecha_registro = input("Fecha registro (YYYY-MM-DD) [ENTER para hoy]: ") or str(date.today())

    cn = get_conn()
    cur = cn.cursor()

    try:
        cur.execute("""
            INSERT INTO usuarios (nombre,email,telefono,direccion,fecha_registro)
            VALUES (%s,%s,%s,%s,%s)
        """, (nombre,email,telefono,direccion,fecha_registro))

        cn.commit()
        print("Usuario agregado.")

    except Exception as e:
        print("ERROR:", e)

    finally:
        cur.close()
        cn.close()


def ver_usuarios():
    cn = get_conn()
    cur = cn.cursor(dictionary=True)

    cur.execute("SELECT * FROM usuarios")

    for fila in cur.fetchall():
        print(fila)

    cur.close()
    cn.close()


def actualizar_usuario():
    uid = input("ID de usuario: ")
    nombre = input("Nuevo nombre (ENTER para no cambiar): ")
    email = input("Nuevo email (ENTER para no cambiar): ")

    cambios = []
    datos = []

    if nombre:
        cambios.append("nombre=%s")
        datos.append(nombre)

    if email:
        cambios.append("email=%s")
        datos.append(email)

    if not cambios:
        print("Nada para actualizar.")
        return

    datos.append(uid)

    sql = "UPDATE usuarios SET " + ", ".join(cambios) + " WHERE id_usuario = %s"

    cn = get_conn()
    cur = cn.cursor()

    try:
        cur.execute(sql, datos)
        cn.commit()
        print("Usuario actualizado.")
    except Exception as e:
        print("ERROR:", e)
    finally:
        cur.close()
        cn.close()


def eliminar_usuario():
    uid = input("ID usuario a eliminar: ")

    cn = get_conn()
    cur = cn.cursor()

    try:
        cur.execute("DELETE FROM usuarios WHERE id_usuario=%s", (uid,))
        cn.commit()
        print("Usuario eliminado.")
    except Exception as e:
        print("ERROR:", e)
    finally:
        cur.close()
        cn.close()


def menu_usuarios():
    while True:
        print("\n--- GESTIÓN DE USUARIOS ---")
        print("1) Agregar Usuario")
        print("2) Ver Usuarios")
        print("3) Actualizar Usuario")
        print("4) Eliminar Usuario")
        print("0) Volver")
        op = input("Opción: ")

        if op == "1": agregar_usuario()
        elif op == "2": ver_usuarios()
        elif op == "3": actualizar_usuario()
        elif op == "4": eliminar_usuario()
        elif op == "0": break
        else: print("Opción inválida.")

# ============================================================
#           MÓDULO DE LIBROS
# ============================================================

def registrar_libro():
    titulo = input("Título: ")
    autor = input("Autor: ")
    editorial = input("Editorial: ")
    ano = input("Año publicación: ")
    isbn = input("ISBN: ")
    categoria = input("Categoría: ")

    cn = get_conn()
    cur = cn.cursor()

    try:
        cur.execute("""
            INSERT INTO libros (titulo,autor,editorial,ano_publicacion,isbn,categoria)
            VALUES (%s,%s,%s,%s,%s,%s)
        """, (titulo,autor,editorial,ano,isbn,categoria))

        cn.commit()
        libro_id = cur.lastrowid

        # Crear ejemplar por defecto
        cur.execute("""
            INSERT INTO ejemplares (libro_id,fecha_adquisicion,ubicacion)
            VALUES (%s,%s,%s)
        """, (libro_id, str(date.today()), "Estantería"))

        cn.commit()

        print("Libro registrado con ID:", libro_id)

    except Exception as e:
        print("ERROR:", e)

    finally:
        cur.close()
        cn.close()


def ver_libros():
    cn = get_conn()
    cur = cn.cursor(dictionary=True)

    cur.execute("""
        SELECT l.*,
        (SELECT COUNT(*) FROM ejemplares e WHERE e.libro_id=l.id_libro AND e.estado='disponible') AS disponibles
        FROM libros l
    """)

    for fila in cur.fetchall():
        print(fila)

    cur.close()
    cn.close()


def actualizar_libro():
    lid = input("ID libro: ")
    campo = input("Campo a actualizar (titulo/autor/editorial/categoria): ")
    valor = input("Nuevo valor: ")

    cn = get_conn()
    cur = cn.cursor()

    try:
        cur.execute(f"UPDATE libros SET {campo}=%s WHERE id_libro=%s", (valor,lid))
        cn.commit()
        print("Libro actualizado.")
    except Exception as e:
        print("ERROR:", e)
    finally:
        cur.close()
        cn.close()


def eliminar_libro():
    lid = input("ID libro: ")

    cn = get_conn()
    cur = cn.cursor()

    try:
        cur.execute("DELETE FROM libros WHERE id_libro=%s", (lid,))
        cn.commit()
        print("Libro eliminado.")
    except Exception as e:
        print("ERROR:", e)
    finally:
        cur.close()
        cn.close()


def menu_libros():
    while True:
        print("\n--- GESTIÓN DE LIBROS ---")
        print("1) Registrar Libro")
        print("2) Ver Libros")
        print("3) Actualizar Libro")
        print("4) Eliminar Libro")
        print("0) Volver")
        op = input("Opción: ")

        if op == "1": registrar_libro()
        elif op == "2": ver_libros()
        elif op == "3": actualizar_libro()
        elif op == "4": eliminar_libro()
        elif op == "0": break
        else: print("Opción inválida.")

# ============================================================
#           MÓDULO DE PRÉSTAMOS
# ============================================================

def realizar_prestamo():
    usuario = input("ID usuario: ")
    ejemplar = input("ID ejemplar (ENTER para buscar disponible): ").strip()

    cn = get_conn()
    cur = cn.cursor()

    try:
        # Si no se ingresó ejemplar, buscar uno
        if ejemplar == "":
            libro = input("ID del libro: ")
            cur.execute("SELECT id_ejemplar FROM ejemplares WHERE libro_id=%s AND estado='disponible' LIMIT 1", (libro,))
            ej = cur.fetchone()

            if not ej:
                print("No hay ejemplares disponibles.")
                return

            ejemplar = ej[0]

        fecha_prestamo = input("Fecha préstamo (YYYY-MM-DD) [hoy]: ") or str(date.today())
        fecha_dev = input("Fecha devolución prevista (YYYY-MM-DD): ")

        cur.callproc("sp_realizar_prestamo", (usuario,ejemplar,fecha_prestamo,fecha_dev))
        cn.commit()

        print("Préstamo realizado.")

    except Exception as e:
        print("ERROR:", e)

    finally:
        cur.close()
        cn.close()


def procesar_devolucion():
    pid = input("ID préstamo: ")
    fecha_dev = input("Fecha devolución real (YYYY-MM-DD) [hoy]: ") or str(date.today())

    cn = get_conn()
    cur = cn.cursor()

    try:
        cur.callproc("sp_procesar_devolucion", (pid,fecha_dev))
        cn.commit()
        print("Devolución procesada.")

    except Exception as e:
        print("ERROR:", e)

    finally:
        cur.close()
        cn.close()


def calcular_multa():
    pid = input("ID préstamo: ")

    cn = get_conn()
    cur = cn.cursor(dictionary=True)

    cur.execute("SELECT multa_aplicada FROM prestamos WHERE id_prestamo=%s", (pid,))
    fila = cur.fetchone()

    print("Multa:", fila["multa_aplicada"])

    cur.close()
    cn.close()


def menu_prestamos():
    while True:
        print("\n--- GESTIÓN DE PRÉSTAMOS ---")
        print("1) Realizar Préstamo")
        print("2) Procesar Devolución")
        print("3) Mostrar Multa")
        print("0) Volver")
        op = input("Opción: ")

        if op == "1": realizar_prestamo()
        elif op == "2": procesar_devolucion()
        elif op == "3": calcular_multa()
        elif op == "0": break
        else: print("Opción inválida.")

# ============================================================
#           BÚSQUEDA / FILTRADO
# ============================================================

def busqueda_libros_usuarios():
    q = input("Texto a buscar: ")

    cn = get_conn()
    cur = cn.cursor(dictionary=True)

    print("\n--- Libros encontrados ---")
    cur.execute("""
        SELECT id_libro, titulo, autor
        FROM libros
        WHERE titulo LIKE %s OR autor LIKE %s
    """, (f"%{q}%",f"%{q}%"))

    for f in cur.fetchall():
        print(f)

    print("\n--- Usuarios encontrados ---")
    cur.execute("""
        SELECT id_usuario, nombre, email
        FROM usuarios
        WHERE nombre LIKE %s OR email LIKE %s
    """, (f"%{q}%",f"%{q}%"))

    for f in cur.fetchall():
        print(f)

    cur.close()
    cn.close()

# ============================================================
#           REPORTE DE MOROSOS
# ============================================================

def reporte_morosos():
    cn = get_conn()
    cur = cn.cursor()

    cur.execute("""
        SELECT AVG(TIMESTAMPDIFF(MONTH, u.fecha_registro, CURDATE()))
        FROM usuarios u
        JOIN pagos p ON p.usuario_id = u.id_usuario
        WHERE p.estado = 'pendiente';
    """)

    prom = cur.fetchone()[0]
    print("\nPromedio de meses de antigüedad de morosos:", prom)

    cur.close()
    cn.close()

# ============================================================
#           MODIFICAR CUOTA
# ============================================================

def modificar_cuota():
    mes = input("Mes (1-12): ")
    anio = input("Año: ")
    monto = input("Monto nuevo: ")

    cn = get_conn()
    cur = cn.cursor()

    try:
        cur.callproc("sp_modificar_cuota", (mes,anio,monto))
        cn.commit()
        print("Cuota modificada.")
    except Exception as e:
        print("ERROR:", e)
    finally:
        cur.close()
        cn.close()

# ============================================================
#           MAIN LOOP
# ============================================================

def main():
    while True:
        op = menu_principal()

        if op == "1": menu_usuarios()
        elif op == "2": menu_libros()
        elif op == "3": menu_prestamos()
        elif op == "4": busqueda_libros_usuarios()
        elif op == "5": reporte_morosos()
        elif op == "6": modificar_cuota()
        elif op == "0":
            print("Saliendo...")
            break
        else:
            print("Opción inválida.")

# ============================================================
# EJECUCIÓN DEL PROGRAMA
# ============================================================

main()













