import csv
from datetime import date

import pandas as pd

RUTA_CSV = "Snitch_Fashion_Sales_Uncleaned.csv"
RUTA_REGISTROS = "ventas_depuradas.xlsx"
RUTA_RESUMEN = "resumen_general.xlsx"
RUTA_CIUDADES = "resultados_por_ciudad.xlsx"
RUTA_CATEGORIAS = "resultados_por_categoria.xlsx"
RUTA_MESES = "pedidos_por_mes.xlsx"

COLUMNAS_REGISTROS = ["Clave única", "Order_ID", "Fecha", "Ciudad",
                      "Categoría", "Ganancia"]
COLUMNAS_RESUMEN = ["Concepto", "Valor"]
COLUMNAS_CIUDAD = ["Posición", "Ciudad", "Ganancia total", "Pedidos",
                   "Pedidos con pérdida"]
COLUMNAS_CATEGORIA = ["Posición", "Categoría", "Ganancia total", "Pedidos",
                      "Pedidos con pérdida"]
COLUMNAS_MESES = ["Mes", "Pedidos"]

# Tabla de equivalencias: la posición i de una lista corresponde a la de la otra.
VARIANTES_CIUDAD = ["mumbai", "ahmedabad", "delhi", "pune", "bangalore",
                    "bengaluru", "hyd", "hyderbad", "hyderabad"]
CIUDAD_OFICIAL = ["Mumbai", "Ahmedabad", "Delhi", "Pune", "Bangalore",
                  "Bangalore", "Hyderabad", "Hyderabad", "Hyderabad"]


# ---------------------------------------------------------------- Etapa 1
def texto_o_none(valor):
    valor = valor.strip()
    return valor if valor != "" else None


def cargar_registros(ruta):
    registros = []
    with open(ruta, newline="", encoding="utf-8-sig") as archivo:
        for fila in csv.DictReader(archivo):
            registros.append({
                "id": int(fila["Order_ID"]),
                "fecha": texto_o_none(fila["Order_Date"]),
                "ciudad": texto_o_none(fila["City"]),
                "categoria": texto_o_none(fila["Product_Category"]),
                "ganancia": float(fila["Profit"]),
            })
    return registros


# ---------------------------------------------------------------- Etapa 2
def normalizar_ciudad(texto):
    if texto is None:
        return None
    limpio = texto.strip().lower()
    for i in range(len(VARIANTES_CIUDAD)):  # búsqueda lineal sobre 9 elementos
        if VARIANTES_CIUDAD[i] == limpio:
            return CIUDAD_OFICIAL[i]
    return None


# ---------------------------------------------------------------- Etapa 3
def dias_del_mes(anio, mes):
    dias = [31, 28, 31, 30, 31, 30, 31, 31, 30, 31, 30, 31]
    bisiesto = (anio % 4 == 0 and anio % 100 != 0) or anio % 400 == 0
    if mes == 2 and bisiesto:
        return 29
    return dias[mes - 1]


def normalizar_fecha(texto):
    """Convierte aaaa-mm-dd, aaaa/mm/dd y dd-mm-aaaa a 'AAAA-MM-DD'.

    Devuelve None si el texto es vacío o no es una fecha válida.
    """
    if texto is None:
        return None
    texto = texto.strip()
    if "/" in texto:
        partes = texto.split("/")
    elif "-" in texto:
        partes = texto.split("-")
    else:
        return None
    if len(partes) != 3 or not all(p.isdigit() for p in partes):
        return None

    if len(partes[0]) == 4:        # año al inicio
        anio, mes, dia = partes
    elif len(partes[2]) == 4:      # año al final (día primero)
        dia, mes, anio = partes
    else:
        return None

    if not (1 <= int(mes) <= 12 and 1 <= int(dia) <= dias_del_mes(int(anio), int(mes))):
        return None
    return f"{anio}-{int(mes):02d}-{int(dia):02d}"


def depurar_ciudades_y_fechas(registros):
    stats = {"ciudades_sin_reconocer": 0, "fechas_vacias": 0, "fechas_invalidas": 0}
    for registro in registros:
        ciudad = normalizar_ciudad(registro["ciudad"])
        if ciudad is None:
            stats["ciudades_sin_reconocer"] += 1
        else:
            registro["ciudad"] = ciudad

        if registro["fecha"] is None:
            stats["fechas_vacias"] += 1
        else:
            fecha = normalizar_fecha(registro["fecha"])
            if fecha is None:
                stats["fechas_invalidas"] += 1
            registro["fecha"] = fecha
    return stats


# ---------------------------------------------------------------- Etapa 4
def mezclar(registros, izq, der):
    resultado = []
    i = j = 0
    while i < len(izq) and j < len(der):
        if registros[izq[i]]["id"] <= registros[der[j]]["id"]:
            resultado.append(izq[i])
            i += 1
        else:
            resultado.append(der[j])
            j += 1
    resultado.extend(izq[i:])
    resultado.extend(der[j:])
    return resultado


