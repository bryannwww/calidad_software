from flask import Flask, render_template, request
import random

app = Flask(__name__)

# --------------------------------------------------------------------
# CONSTANTES DEL NEGOCIO
# --------------------------------------------------------------------
VALOR_EQUIPO_DIA = 35_000
MINIMO_EQUIPOS = 2
PORCENTAJE_INCREMENTO_FUERA_CIUDAD = 5
PORCENTAJE_DESCUENTO_ESTABLECIMIENTO = 5
PORCENTAJE_DESCUENTO_POR_DIA_ADICIONAL = 2
DESCUENTO_MAXIMO_DIAS_ADICIONALES = 30
PORCENTAJE_MINIMO_TARIFA_DIA = 50

OPCIONES_ALQUILER = {
    1: "Dentro de la ciudad",
    2: "Fuera de la ciudad",
    3: "Dentro del establecimiento",
}


# --------------------------------------------------------------------
# FUNCIONES DE LÓGICA DE NEGOCIO
# --------------------------------------------------------------------
def generar_id_cliente():
    return f"ALQUIPC-{random.randint(10000, 99999)}"


def calcular_subtotal_dias_iniciales(numero_equipos, dias_iniciales):
    return numero_equipos * dias_iniciales * VALOR_EQUIPO_DIA


def calcular_descuento_acumulado(dias_adicionales):
    descuento_bruto = dias_adicionales * PORCENTAJE_DESCUENTO_POR_DIA_ADICIONAL
    return min(descuento_bruto, DESCUENTO_MAXIMO_DIAS_ADICIONALES)


def calcular_valor_dia_adicional(descuento_acumulado):
    factor_descuento = 1 - (descuento_acumulado / 100)
    factor_minimo = PORCENTAJE_MINIMO_TARIFA_DIA / 100
    factor_final = max(factor_descuento, factor_minimo)
    return VALOR_EQUIPO_DIA * factor_final


def calcular_subtotal_dias_adicionales(numero_equipos, dias_adicionales):
    if dias_adicionales <= 0:
        return 0, 0
    descuento_acumulado = calcular_descuento_acumulado(dias_adicionales)
    valor_dia_adicional = calcular_valor_dia_adicional(descuento_acumulado)
    subtotal = numero_equipos * dias_adicionales * valor_dia_adicional
    return subtotal, descuento_acumulado


def calcular_ajuste_por_opcion(subtotal, opcion):
    if opcion == 2:
        ajuste = subtotal * (PORCENTAJE_INCREMENTO_FUERA_CIUDAD / 100)
        return subtotal + ajuste, "Incremento por servicio a domicilio", PORCENTAJE_INCREMENTO_FUERA_CIUDAD
    elif opcion == 3:
        ajuste = subtotal * (PORCENTAJE_DESCUENTO_ESTABLECIMIENTO / 100)
        return subtotal - ajuste, "Descuento por recoger en el establecimiento", PORCENTAJE_DESCUENTO_ESTABLECIMIENTO
    else:
        return subtotal, "Sin incremento ni descuento por ubicación", 0


def calcular_factura(numero_equipos, dias_iniciales, dias_adicionales, opcion):
    subtotal_iniciales = calcular_subtotal_dias_iniciales(numero_equipos, dias_iniciales)
    subtotal_adicionales, descuento_acumulado = calcular_subtotal_dias_adicionales(
        numero_equipos, dias_adicionales
    )
    
    subtotal_total = subtotal_iniciales + subtotal_adicionales
    valor_final, tipo_ajuste, porcentaje_ajuste = calcular_ajuste_por_opcion(subtotal_total, opcion)
    
    return {
        "opcion": opcion,
        "opcion_nombre": OPCIONES_ALQUILER[opcion],
        "numero_equipos": numero_equipos,
        "dias_iniciales": dias_iniciales,
        "dias_adicionales": dias_adicionales,
        "subtotal_iniciales": subtotal_iniciales,
        "subtotal_adicionales": subtotal_adicionales,
        "descuento_acumulado_dias_adicionales": descuento_acumulado,
        "tipo_ajuste": tipo_ajuste,
        "porcentaje_ajuste": porcentaje_ajuste,
        "valor_total": round(valor_final, 2),
    }


def formatear_pesos(valor):
    return f"$ {valor:,.0f}".replace(",", ".")


# --------------------------------------------------------------------
# RUTAS FLASK
# --------------------------------------------------------------------
@app.route('/', methods=['GET', 'POST'])
def index():
    resultado = None
    
    if request.method == 'POST':
        try:
            numero_equipos = int(request.form.get('numero_equipos', MINIMO_EQUIPOS))
            dias_iniciales = int(request.form.get('dias_iniciales', 1))
            opcion = int(request.form.get('opcion', 1))
            correo = request.form.get('correo', 'cliente@ejemplo.com')
            
            # Validaciones
            if numero_equipos < MINIMO_EQUIPOS:
                numero_equipos = MINIMO_EQUIPOS
            if dias_iniciales < 1:
                dias_iniciales = 1
            
            dias_adicionales = 0
            if 'tiene_dias_adicionales' in request.form:
                dias_adicionales = int(request.form.get('dias_adicionales', 0))
                if dias_adicionales < 0:
                    dias_adicionales = 0
            
            id_cliente = generar_id_cliente()
            datos = calcular_factura(numero_equipos, dias_iniciales, dias_adicionales, opcion)
            
            resultado = {
                'id_cliente': id_cliente,
                'correo': correo,
                'datos': datos,
                'formatear_pesos': formatear_pesos,
                'DESCUENTO_MAXIMO_DIAS_ADICIONALES': DESCUENTO_MAXIMO_DIAS_ADICIONALES,
            }
            
        except Exception as e:
            resultado = {'error': str(e)}
    
    return render_template('index.html', 
                         resultado=resultado, 
                         OPCIONES_ALQUILER=OPCIONES_ALQUILER,
                         MINIMO_EQUIPOS=MINIMO_EQUIPOS)


if __name__ == '__main__':
    port = int(os.environ.get('PORT', 5000))
    app.run(debug=False, host='0.0.0.0', port=port)