def ordenar_indices_por_id(registros, indices):
    if len(indices) <= 1:
        return indices
    medio = len(indices) // 2
    izq = ordenar_indices_por_id(registros, indices[:medio])
    der = ordenar_indices_por_id(registros, indices[medio:])
    return mezclar(registros, izq, der)


def asignar_claves_unicas(registros):
    orden = ordenar_indices_por_id(registros, list(range(len(registros))))
    filas_repetidas = 0
    ids_repetidos = 0
    id_anterior = None
    aparicion = 0
    for indice in orden:
        registro = registros[indice]
        if registro["id"] == id_anterior:
            aparicion += 1
            filas_repetidas += 1
            if aparicion == 2:
                ids_repetidos += 1
        else:
            id_anterior = registro["id"]
            aparicion = 1
        registro["clave_unica"] = f"{registro['id']}-{aparicion}"
    return filas_repetidas, ids_repetidos


def contar_repetidos_por_pares(registros):
    repetidos = 0
    for i in range(1, len(registros)):
        for j in range(i):
            if registros[j]["id"] == registros[i]["id"]:
                repetidos += 1
                break
    return repetidos


# ---------------------------------------------------------------- Etapa 5
def acumular_por_grupo(registros, campo):
    nombres = []
    ganancia_total = []
    pedidos = []
    con_perdida = []
    for registro in registros:
        posicion = -1
        for i in range(len(nombres)):
            if nombres[i] == registro[campo]:
                posicion = i
                break
        if posicion == -1:
            nombres.append(registro[campo])
            ganancia_total.append(0.0)
            pedidos.append(0)
            con_perdida.append(0)
            posicion = len(nombres) - 1

        ganancia_total[posicion] += registro["ganancia"]
        pedidos[posicion] += 1
        if registro["ganancia"] < 0:
            con_perdida[posicion] += 1
    return nombres, ganancia_total, pedidos, con_perdida


def indice_mes(fecha):
    """'AAAA-MM-DD' -> número absoluto de mes (año * 12 + mes - 1)."""
    return int(fecha[:4]) * 12 + int(fecha[5:7]) - 1


def etiqueta_mes(indice_absoluto):
    """Número absoluto de mes -> 'AAAA-MM'."""
    return f"{indice_absoluto // 12}-{indice_absoluto % 12 + 1:02d}"


def contar_pedidos_por_mes(registros):
    primero = None
    ultimo = None
    sin_fecha = 0
    for registro in registros:
        if registro["fecha"] is None:
            sin_fecha += 1
        else:
            mes = indice_mes(registro["fecha"])
            if primero is None or mes < primero:
                primero = mes
            if ultimo is None or mes > ultimo:
                ultimo = mes

    if primero is None:
        return {"mes_inicial": None, "pedidos": [], "sin_fecha": sin_fecha}

    pedidos = [0] * (ultimo - primero + 1)
    for registro in registros:
        if registro["fecha"] is not None:
            pedidos[indice_mes(registro["fecha"]) - primero] += 1
    return {"mes_inicial": primero, "pedidos": pedidos, "sin_fecha": sin_fecha}


# ---------------------------------------------------------------- Etapa 6
def mezclar_descendente(valores, izq, der):
    resultado = []
    i = j = 0
    while i < len(izq) and j < len(der):
        if valores[izq[i]] >= valores[der[j]]:
            resultado.append(izq[i])
            i += 1
        else:
            resultado.append(der[j])
            j += 1
    resultado.extend(izq[i:])
    resultado.extend(der[j:])
    return resultado


def ordenar_indices_descendente(valores, indices):
    if len(indices) <= 1:
        return indices
    medio = len(indices) // 2
    izq = ordenar_indices_descendente(valores, indices[:medio])
    der = ordenar_indices_descendente(valores, indices[medio:])
    return mezclar_descendente(valores, izq, der)


def ordenar_grupo_por_ganancia(grupo):
    nombres, ganancia, pedidos, con_perdida = grupo
    orden = ordenar_indices_descendente(ganancia, list(range(len(nombres))))
    nuevo_nombres = []
    nueva_ganancia = []
    nuevos_pedidos = []
    nuevas_perdidas = []
    for i in orden:
        nuevo_nombres.append(nombres[i])
        nueva_ganancia.append(ganancia[i])
        nuevos_pedidos.append(pedidos[i])
        nuevas_perdidas.append(con_perdida[i])
    return nuevo_nombres, nueva_ganancia, nuevos_pedidos, nuevas_perdidas


# ---------------------------------------------------------------- Etapa 7
def buscar_extremos(pedidos, inicio, fin):
    if inicio == fin:
        return inicio, inicio
    medio = (inicio + fin) // 2
    max_izq, min_izq = buscar_extremos(pedidos, inicio, medio)
    max_der, min_der = buscar_extremos(pedidos, medio + 1, fin)
    mayor = max_izq if pedidos[max_izq] >= pedidos[max_der] else max_der
    menor = min_izq if pedidos[min_izq] <= pedidos[min_der] else min_der
    return mayor, menor


def mes_pico_y_valle(reporte):
    pedidos = reporte["pedidos"]
    if len(pedidos) == 0:
        return None
    pos_pico, pos_valle = buscar_extremos(pedidos, 0, len(pedidos) - 1)
    return (etiqueta_mes(reporte["mes_inicial"] + pos_pico), pedidos[pos_pico],
            etiqueta_mes(reporte["mes_inicial"] + pos_valle), pedidos[pos_valle])


# ---------------------------------------------------------------- Exportación
def exportar_xlsx(filas, columnas, ruta_salida):
    """Guarda `filas` (lista de listas) con los nombres de `columnas` en un xlsx."""
    pd.DataFrame(filas, columns=columnas).to_excel(ruta_salida, index=False)


def filas_de_registros(registros):
    filas = []
    for registro in registros:
        fecha = date.fromisoformat(registro["fecha"]) if registro["fecha"] else None
        filas.append([registro["clave_unica"], registro["id"], fecha,
                      registro["ciudad"], registro["categoria"], registro["ganancia"]])
    return filas


def filas_de_grupo(grupo):
    nombres, ganancia, pedidos, con_perdida = grupo
    filas = []
    for i in range(len(nombres)):
        filas.append([i + 1, nombres[i], round(ganancia[i], 2), pedidos[i],
                      con_perdida[i]])
    return filas


def filas_de_meses(reporte):
    filas = []
    for i in range(len(reporte["pedidos"])):
        filas.append([etiqueta_mes(reporte["mes_inicial"] + i), reporte["pedidos"][i]])
    return filas


def filas_de_extremos(reporte):
    extremos = mes_pico_y_valle(reporte)
    if extremos is None:
        return []
    mes_pico, n_pico, mes_valle, n_valle = extremos
    return [("Mes pico de pedidos", mes_pico), ("Pedidos del mes pico", n_pico),
            ("Mes valle de pedidos", mes_valle), ("Pedidos del mes valle", n_valle)]


# ---------------------------------------------------------------- Principal
def _ciudades_distintas(registros):
    ciudades = []
    for r in registros:
        if r["ciudad"] not in ciudades:
            ciudades.append(r["ciudad"])
    return ciudades


def _armar_resumen(registros, stats, ids_rep, filas_rep, rep_pares, reporte_mensual):
    ciudades = _ciudades_distintas(registros)
    return [
        ("Registros leídos", len(registros)),
        ("Ciudades distintas", len([c for c in ciudades if c])),
        ("Ciudades sin reconocer", stats["ciudades_sin_reconocer"]),
        ("Fechas vacías", stats["fechas_vacias"]),
        ("Fechas inválidas", stats["fechas_invalidas"]),
        ("IDs repetidos", ids_rep),
        ("Filas que repiten un ID", filas_rep),
        ("Comprobación por pares (debe coincidir con filas que repiten un ID)",
         rep_pares),
        ("Registros con fecha (incluidos en Pedidos por mes)",
         len(registros) - reporte_mensual["sin_fecha"]),
        ("Registros sin fecha (fuera de Pedidos por mes)",
         reporte_mensual["sin_fecha"]),
    ]


def main():
    registros = cargar_registros(RUTA_CSV)
    stats = depurar_ciudades_y_fechas(registros)
    filas_rep, ids_rep = asignar_claves_unicas(registros)
    rep_pares = contar_repetidos_por_pares(registros)
    ciudades = ordenar_grupo_por_ganancia(acumular_por_grupo(registros, "ciudad"))
    categorias = ordenar_grupo_por_ganancia(acumular_por_grupo(registros, "categoria"))
    reporte_mensual = contar_pedidos_por_mes(registros)
    resumen = _armar_resumen(registros, stats, ids_rep, filas_rep, rep_pares,
                             reporte_mensual)
    resumen.extend(filas_de_extremos(reporte_mensual))

    exportar_xlsx(filas_de_registros(registros), COLUMNAS_REGISTROS, RUTA_REGISTROS)
    exportar_xlsx(resumen, COLUMNAS_RESUMEN, RUTA_RESUMEN)
    exportar_xlsx(filas_de_grupo(ciudades), COLUMNAS_CIUDAD, RUTA_CIUDADES)
    exportar_xlsx(filas_de_grupo(categorias), COLUMNAS_CATEGORIA, RUTA_CATEGORIAS)
    exportar_xlsx(filas_de_meses(reporte_mensual), COLUMNAS_MESES, RUTA_MESES)

    print("Archivos generados:")
    for ruta in (RUTA_REGISTROS, RUTA_RESUMEN, RUTA_CIUDADES,
                 RUTA_CATEGORIAS, RUTA_MESES):
        print(f"  {ruta}")


if __name__ == "__main__":
    main()