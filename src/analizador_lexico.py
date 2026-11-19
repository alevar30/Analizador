#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
==============================================================================
 ANALIZADOR LEXICO - LENGUAJE PF2025
==============================================================================
 Instituto Tecnologico de Cd Guzman
 Departamento de Sistemas y Computacion
 Materia: Lenguajes y Automatas 1
 Profesor: Marco Antonio Guzman S.

==============================================================================
"""

import re
import os
import json
import argparse

# ===========================================================================
# DEFINICION DE TOKENS Y TABLA DE SIMBOLOS
# ===========================================================================

# Diccionario de palabras reservadas y sus tokens asociados
# Cada palabra tiene su PROPIO numero unico (sin duplicados)
PALABRAS_RESERVADAS = {
    # --- Estructura del programa (100-107) ---
    'pf2025':      ('PROG',      100),
    'decl':        ('DECL',      101),
    'inicio':      ('INICIO',    102),
    'fin':         ('FIN',       103),
    'si':          ('SI',        104),
    'entonces':    ('ENTONCES',  105),
    'sino':        ('SINO',      106),
    'finsi':       ('FINSI',     107),
    # --- Tipos de datos (108-110) ---
    'Ent':         ('ENT',       108),
    'cad':         ('CAD',       109),
    'Bool':        ('BOOL',      110),
    # --- Entrada / Salida (111-115) ---
    'leerdig':     ('LEERDIG',   111),
    'leercad':     ('LEERCAD',   112),
    'impdig':      ('IMPDIG',    113),
    'impcad':      ('IMPCAD',    114),
    'impBool':     ('IMPBOOL',   115),
    # --- Constantes booleanas (116-117) ---
    'verdadero':   ('VERDADERO', 116),
    'falso':       ('FALSO',     117),
    # --- Operadores logicos (118-120) ---
    'y':           ('Y',         118),
    'o':           ('O',         119),
    'no':          ('NO',        120),
    'mientras':    ('MIENTRAS', 121),
    'hacer':       ('HACER', 122),
    'finmientras': ('FINMIENTRAS', 123),
}

# Diccionario de operadores y simbolos especiales
# Cada operador tiene su PROPIO numero unico (sin duplicados)
OPERADORES = {
    # --- Delimitadores (500-503) ---
    ';':  ('PC',      500),
    ',':  ('COMA',    501),
    '(':  ('PAREN',   502),
    ')':  ('TESIS',   503),
    # --- Operador de asignacion (504) ---
    ':=': ('ASIG',    504),
    # --- Operadores aritmeticos (505-508) ---
    '+':  ('MAS',     505),
    '-':  ('MENOS',   506),
    '*':  ('MUL',     507),
    '/':  ('DIV',     508),
    # --- Operadores relacionales (509-514) ---
    '>':  ('MAYOR',   509),
    '<':  ('MENOR',   510),
    '>=': ('MAYIG',   511),
    '<=': ('MENIG',   512),
    '==': ('EQU',     513),
    '!=': ('DIF',     514),
}

# Conjunto de operadores de un solo caracter (para busqueda rapida)
OPERADORES_1CHAR = set(k for k in OPERADORES if len(k) == 1)

# Contador para identificadores (comienza en 600)
id_counter = 600

# Contador para constantes enteras (comienza en 700)
cte_counter = 700

# Contador para cadenas literales (comienza en 800)
cad_counter = 800


class AnalizadorLexico:
    """
    Clase principal del analizador lexico para el lenguaje PF2025.
    Realiza el analisis lexico completo del programa fuente y genera
    los archivos de salida: .dep, .tab y .tok
    """

    def __init__(self, archivo_entrada):
        """
        Constructor: inicializa el analizador con el archivo fuente.
        Args:
            archivo_entrada (str): Ruta del archivo progfte.txt
        """
        self.archivo_entrada = archivo_entrada
        self.lineas_originales = []     # Lineas del archivo original
        self.codigo_depurado = []       # Lineas sin comentarios ni espacios extra
        self.tabla_simbolos = []        # Lista de simbolos reconocidos
        self.lista_tokens = []          # Lista de tokens con referencia de linea
        self.errores = []               # Lista de errores lexicos encontrados
        self.lexemas_set = set()        # Conjunto para evitar duplicados en tabla
        # FIX #1: Mapa lexema -> ref para busqueda O(1) en vez de recorrer toda la tabla
        self.lexema_a_ref = {}          # Diccionario de referencia rapida por lexema

    # =========================================================================
    # METODO 1: Lectura del archivo fuente
    # =========================================================================
    def leer_archivo(self):
        """
        Lee el archivo fuente y almacena cada linea con su numero de renglon.
        Maneja errores de lectura de archivo.
        """
        try:
            with open(self.archivo_entrada, 'r', encoding='utf-8') as f:
                self.lineas_originales = f.readlines()
            print(f"[OK] Archivo leido: {self.archivo_entrada}")
            print(f"[OK] Total de lineas: {len(self.lineas_originales)}")
        except FileNotFoundError:
            print(f"[ERROR] No se encontro el archivo: {self.archivo_entrada}")
            exit(1)
        except Exception as e:
            print(f"[ERROR] Error al leer el archivo: {e}")
            exit(1)

    # =========================================================================
    # METODO 2: Depuracion del codigo (eliminacion de comentarios y limpieza)
    # =========================================================================
    def _limpiar_linea_fuera_cadenas(self, linea):
        """
        Limpia espacios/tabuladores en una linea respetando el contenido
        dentro de cadenas literales entre comillas dobles.
        FIX #2 y #5: Antes se aplicaba re.sub a toda la linea incluyendo cadenas,
        lo cual destruia el contenido de las cadenas literales.
        """
        resultado = []
        dentro_cadena = False
        for ch in linea:
            if ch == '"' and not dentro_cadena:
                dentro_cadena = True
                resultado.append(ch)
            elif ch == '"' and dentro_cadena:
                dentro_cadena = False
                resultado.append(ch)
            elif dentro_cadena:
                # Dentro de cadena: preservar todo tal cual
                resultado.append(ch)
            else:
                # Fuera de cadena: reemplazar tab por espacio
                if ch == '\t':
                    resultado.append(' ')
                else:
                    resultado.append(ch)

        nueva_linea = ''.join(resultado)

        # Reducir multiples espacios a uno solo, pero solo fuera de cadenas
        # Usamos un metodo seguro que respeta las comillas
        partes = []
        dentro = False
        buffer = ""
        for ch in nueva_linea:
            if ch == '"':
                if dentro:
                    buffer += ch
                    partes.append(buffer)
                    buffer = ""
                    dentro = False
                else:
                    if buffer:
                        # Limpiar espacios multiples en la parte fuera de cadena
                        buffer = re.sub(r' +', ' ', buffer)
                        partes.append(buffer)
                        buffer = ""
                    buffer = ch
                    dentro = True
            elif dentro:
                buffer += ch
            else:
                buffer += ch

        if buffer:
            buffer = re.sub(r' +', ' ', buffer)
            partes.append(buffer)

        nueva_linea = ''.join(partes)
        return nueva_linea

    def _normalizar_separadores_fuera_cadenas(self, linea):
        """Normaliza separadores solo fuera de cadenas literales."""
        def normalizar(segmento):
            segmento = re.sub(r' +;', ';', segmento)
            segmento = re.sub(r' +,', ',', segmento)
            segmento = re.sub(r' +\)', ')', segmento)
            return re.sub(r'\( +', '(', segmento)

        partes = []
        buffer = []
        dentro_cadena = False

        for ch in linea:
            if ch == '"':
                if dentro_cadena:
                    buffer.append(ch)
                    partes.append(''.join(buffer))
                    buffer = []
                    dentro_cadena = False
                else:
                    if buffer:
                        partes.append(normalizar(''.join(buffer)))
                        buffer = []
                    buffer.append(ch)
                    dentro_cadena = True
            else:
                buffer.append(ch)

        if buffer:
            contenido = ''.join(buffer)
            partes.append(contenido if dentro_cadena else normalizar(contenido))

        return ''.join(partes)

    def depurar_codigo(self):
        """Enmascara comentarios sin desplazar las coordenadas originales.

        El lexer usa lineas_lexicas; .dep es solamente una vista normalizada.
        Las columnas cuentan caracteres desde 1 (un tabulador cuenta como uno).
        """
        self.lineas_lexicas = []
        self.codigo_depurado = []
        self.errores = []
        inicio_comentario = None
        for renglon, original in enumerate(self.lineas_originales, 1):
            linea = original.rstrip('\r\n')
            salida = list(linea)
            cadena = False
            j = 0
            while j < len(linea):
                par = linea[j:j + 2]
                if inicio_comentario:
                    salida[j] = ' '
                    if par == '*/':
                        salida[j:j + 2] = [' ', ' ']
                        inicio_comentario = None
                        j += 2
                    else:
                        j += 1
                elif not cadena and par == '/*':
                    inicio_comentario = (renglon, j + 1)
                    salida[j:j + 2] = [' ', ' ']
                    j += 2
                else:
                    if linea[j] == '"':
                        cadena = not cadena
                    j += 1
            limpia = ''.join(salida)
            self.lineas_lexicas.append(limpia)
            self.codigo_depurado.append(self._normalizar_separadores_fuera_cadenas(
                self._limpiar_linea_fuera_cadenas(limpia)).strip())
        if inicio_comentario:
            renglon, columna = inicio_comentario
            self.errores.append({'linea': renglon, 'columna': columna,
                'lexema': '/*', 'descripcion': 'Comentario sin cierre: se esperaba */'})
        print(f"[OK] Codigo depurado generado ({len(self.codigo_depurado)} lineas)")

    # =========================================================================
    # METODO 3: Generacion del archivo depurado (.dep)
    # =========================================================================
    def generar_dep(self, ruta_salida):
        """
        Escribe el codigo depurado al archivo progfte.dep.
        Solo incluye lineas que no esten completamente vacias.
        Args:
            ruta_salida (str): Ruta del archivo .dep
        """
        with open(ruta_salida, 'w', encoding='utf-8') as f:
            for linea in self.codigo_depurado:
                if linea.strip():  # Solo escribir lineas no vacias
                    f.write(linea + '\n')
        print(f"[OK] Archivo depurado generado: {ruta_salida}")

    # =========================================================================
    # METODO AUXILIAR: Registrar simbolo en tabla
    # =========================================================================
    def _registrar_simbolo(self, lexema, token, ref):
        """
        Registra un simbolo en la tabla si no existe.
        FIX #1: Actualiza tambien el mapa lexema_a_ref para busqueda O(1).
        """
        if lexema not in self.lexemas_set:
            self.tabla_simbolos.append({
                'no': len(self.tabla_simbolos) + 1,
                'lexema': lexema,
                'token': token,
                'ref': ref
            })
            self.lexemas_set.add(lexema)
            self.lexema_a_ref[lexema] = ref

    def _obtener_ref(self, lexema):
        """Obtiene la referencia de un lexema ya registrado. O(1) con el mapa."""
        return self.lexema_a_ref.get(lexema, None)

    # =========================================================================
    # METODO 4: Analisis lexico principal
    # =========================================================================
    def analizar(self):
        """
        Realiza el analisis lexico sobre las lineas con posiciones originales.
        Para cada linea, identifica tokens, palabras reservadas,
        identificadores, constantes, cadenas, operadores y errores.
        Almacena resultados en tabla_simbolos, lista_tokens y errores.
        """
        global id_counter, cte_counter, cad_counter

        self.lista_tokens.clear()
        self.tabla_simbolos.clear()
        self.lexemas_set.clear()
        self.lexema_a_ref.clear()
        id_counter = 600
        cte_counter = 700
        cad_counter = 800

        for num_linea, linea in enumerate(self.lineas_lexicas, 1):
            if not linea.strip():
                continue  # Saltar lineas vacias

            pos = 0
            n = len(linea)

            while pos < n:
                # --- Ignorar espacios ---
                if linea[pos].isspace():
                    pos += 1
                    continue

                # --- Detectar cadenas literales entre comillas ---
                if linea[pos] == '"':
                    columna = pos + 1
                    pos += 1
                    lexema_cadena = ""
                    while pos < n and linea[pos] != '"':
                        lexema_cadena += linea[pos]
                        pos += 1
                    if pos < n and linea[pos] == '"':
                        pos += 1  # Consumir la comilla de cierre
                    else:
                        # Error: cadena sin comilla de cierre
                        self.errores.append({
                            'linea': num_linea,
                            'columna': columna,
                            'lexema': lexema_cadena,
                            'descripcion': f'Cadena sin comilla de cierre: "{lexema_cadena}'
                        })
                        continue

                    lexema_completo = '"' + lexema_cadena + '"'
                    # FIX #1: Obtener referencia correcta de la cadena
                    ref_existente = self._obtener_ref(lexema_completo)
                    if ref_existente is None:
                        ref_existente = cad_counter
                        self._registrar_simbolo(lexema_completo, 'CAD_LIT', ref_existente)
                        cad_counter += 1
                    self.lista_tokens.append({
                        'renglon': num_linea,
                        'columna': columna,
                        'lexema': lexema_completo,
                        'token': 'CAD_LIT',
                        'token_num': ref_existente,  # FIX: ref correcta, no cad_counter-1
                        'descripcion': 'Cadena literal'
                    })
                    continue

                # --- Detectar operadores de dos caracteres ---
                # Orden importa: verificar primero los de 2 chars antes que los de 1
                dos_chars_posibles = {
                    ':': '=', '>': '=', '<': '=', '=': '=', '!': '='
                }
                if pos + 1 < n and linea[pos] in dos_chars_posibles:
                    columna = pos + 1
                    par = linea[pos] + linea[pos + 1]
                    if par in OPERADORES:
                        token_info = OPERADORES[par]
                        self._registrar_simbolo(par, token_info[0], token_info[1])
                        self.lista_tokens.append({
                            'renglon': num_linea,
                            'columna': columna,
                            'lexema': par,
                            'token': token_info[0],
                            'token_num': token_info[1],
                            'descripcion': f'Operador {token_info[0]}'
                        })
                        pos += 2
                        continue

                # --- Detectar operadores de un caracter ---
                if linea[pos] in OPERADORES_1CHAR:
                    columna = pos + 1
                    lexema_op = linea[pos]
                    token_info = OPERADORES[lexema_op]
                    self._registrar_simbolo(lexema_op, token_info[0], token_info[1])
                    self.lista_tokens.append({
                        'renglon': num_linea,
                        'columna': columna,
                        'lexema': lexema_op,
                        'token': token_info[0],
                        'token_num': token_info[1],
                        'descripcion': f'Operador {token_info[0]}'
                    })
                    pos += 1
                    continue

                # --- Detectar numeros enteros (constantes) ---
                if linea[pos].isdigit():
                    columna = pos + 1
                    inicio_num = pos
                    while pos < n and linea[pos].isdigit():
                        pos += 1
                    lexema_num = linea[inicio_num:pos]
                    if pos < n and (linea[pos].isalpha() or linea[pos] == '_'):
                        while pos < n and (linea[pos].isalnum() or linea[pos] == '_'):
                            pos += 1
                        self.errores.append({'linea': num_linea, 'columna': columna,
                            'lexema': linea[inicio_num:pos],
                            'descripcion': 'Identificador no valido: debe iniciar con letra'})
                        continue
                    # FIX #1: Obtener referencia correcta usando mapa O(1)
                    ref_existente = self._obtener_ref(lexema_num)
                    if ref_existente is None:
                        ref_existente = cte_counter
                        self._registrar_simbolo(lexema_num, 'CENT', ref_existente)
                        cte_counter += 1
                    self.lista_tokens.append({
                        'renglon': num_linea,
                        'columna': columna,
                        'lexema': lexema_num,
                        'token': 'CENT',
                        'token_num': ref_existente,
                        'descripcion': 'Constante entera'
                    })
                    continue

                # --- Detectar identificadores y palabras reservadas ---
                # FIX #3: Los identificadores SOLO pueden iniciar con letra (a-z, A-Z)
                # El guion bajo '_' NO es valido como primer caracter segun la ER del
                # lenguaje PF2025: id = letra(letra|digito)*
                if linea[pos].isalpha():
                    columna = pos + 1
                    inicio_id = pos
                    while pos < n and (linea[pos].isalnum() or linea[pos] == '_'):
                        pos += 1
                    lexema_id = linea[inicio_id:pos]

                    # FIX #6: Detectar caracteres invalidos pegados al identificador
                    # Ejemplo: nombre@Usuario → debe ser UN SOLO error, no dividirse
                    if pos < n and not linea[pos].isspace():
                        ch = linea[pos]
                        # Caracteres que pueden seguir a un identificador sin espacio
                        # (operadores, delimitadores, apertura de cadena)
                        seguidores_validos = set('()+-*/><=!;,\":')
                        if ch not in seguidores_validos:
                            # Caracter invalido pegado → consumir todo hasta el proximo
                            # espacio o delimitador y reportar como UN SOLO error
                            while (pos < n
                                   and not linea[pos].isspace()
                                   and linea[pos] not in seguidores_validos):
                                pos += 1
                            lexema_completo = linea[inicio_id:pos]
                            self.errores.append({
                                'linea': num_linea,
                                'columna': columna,
                                'lexema': lexema_completo,
                                'descripcion': f'Identificador no valido: {lexema_completo} (contiene caracteres no permitidos)'
                            })
                            continue

                    if '_' in lexema_id:
                        self.errores.append({'linea': num_linea, 'columna': columna,
                            'lexema': lexema_id,
                            'descripcion': f'Identificador no valido: {lexema_id} (no se permite _) '})
                        continue

                    # Verificar si es palabra reservada
                    if lexema_id in PALABRAS_RESERVADAS:
                        token_info = PALABRAS_RESERVADAS[lexema_id]
                        self._registrar_simbolo(lexema_id, token_info[0], token_info[1])
                        self.lista_tokens.append({
                            'renglon': num_linea,
                            'columna': columna,
                            'lexema': lexema_id,
                            'token': token_info[0],
                            'token_num': token_info[1],
                            'descripcion': f'Palabra reservada ({token_info[0]})'
                        })
                    else:
                        # Identificador valido (ya verificamos que inicia con letra)
                        ref_existente = self._obtener_ref(lexema_id)
                        if ref_existente is None:
                            ref_existente = id_counter
                            self._registrar_simbolo(lexema_id, 'id', ref_existente)
                            id_counter += 1
                        self.lista_tokens.append({
                            'renglon': num_linea,
                            'columna': columna,
                            'lexema': lexema_id,
                            'token': 'id',
                            'token_num': ref_existente,
                            'descripcion': 'Identificador'
                        })
                    continue

                # --- Identificador invalido (inicia con guion bajo) ---
                # FIX #3 mejorado: Si el caracter es _ seguido de alfanumericos,
                # consumir el lexema completo y reportarlo como un solo error
                if linea[pos] == '_' and pos + 1 < n and (linea[pos + 1].isalnum() or linea[pos + 1] == '_'):
                    columna = pos + 1
                    inicio_id = pos
                    while pos < n and (linea[pos].isalnum() or linea[pos] == '_'):
                        pos += 1
                    lexema_id = linea[inicio_id:pos]
                    self.errores.append({
                        'linea': num_linea,
                        'columna': columna,
                        'lexema': lexema_id,
                        'descripcion': f'Token identificador no valido: {lexema_id} (los identificadores deben iniciar con letra)'
                    })
                    continue

                # --- Caracter no identificado (error lexico) ---
                columna = pos + 1
                self.errores.append({
                    'linea': num_linea,
                    'columna': columna,
                    'lexema': linea[pos],
                    'descripcion': f'Simbolo no identificado: {linea[pos]} (posible error)'
                })
                pos += 1

        print(f"[OK] Analisis lexico completado")
        print(f"[OK] Tokens encontrados: {len(self.lista_tokens)}")
        print(f"[OK] Simbolos en tabla: {len(self.tabla_simbolos)}")
        print(f"[OK] Errores lexicos: {len(self.errores)}")

    # =========================================================================
    # METODO 5: Generacion de la tabla de simbolos (.tab)
    # =========================================================================
    def generar_tab(self, ruta_salida):
        """
        Genera el archivo de tabla de simbolos progfte.tab.
        Formato: No | LEXEMA | TOKEN | REF
        Args:
            ruta_salida (str): Ruta del archivo .tab
        """
        with open(ruta_salida, 'w', encoding='utf-8') as f:
            f.write("=" * 60 + "\n")
            f.write("        TABLA DE SIMBOLOS - ANALIZADOR LEXICO PF2025\n")
            f.write("=" * 60 + "\n")
            f.write(f"{'No':<6} {'LEXEMA':<25} {'TOKEN':<15} {'REF':<6}\n")
            f.write("-" * 60 + "\n")
            for sim in self.tabla_simbolos:
                f.write(f"{sim['no']:<6} {sim['lexema']:<25} {sim['token']:<15} {sim['ref']:<6}\n")
            f.write("=" * 60 + "\n")
            f.write(f"Total de simbolos: {len(self.tabla_simbolos)}\n")
        print(f"[OK] Tabla de simbolos generada: {ruta_salida}")

    # =========================================================================
    # METODO 6: Generacion de la lista de tokens (.tok)
    # =========================================================================
    def generar_tok(self, ruta_salida, errores_semanticos=None):
        """
        Genera el archivo de lista de tokens progfte.tok.
        Incluye todos los tokens encontrados con su renglon de referencia,
        asi como la lista unificada de errores (lexicos y semanticos).
        Args:
            ruta_salida (str): Ruta del archivo .tok
            errores_semanticos (list): Errores del analizador semantico
        """
        errores = _errores_unificados(self.errores, errores_semanticos or [])
        with open(ruta_salida, 'w', encoding='utf-8') as f:
            f.write("=" * 70 + "\n")
            f.write("     LISTA DE LEXEMAS Y TOKENS - ANALIZADOR LEXICO PF2025\n")
            f.write("=" * 70 + "\n\n")

            f.write("--- TOKENS RECONOCIDOS ---\n")
            f.write("-" * 70 + "\n")
            for tok in self.lista_tokens:
                f.write(f"Renglon: {tok['renglon']}, Lexema: {tok['lexema']}, "
                        f"Token: {tok['token_num']} {tok['token']}\n")

            f.write("\n" + "=" * 70 + "\n")
            f.write("--- ERRORES ---\n")
            f.write("-" * 70 + "\n")
            if errores:
                for err in errores:
                    f.write(_formatear_error(err) + '\n')
            else:
                f.write("No se encontraron errores.\n")

            f.write("\n" + "=" * 70 + "\n")
            f.write(f"Total de tokens: {len(self.lista_tokens)}\n")
            f.write(f"Total de errores: {len(errores)}\n")
        print(f"[OK] Lista de tokens generada: {ruta_salida}")

    # =========================================================================
    # METODO 7: Mostrar resultados en consola
    # =========================================================================
    def mostrar_resultados(self):
        """
        Muestra en consola los resultados del analisis lexico:
        tabla de simbolos y lista de tokens.
        """
        print("\n" + "=" * 60)
        print("           TABLA DE SIMBOLOS")
        print("=" * 60)
        print(f"{'No':<6} {'LEXEMA':<25} {'TOKEN':<15} {'REF':<6}")
        print("-" * 60)
        for sim in self.tabla_simbolos:
            print(f"{sim['no']:<6} {sim['lexema']:<25} {sim['token']:<15} {sim['ref']:<6}")
        print("=" * 60)

        print("\n" + "=" * 70)
        print("           LISTA DE TOKENS")
        print("=" * 70)
        for tok in self.lista_tokens:
            print(f"Renglon: {tok['renglon']}, Lexema: {tok['lexema']}, "
                  f"Token: {tok['token_num']} {tok['token']}")
        print("=" * 70)


# ===========================================================================
# ANALIZADOR SEMANTICO - LENGUAJE PF2025
# ===========================================================================

class AnalizadorSemantico:
    """Parser descendente: construye AST y comprueba tipos en una pasada.

    PF2025 declara variables exclusivamente en el bloque global `decl`.
    Cada primario apila un nodo tipado; cada operador reduce sus operandos.
    La sentencia consume el resultado, dejando la pila vacia.
    """
    TIPOS = {'ENT': 'ent', 'CAD': 'cad', 'BOOL': 'bool'}
    PRECEDENCIA = {'O': 1, 'Y': 2, 'EQU': 4, 'DIF': 4, 'MAYOR': 4,
                  'MENOR': 4, 'MAYIG': 4, 'MENIG': 4, 'MAS': 5,
                  'MENOS': 5, 'MUL': 6, 'DIV': 6}
    CIERRES = {'FIN', 'FINSI', 'SINO', 'FINMIENTRAS'}

    def __init__(self, lista_tokens, errores_lexicos):
        self.tokens = lista_tokens
        self.errores_lexicos = errores_lexicos
        self.lineas_con_error_lexico = {e['linea'] for e in errores_lexicos}
        self.pos = 0
        self.errores = []
        self.variables = {}
        self.tabla_simbolos = {}  # tipo, ambito y coordenadas de declaracion
        self.pila_semantica = []
        self.ast_sentencias = []
        self.ast = None

    def _actual(self):
        if self.pos < len(self.tokens):
            return self.tokens[self.pos]
        ultimo = self.tokens[-1] if self.tokens else {'renglon': 1, 'columna': 1, 'lexema': ''}
        return {'token': 'EOF', 'lexema': '', 'renglon': ultimo['renglon'],
                'columna': ultimo['columna'] + len(ultimo['lexema'])}

    def _tomar(self):
        tok = self._actual()
        if tok['token'] != 'EOF':
            self.pos += 1
        return tok

    def _aceptar(self, tipo):
        if self._actual()['token'] == tipo:
            return self._tomar()
        return None

    def _error(self, tok, clase, descripcion, esperado=None, obtenido=None, fase='Semantico'):
        self.errores.append({'renglon': tok['renglon'], 'columna': tok['columna'],
            'fase': fase, 'tipo_error': clase, 'tipo_esperado': esperado,
            'tipo_obtenido': obtenido,
            'tipo_dato': f"esperado: {esperado or 'no aplica'}; obtenido: {obtenido or 'desconocido'}",
            'descripcion': descripcion})

    def _esperar(self, tipo):
        tok = self._aceptar(tipo)
        if tok:
            return tok
        self._error(self._actual(), 'Sintaxis invalida', f'Se esperaba {tipo}',
                    fase='Sintactico')
        return self._actual()

    def _nodo(self, clase, tok, tipo=None, **datos):
        return dict(clase=clase, lexema=tok['lexema'], renglon=tok['renglon'],
                    columna=tok['columna'], tipo=tipo, **datos)

    def _tipo_variable(self, tok):
        simbolo = self.tabla_simbolos.get(tok['lexema'])
        if simbolo is None:
            self._error(tok, 'Variable no declarada',
                        f"Variable no declarada: {tok['lexema']}", obtenido='desconocido')
            return None
        return simbolo['tipo']

    def _comprobar(self, tok, esperado, obtenido, clase):
        # None propaga un error previo sin generar incompatibilidades en cascada.
        if obtenido is not None and obtenido != esperado:
            self._error(tok, clase, f'Se esperaba {esperado}, se obtuvo {obtenido}',
                        esperado, obtenido)

    def analizar(self):
        cabecera = self._esperar('PROG')
        nombre = self._esperar('id')
        declaraciones = []
        if self._aceptar('DECL'):
            while self._actual()['token'] not in {'INICIO', 'FIN', 'EOF'}:
                inicio = self.pos
                tipo_tok = self._tomar()
                if tipo_tok['token'] not in self.TIPOS:
                    self._error(tipo_tok, 'Declaracion invalida', 'Se esperaba Ent, cad o Bool', fase='Sintactico')
                    self._recuperar()
                    continue
                tipo = self.TIPOS[tipo_tok['token']]
                # Una declaracion lexicamente invalida no incorpora variables parciales.
                fin = self.pos
                while fin < len(self.tokens) and self.tokens[fin]['token'] not in {'PC', 'INICIO', 'FIN'}:
                    fin += 1
                tramo = self.tokens[inicio:min(fin + 1, len(self.tokens))]
                if any(t['renglon'] in self.lineas_con_error_lexico for t in tramo):
                    self.pos = fin
                    self._aceptar('PC')
                    continue
                while True:
                    if self._actual()['token'] != 'id':
                        self._esperar('id')
                        self._recuperar()
                        break
                    tok = self._tomar()
                    nombre_var = tok['lexema']
                    if nombre_var in self.tabla_simbolos:
                        self._error(tok, 'Variable declarada 2 veces',
                            f'Variable declarada 2 veces: {nombre_var}',
                            self.tabla_simbolos[nombre_var]['tipo'], tipo)
                    else:
                        self.variables[nombre_var] = tipo
                        self.tabla_simbolos[nombre_var] = dict(tipo=tipo, ambito='global',
                            renglon=tok['renglon'], columna=tok['columna'], valor=None)
                    declaraciones.append(self._nodo('Declaracion', tok, tipo, ambito='global'))
                    if not self._aceptar('COMA'):
                        self._esperar('PC')
                        break
        self._esperar('INICIO')
        self.ast_sentencias = self._bloque({'FIN'})
        self._esperar('FIN')
        if self._actual()['token'] != 'EOF':
            self._error(self._actual(), 'Sintaxis invalida', 'Contenido despues de fin', fase='Sintactico')
        self.ast = self._nodo('Programa', cabecera, nombre=nombre['lexema'],
                             declaraciones=declaraciones, cuerpo=self.ast_sentencias)
        print(f'[OK] Variables declaradas: {len(self.variables)}')
        print(f'[OK] Errores de analisis sintactico/semantico: {len(self.errores)}')
        return self.errores

    def _recuperar(self):
        while self._actual()['token'] not in self.CIERRES | {'PC', 'EOF', 'INICIO'}:
            self._tomar()
        self._aceptar('PC')

    def _bloque(self, cierres):
        nodos = []
        while self._actual()['token'] not in cierres | self.CIERRES | {'EOF'}:
            inicio = self.pos
            nodo = self._sentencia()
            if nodo:
                nodos.append(nodo)
            if self.pos == inicio:  # Garantiza progreso incluso en entradas invalidas.
                self._tomar()
        return nodos

    def _sentencia(self):
        tok = self._tomar()
        clase = tok['token']
        if clase == 'id':
            tipo = self._tipo_variable(tok)
            self._esperar('ASIG')
            expr = self._expresion()
            if tipo is not None:
                self._comprobar(tok, tipo, expr['tipo'], 'Asignacion incompatible')
                # Propagacion de constantes: registra el valor estatico de la expresion.
                self.tabla_simbolos[tok['lexema']]['valor'] = self._valor_constante(expr)
            self._esperar('PC')
            return self._nodo('Asignacion', tok, tipo, expresion=expr)
        if clase in {'LEERDIG', 'LEERCAD', 'IMPDIG', 'IMPCAD', 'IMPBOOL'}:
            self._esperar('PAREN')
            arg_tok = self._actual()
            expr = self._expresion()
            if clase in {'LEERDIG', 'LEERCAD'}:
                esperado = 'ent' if clase == 'LEERDIG' else 'cad'
                if expr['clase'] != 'Variable':
                    self._error(arg_tok, 'Argumento de lectura invalido',
                        'La lectura requiere una variable, no una expresion o literal', esperado, expr['tipo'])
                else:
                    self._comprobar(arg_tok, esperado, expr['tipo'], 'Tipo incompatible en lectura')
                    simbolo = self.tabla_simbolos.get(expr['lexema'])
                    if simbolo is not None:
                        simbolo['valor'] = None  # el dato llega en ejecucion
            elif clase == 'IMPCAD':
                self._comprobar(arg_tok, 'cad', expr['tipo'], 'Tipo incompatible en impresion')
            # impdig e impBool: se analiza el argumento, sin exigir un tipo particular.
            self._esperar('TESIS')
            self._esperar('PC')
            return self._nodo('Llamada', tok, argumento=expr)
        if clase in {'SI', 'MIENTRAS'}:
            expr = self._expresion()
            self._comprobar(tok, 'bool', expr['tipo'], 'Condicion incompatible')
            self._esperar('ENTONCES' if clase == 'SI' else 'HACER')
            cierre = 'FINSI' if clase == 'SI' else 'FINMIENTRAS'
            valores_previos = {n: s.get('valor') for n, s in self.tabla_simbolos.items()}
            cuerpo = self._bloque({cierre, 'SINO'} if clase == 'SI' else {cierre})
            alternativo = []
            if clase == 'SI' and self._aceptar('SINO'):
                alternativo = self._bloque({'FINSI'})
            self._esperar(cierre)
            self._aceptar('PC')
            # Una asignacion condicional no garantiza su valor al salir del bloque.
            for nombre, previo in valores_previos.items():
                if self.tabla_simbolos[nombre].get('valor') != previo:
                    self.tabla_simbolos[nombre]['valor'] = None
            return self._nodo('Si' if clase == 'SI' else 'Mientras', tok,
                condicion=expr, cuerpo=cuerpo, alternativo=alternativo)
        self._error(tok, 'Sentencia invalida', f"Sentencia inesperada: {tok['lexema']}", fase='Sintactico')
        self._recuperar()
        return self._nodo('Error', tok)

    def _expresion(self):
        base = len(self.pila_semantica)
        self._subexpresion(1)
        resultado = self.pila_semantica.pop()
        assert len(self.pila_semantica) == base, 'Pila semantica desbalanceada'
        return resultado

    def _apilar_expresion(self, nodo):
        """Anota el valor estatico del nodo y lo apila en la pila semantica."""
        nodo['valor'] = self._valor_constante(nodo)
        self.pila_semantica.append(nodo)

    def _subexpresion(self, minimo):
        tok = self._actual()
        clase = tok['token']
        if clase in {'NO', 'MENOS'}:
            self._tomar()
            self._subexpresion(3 if clase == 'NO' else 7)
            self._reducir(tok, 1)
        elif clase == 'PAREN':
            self._tomar()
            self._subexpresion(1)
            self._esperar('TESIS')
            hijo = self.pila_semantica.pop()
            self._apilar_expresion(self._nodo('Grupo', tok, hijo['tipo'], expresion=hijo))
        elif clase in {'id', 'CENT', 'CAD_LIT', 'VERDADERO', 'FALSO'}:
            self._tomar()
            tipo = self._tipo_variable(tok) if clase == 'id' else {
                'CENT': 'ent', 'CAD_LIT': 'cad', 'VERDADERO': 'bool', 'FALSO': 'bool'}[clase]
            self._apilar_expresion(self._nodo('Variable' if clase == 'id' else 'Literal', tok, tipo))
        else:
            self._error(tok, 'Expresion incompleta', 'Se esperaba un operando', fase='Sintactico')
            self._apilar_expresion(self._nodo('Error', tok))
        relacional = False
        while self.PRECEDENCIA.get(self._actual()['token'], 0) >= minimo:
            op = self._tomar()
            prioridad = self.PRECEDENCIA[op['token']]
            if prioridad == 4 and relacional:
                self._error(op, 'Comparacion encadenada', 'Use y/o para combinar comparaciones', fase='Sintactico')
            relacional = relacional or prioridad == 4
            self._subexpresion(prioridad + 1)
            self._reducir(op, 2)

    def _valor_constante(self, nodo):
        """Valor entero estatico de un nodo; None si depende de datos desconocidos o ya contiene un error."""
        if nodo['clase'] == 'Literal' and nodo['tipo'] == 'ent':
            return int(nodo['lexema'])
        if nodo['clase'] == 'Variable':
            simbolo = self.tabla_simbolos.get(nodo['lexema'])
            return simbolo.get('valor') if simbolo else None
        if nodo['clase'] == 'Grupo':
            return self._valor_constante(nodo['expresion'])
        if nodo['clase'] == 'Unario' and nodo['lexema'] == '-':
            valor = self._valor_constante(nodo['hijos'][0])
            return None if valor is None else -valor
        if nodo['clase'] == 'Binario' and nodo['lexema'] in ('+', '-', '*', '/'):
            izquierda = self._valor_constante(nodo['hijos'][0])
            derecha = self._valor_constante(nodo['hijos'][1])
            if izquierda is None or derecha is None:
                return None
            if nodo['lexema'] == '+':
                return izquierda + derecha
            if nodo['lexema'] == '-':
                return izquierda - derecha
            if nodo['lexema'] == '*':
                return izquierda * derecha
            if derecha == 0:  # division por cero interna ya reportada
                return None
            return izquierda // derecha
        return None

    def _reducir(self, op, aridad):
        """Consume operandos reales de la pila y apila el AST tipado resultante."""
        hijos = [self.pila_semantica.pop() for _ in range(aridad)][::-1]
        tipos = [h['tipo'] for h in hijos]
        clase = op['token']
        esperado = 'bool' if clase in {'Y', 'O', 'NO'} else 'ent'
        igualdad = clase in {'EQU', 'DIF'}
        resultado = None
        if all(t is not None for t in tipos):
            valido = len(set(tipos)) == 1 if igualdad else all(t == esperado for t in tipos)
            if valido:
                resultado = 'bool' if igualdad or clase in {'Y', 'O', 'NO', 'MAYOR', 'MENOR', 'MAYIG', 'MENIG'} else 'ent'
            else:
                self._error(op, 'Operandos incompatibles', f"Operandos invalidos para {op['lexema']}",
                    'mismo tipo' if igualdad else '/'.join([esperado] * aridad), '/'.join(tipos))
        if clase == 'DIV' and self._valor_constante(hijos[1]) == 0:
            self._error(op, 'Division por cero', 'Division por cero: no se puede dividir entre cero',
                        'divisor distinto de cero', '0')
        self._apilar_expresion(self._nodo('Unario' if aridad == 1 else 'Binario',
                                        op, resultado, hijos=hijos))

    def generar_sem(self, ruta_salida):
        errores = _errores_unificados(self.errores_lexicos, self.errores)
        with open(ruta_salida, 'w', encoding='utf-8') as f:
            f.write('ANALISIS SEMANTICO PF2025\n\n--- TABLA DE SIMBOLOS SEMANTICA ---\n')
            for nombre, simbolo in self.tabla_simbolos.items():
                valor = 'desconocido' if simbolo.get('valor') is None else simbolo['valor']
                f.write(f"Variable: {nombre}, Tipo: {simbolo['tipo']}, Ambito: {simbolo['ambito']}, "
                        f"Declaracion: {simbolo['renglon']}:{simbolo['columna']}, Valor: {valor}\n")
            f.write(f'Total de variables declaradas: {len(self.variables)}\n\n--- ERRORES ---\n')
            for error in errores:
                f.write(_formatear_error(error) + '\n')
            if not errores:
                f.write('No se encontraron errores.\n')
            f.write(f'Total de errores: {len(errores)}\n')
        # AST anotado, serializable y revisable para la entrega.
        with open(os.path.splitext(ruta_salida)[0] + '.ast.json', 'w', encoding='utf-8') as f:
            json.dump(self.ast, f, ensure_ascii=False, indent=2)


# ===========================================================================
# GENERADOR DE CODIGO INTERMEDIO - LENGUAJE PF2025
# ===========================================================================

class GeneradorCodigoIntermedio:
    """Traduce el AST anotado a codigo de tres direcciones y cuadruplos.

    Direcciones del lenguaje:
      - nombre: variable declarada en PF2025.
      - constante: entero, cadena o booleano literal.
      - temporal: valor generado por el compilador (t1, t2, ...).
      - etiqueta: destino de salto (L1, L2, ...).

    Instrucciones emitidas:
      x = y op z, x = op y, x = y, goto L, if x goto L,
      ifFalse x goto L, if x relop y goto L, param x y call f, n.
    """

    RELACIONALES = ('==', '!=', '>', '<', '>=', '<=')
    OPS_SALTO_RELACIONAL = {'if==', 'if!=', 'if>', 'if<', 'if>=', 'if<='}

    def __init__(self, ast):
        self.ast = ast if isinstance(ast, dict) else {}
        self.cuadruplos = []
        self.direcciones = {}       # valor -> nombre/constante/temporal/etiqueta
        declaraciones = self.ast.get('declaraciones') or []
        self.declarados = {d.get('lexema') for d in declaraciones
                           if isinstance(d, dict) and d.get('lexema')}
        self.contador_temp = 0
        self.contador_etiqueta = 0
        self.renglon = 1
        self.nombre_programa = self.ast.get('nombre') or '(sin nombre)'

    # ------------------------------------------------------------------
    # Direcciones y emision de cuadruplos
    # ------------------------------------------------------------------
    def _nuevo_temp(self):
        """Genera un temporal que no choque con una variable declarada."""
        while True:
            self.contador_temp += 1
            nombre = f't{self.contador_temp}'
            if nombre not in self.declarados:
                self.direcciones.setdefault(nombre, 'temporal')
                return nombre

    def _nueva_etiqueta(self):
        """Genera una etiqueta que no choque con una variable declarada."""
        while True:
            self.contador_etiqueta += 1
            nombre = f'L{self.contador_etiqueta}'
            if nombre not in self.declarados:
                self.direcciones.setdefault(nombre, 'etiqueta')
                return nombre

    def _tipo_direccion(self, valor):
        if valor in self.direcciones:
            return self.direcciones[valor]
        if valor in self.declarados:
            return 'nombre'
        if re.fullmatch(r'-?\d+', valor) or valor in ('verdadero', 'falso'):
            return 'constante'
        if len(valor) >= 2 and valor.startswith('"') and valor.endswith('"'):
            return 'constante'
        return 'nombre'

    def _emitir(self, op, arg1=None, arg2=None, resultado=None):
        """Agrega un cuadruplo y registra las direcciones que utiliza."""
        cuadruplo = {
            'numero': len(self.cuadruplos) + 1,
            'op': op,
            'arg1': arg1,
            'arg2': arg2,
            'resultado': resultado,
            'renglon': self.renglon,
        }
        self.cuadruplos.append(cuadruplo)
        valores = (arg1, resultado) if op == 'call' else (arg1, arg2, resultado)
        for valor in valores:
            if valor is not None:
                self.direcciones.setdefault(valor, self._tipo_direccion(valor))
        return cuadruplo

    # ------------------------------------------------------------------
    # Recorrido del AST
    # ------------------------------------------------------------------
    def generar(self):
        """Recorre las sentencias del programa y construye los cuadruplos."""
        for sentencia in self.ast.get('cuerpo') or []:
            self._sentencia(sentencia)
        self._renumerar_etiquetas()
        return self.cuadruplos

    def _renumerar_etiquetas(self):
        """Numera las etiquetas en el orden en que se definen en el listado."""
        definidas = []
        for cuadruplo in self.cuadruplos:
            if (cuadruplo['op'] == 'label'
                    and cuadruplo['resultado'] not in definidas):
                definidas.append(cuadruplo['resultado'])
        if not definidas:
            return

        mapa = {}
        numero = 0
        for vieja in definidas:
            while True:
                numero += 1
                nueva = f'L{numero}'
                if nueva not in self.declarados:
                    break
            mapa[vieja] = nueva

        # Se construye una lista nueva para que un intercambio de nombres
        # (por ejemplo, L2 -> L1 y L1 -> L2) no se aplique dos veces.
        nuevos = []
        for cuadruplo in self.cuadruplos:
            copia = dict(cuadruplo)
            for campo in ('arg1', 'arg2', 'resultado'):
                if copia.get(campo) in mapa:
                    copia[campo] = mapa[copia[campo]]
            nuevos.append(copia)
        self.cuadruplos = nuevos

        nuevas_direcciones = {valor: clase
                              for valor, clase in self.direcciones.items()
                              if clase != 'etiqueta'}
        for vieja in definidas:
            nuevas_direcciones[mapa[vieja]] = 'etiqueta'
        self.direcciones = nuevas_direcciones
        self.contador_etiqueta = len(definidas)

    def _sentencia(self, nodo):
        if not isinstance(nodo, dict):
            return
        self.renglon = nodo.get('renglon') or self.renglon
        clase = nodo.get('clase')
        if clase == 'Asignacion':
            self._asignacion(nodo)
        elif clase == 'Llamada':
            self._llamada(nodo)
        elif clase == 'Si':
            self._si(nodo)
        elif clase == 'Mientras':
            self._mientras(nodo)
        # Declaracion y Error no producen instrucciones ejecutables.

    def _asignacion(self, nodo):
        destino = nodo.get('lexema')
        valor = self._expresion(nodo.get('expresion'))
        if destino:
            self._emitir('=', valor, None, destino)

    def _llamada(self, nodo):
        """Las funciones de E/S se traducen como llamada con un parametro."""
        nombre = nodo.get('lexema') or 'desconocida'
        valor = self._expresion(nodo.get('argumento'))
        self._emitir('param', valor, None, None)
        self._emitir('call', nombre, '1', None)

    def _si(self, nodo):
        renglon = nodo.get('renglon') or self.renglon
        self.renglon = renglon
        ltrue = self._nueva_etiqueta()
        lfalse = self._nueva_etiqueta()
        cuerpo = nodo.get('cuerpo') or []
        alternativo = nodo.get('alternativo') or []
        lend = self._nueva_etiqueta() if alternativo else None

        self._condicion(nodo.get('condicion'), ltrue, lfalse)
        self._emitir('label', None, None, ltrue)
        for sentencia in cuerpo:
            self._sentencia(sentencia)

        if alternativo:
            self.renglon = renglon
            self._emitir('goto', None, None, lend)
            self._emitir('label', None, None, lfalse)
            for sentencia in alternativo:
                self._sentencia(sentencia)
            self.renglon = renglon
            self._emitir('label', None, None, lend)
        else:
            self.renglon = renglon
            self._emitir('label', None, None, lfalse)

    def _mientras(self, nodo):
        renglon = nodo.get('renglon') or self.renglon
        self.renglon = renglon
        linicio = self._nueva_etiqueta()
        lcuerpo = self._nueva_etiqueta()
        lfin = self._nueva_etiqueta()

        self._emitir('label', None, None, linicio)
        self._condicion(nodo.get('condicion'), lcuerpo, lfin)
        self._emitir('label', None, None, lcuerpo)
        for sentencia in nodo.get('cuerpo') or []:
            self._sentencia(sentencia)
        self.renglon = renglon
        self._emitir('goto', None, None, linicio)
        self._emitir('label', None, None, lfin)

    # ------------------------------------------------------------------
    # Expresiones: producen una direccion con el valor del subarbol
    # ------------------------------------------------------------------
    def _expresion(self, nodo):
        if not isinstance(nodo, dict):
            return '0'  # neutraliza un subarbol ya reportado como error
        clase = nodo.get('clase')

        if clase in ('Literal', 'Variable'):
            return nodo.get('lexema', '0')
        if clase == 'Grupo':
            return self._expresion(nodo.get('expresion'))
        if clase == 'Unario':
            if nodo.get('lexema') == 'no':
                return self._materializar(nodo)
            operando = self._expresion((nodo.get('hijos') or [None])[0])
            temporal = self._nuevo_temp()
            self._emitir('uminus', operando, None, temporal)
            return temporal
        if clase == 'Binario':
            operador = nodo.get('lexema', '+')
            if operador in ('y', 'o'):
                return self._materializar(nodo)
            hijos = (nodo.get('hijos') or []) + [None, None]
            izquierda = self._expresion(hijos[0])
            derecha = self._expresion(hijos[1])
            temporal = self._nuevo_temp()
            self._emitir(operador, izquierda, derecha, temporal)
            return temporal
        return '0'

    def _materializar(self, nodo):
        """Convierte una condicion booleana en un temporal con 1 o 0."""
        temporal = self._nuevo_temp()
        ltrue = self._nueva_etiqueta()
        lfalse = self._nueva_etiqueta()
        lfin = self._nueva_etiqueta()
        self._condicion(nodo, ltrue, lfalse)
        self._emitir('label', None, None, ltrue)
        self._emitir('=', '1', None, temporal)
        self._emitir('goto', None, None, lfin)
        self._emitir('label', None, None, lfalse)
        self._emitir('=', '0', None, temporal)
        self._emitir('label', None, None, lfin)
        return temporal

    # ------------------------------------------------------------------
    # Condiciones: usan saltos y corto circuito para y / o / no
    # ------------------------------------------------------------------
    def _condicion(self, nodo, ltrue, lfalse):
        if not isinstance(nodo, dict):
            self._emitir('goto', None, None, lfalse)
            return

        clase = nodo.get('clase')
        lexema = nodo.get('lexema')
        hijos = (nodo.get('hijos') or []) + [None, None]

        if clase == 'Grupo':
            self._condicion(nodo.get('expresion'), ltrue, lfalse)
        elif clase == 'Unario' and lexema == 'no':
            # La negacion de un valor simple se traduce con ifFalse.
            if isinstance(hijos[0], dict) and hijos[0].get('clase') != 'Binario':
                valor = self._expresion(hijos[0])
                self._emitir('ifFalse', valor, None, ltrue)
                self._emitir('goto', None, None, lfalse)
            else:
                self._condicion(hijos[0], lfalse, ltrue)
        elif clase == 'Binario' and lexema == 'y':
            lmid = self._nueva_etiqueta()
            self._condicion(hijos[0], lmid, lfalse)
            self._emitir('label', None, None, lmid)
            self._condicion(hijos[1], ltrue, lfalse)
        elif clase == 'Binario' and lexema == 'o':
            lmid = self._nueva_etiqueta()
            self._condicion(hijos[0], ltrue, lmid)
            self._emitir('label', None, None, lmid)
            self._condicion(hijos[1], ltrue, lfalse)
        elif clase == 'Binario' and lexema in self.RELACIONALES:
            izquierda = self._expresion(hijos[0])
            derecha = self._expresion(hijos[1])
            self._emitir('if' + lexema, izquierda, derecha, ltrue)
            self._emitir('goto', None, None, lfalse)
        else:
            valor = self._expresion(nodo)
            self._emitir('if', valor, None, ltrue)
            self._emitir('goto', None, None, lfalse)

    # ------------------------------------------------------------------
    # Representacion textual y archivos de salida
    # ------------------------------------------------------------------
    def _texto_tac(self, cuadruplo):
        op = cuadruplo['op']
        arg1 = cuadruplo['arg1']
        arg2 = cuadruplo['arg2']
        resultado = cuadruplo['resultado']

        if op == 'label':
            return f'{resultado}:'
        if op == 'goto':
            return f'goto {resultado}'
        if op == 'if':
            return f'if {arg1} goto {resultado}'
        if op == 'ifFalse':
            return f'ifFalse {arg1} goto {resultado}'
        if op in self.OPS_SALTO_RELACIONAL:
            return f'if {arg1} {op[2:]} {arg2} goto {resultado}'
        if op == '=':
            return f'{resultado} = {arg1}'
        if op == 'uminus':
            return f'{resultado} = -{arg1}'
        if op == 'param':
            return f'param {arg1}'
        if op == 'call':
            return f'call {arg1}, {arg2}'
        return f'{resultado} = {arg1} {op} {arg2}'

    @staticmethod
    def _mostrar(valor):
        return '-' if valor is None else str(valor)

    def generar_ic(self, ruta_salida):
        """Escribe el listado legible de codigo de tres direcciones."""
        temporales = [valor for valor, clase in self.direcciones.items()
                      if clase == 'temporal']
        etiquetas = [valor for valor, clase in self.direcciones.items()
                     if clase == 'etiqueta']
        with open(ruta_salida, 'w', encoding='utf-8') as f:
            f.write("=" * 78 + "\n")
            f.write("      CODIGO INTERMEDIO DE TRES DIRECCIONES (TAC) - PF2025\n")
            f.write("=" * 78 + "\n")
            f.write(f"Programa: {self.nombre_programa}\n")
            f.write(f"Instrucciones: {len(self.cuadruplos)}\n\n")
            f.write(f"{'Reng.':>5} {'No.':>5}  Instruccion\n")
            f.write("-" * 78 + "\n")
            for cuadruplo in self.cuadruplos:
                f.write(f"{cuadruplo['renglon']:>5} {cuadruplo['numero']:>5}  "
                        f"{self._texto_tac(cuadruplo)}\n")
            f.write("=" * 78 + "\n")
            f.write("Temporales: %d; etiquetas: %d\n"
                    % (len(temporales), len(etiquetas)))
        print(f"[OK] Codigo de tres direcciones generado: {ruta_salida}")

    def _cuadruplos_a_triplos(self):
        """Convierte la lista de cuadruplos al formato de triplos.

        En los triplos no existe el campo 'resultado': cuando una instruccion
        necesita el valor producido por otra, usa una referencia de la forma
        (N) donde N es el indice base-0 del triplo productor.

        Reglas de conversion:
        - Las instrucciones 'label' se eliminan; los saltos que las
          referencian se sustituyen por el indice del primer triplo
          que sigue a esa etiqueta (o al ultimo si no hay sucesor).
        - Los temporales (t1, t2, ...) se sustituyen por la referencia
          al triplo que los define (campo 'resultado' en cuadruplos).
        - El resto de operandos (nombres, constantes) se mantienen tal cual.

        Devuelve una lista de dicts con claves: indice, op, arg1, arg2, renglon.
        """
        # 1. Filtrar etiquetas y construir el mapa etiqueta -> indice en triplos
        triplos_raw = []
        indice_label = {}   # nombre_etiqueta -> indice triplo sucesor
        for cuad in self.cuadruplos:
            if cuad['op'] == 'label':
                # apunta al siguiente triplo que se agregue
                indice_label[cuad['resultado']] = len(triplos_raw)
            else:
                triplos_raw.append(cuad)

        # Para etiquetas al final (sin sucesor) apuntamos al ultimo indice
        ultimo = max(len(triplos_raw) - 1, 0)
        for etq, idx in indice_label.items():
            if idx >= len(triplos_raw):
                indice_label[etq] = ultimo

        # 2. Mapa temporal -> indice del triplo que lo define
        temp_def = {}   # nombre_temporal -> indice en triplos_raw
        for idx, cuad in enumerate(triplos_raw):
            res = cuad['resultado']
            if res and self.direcciones.get(res) == 'temporal':
                temp_def[res] = idx

        def resolver(valor, es_salto=False):
            """Devuelve la representacion del operando en notacion de triplos."""
            if valor is None:
                return None
            if es_salto and valor in indice_label:
                return f'({indice_label[valor]})'
            if valor in temp_def:
                return f'({temp_def[valor]})'
            return valor

        # 3. Construir triplos finales
        triplos = []
        for idx, cuad in enumerate(triplos_raw):
            op = cuad['op']
            es_salto = (op in ('goto', 'if', 'ifFalse') or
                        op in self.OPS_SALTO_RELACIONAL)
            triplo = {
                'indice':  idx,
                'op':      op,
                'arg1':    resolver(cuad['arg1']),
                'arg2':    resolver(cuad['arg2']),
                'renglon': cuad['renglon'],
            }
            # El resultado solo existe en triplos de asignacion/call; se omite
            # en la representacion pero el campo 'resultado' original se guarda
            # internamente (ya mapeado en temp_def).
            # Para saltos el destino estaba en 'resultado' en los cuadruplos.
            if op in ('goto', 'if', 'ifFalse'):
                triplo['arg2'] = resolver(cuad['resultado'], es_salto=True)
            elif op in self.OPS_SALTO_RELACIONAL:
                triplo['arg2'] = resolver(cuad['arg2'])
                # destino del salto pasa a un tercer campo para mostrarlo
                triplo['destino'] = resolver(cuad['resultado'], es_salto=True)
            triplos.append(triplo)
        return triplos

    def generar_trip(self, ruta_salida):
        """Escribe la tabla de triplos en *ruta_salida*."""
        triplos = self._cuadruplos_a_triplos()
        ejecutables = len(triplos)

        def mostrar(v):
            return '-' if v is None else str(v)

        encabezado = ('No.', 'instruccion', 'op', 'arg1', 'arg2')
        filas = [encabezado]
        for t in triplos:
            op = t['op']
            arg1 = mostrar(t['arg1'])
            if op in self.OPS_SALTO_RELACIONAL:
                arg2 = f"{mostrar(t['arg2'])} goto {mostrar(t.get('destino'))}"
            else:
                arg2 = mostrar(t['arg2'])
            filas.append((str(t['indice']), f"({t['indice']})", op, arg1, arg2))

        anchos = [max(len(fila[i]) for fila in filas) for i in range(len(encabezado))]

        with open(ruta_salida, 'w', encoding='utf-8') as f:
            f.write('=' * 78 + '\n')
            f.write('                  TABLA DE TRIPLOS - PF2025\n')
            f.write('=' * 78 + '\n')
            f.write('Formato: (indice)  op  arg1  arg2\n')
            f.write('Los temporales se referencian por el indice del triplo que los produce.\n')
            f.write(f'Programa: {self.nombre_programa}\n')
            f.write(f'Total de triplos: {ejecutables}\n\n')
            # encabezado
            f.write('  '.join(h.ljust(anchos[i]) for i, h in enumerate(encabezado)).rstrip() + '\n')
            f.write('-' * 78 + '\n')
            for fila in filas[1:]:
                f.write('  '.join(fila[i].ljust(anchos[i])
                                  for i in range(len(fila))).rstrip() + '\n')
            f.write('=' * 78 + '\n')
        print(f'[OK] Tabla de triplos generada: {ruta_salida}')

    def generar_cuad(self, ruta_salida):
        """Escribe la tabla de direcciones y la tabla de cuadruplos."""
        encabezado = ('No.', 'Op', 'Arg1', 'Arg2', 'Resultado', 'Renglon')
        filas = [tuple(str(campo) for campo in encabezado)]
        for cuadruplo in self.cuadruplos:
            filas.append((
                str(cuadruplo['numero']),
                cuadruplo['op'],
                self._mostrar(cuadruplo['arg1']),
                self._mostrar(cuadruplo['arg2']),
                self._mostrar(cuadruplo['resultado']),
                str(cuadruplo['renglon']),
            ))
        anchos = [max(len(fila[i]) for fila in filas)
                  for i in range(len(encabezado))]

        ejecutables = sum(1 for c in self.cuadruplos if c['op'] != 'label')
        etiquetas = sum(1 for clase in self.direcciones.values()
                        if clase == 'etiqueta')
        temporales = sum(1 for clase in self.direcciones.values()
                         if clase == 'temporal')

        with open(ruta_salida, 'w', encoding='utf-8') as f:
            f.write("=" * 78 + "\n")
            f.write("             TABLA DE CUADRUPOS - PF2025\n")
            f.write("=" * 78 + "\n")
            f.write("Formato: (op, arg1, arg2, resultado); '-' = campo no utilizado.\n")
            f.write(f"Programa: {self.nombre_programa}\n")
            f.write(f"Total de instrucciones: {len(self.cuadruplos)} "
                    f"({ejecutables} ejecutables, {etiquetas} etiquetas)\n")
            f.write(f"Temporales generados: {temporales}\n")
            f.write(f"Etiquetas generadas: {etiquetas}\n\n")

            f.write("--- TABLA DE DIRECCIONES ---\n")
            filas_direcciones = [('Direccion', 'Tipo')]
            for tipo in ('nombre', 'constante', 'temporal', 'etiqueta'):
                for valor, clase in self.direcciones.items():
                    if clase == tipo:
                        filas_direcciones.append((valor, clase))
            anchos_dir = [max(len(fila[i]) for fila in filas_direcciones)
                          for i in range(2)]
            f.write(f"{'Direccion':<{anchos_dir[0]}}  {'Tipo':<{anchos_dir[1]}}\n")
            f.write("-" * (sum(anchos_dir) + 2) + "\n")
            for valor, clase in filas_direcciones[1:]:
                f.write(f"{valor:<{anchos_dir[0]}}  {clase:<{anchos_dir[1]}}\n")

            f.write("\n--- TABLA DE CUADRUPOS ---\n")
            for fila in filas:
                f.write('  '.join(fila[i].ljust(anchos[i])
                                  for i in range(len(fila))).rstrip() + '\n')
            f.write("=" * 78 + "\n")
        print(f"[OK] Tabla de cuadruplos generada: {ruta_salida}")

    def generar_int(self, ruta_salida):
        """Genera el archivo .int con todo lo referente a la generacion de codigo intermedio."""
        ejecutables = sum(1 for c in self.cuadruplos if c['op'] != 'label')
        etiquetas = sum(1 for clase in self.direcciones.values()
                        if clase == 'etiqueta')
        temporales = sum(1 for clase in self.direcciones.values()
                         if clase == 'temporal')
        constantes = sum(1 for clase in self.direcciones.values()
                         if clase == 'constante')
        nombres = sum(1 for clase in self.direcciones.values()
                      if clase == 'nombre')
        with open(ruta_salida, 'w', encoding='utf-8') as f:
            f.write("=" * 78 + "\n")
            f.write("                CODIGO INTERMEDIO - PROGRAMA PF2025\n")
            f.write("=" * 78 + "\n")
            f.write(f"Programa : {self.nombre_programa}\n")
            f.write(f"Archivo  : {os.path.basename(ruta_salida)}\n")
            f.write("=" * 78 + "\n\n")

            f.write("1. RESUMEN DE LA GENERACION\n")
            f.write("-" * 78 + "\n")
            f.write(f"   Total de cuadruplos/instrucciones : {len(self.cuadruplos)}\n")
            f.write(f"   Instrucciones ejecutables         : {ejecutables}\n")
            f.write(f"   Pseudoinstrucciones (etiquetas)  : {len(self.cuadruplos) - ejecutables}\n")
            f.write(f"   Temporales generados             : {temporales}\n")
            f.write(f"   Etiquetas generadas              : {etiquetas}\n")
            f.write(f"   Direcciones (total)              : {len(self.direcciones)}\n")
            f.write(f"     - Nombres (variables)          : {nombres}\n")
            f.write(f"     - Constantes                   : {constantes}\n")
            f.write(f"     - Temporales                   : {temporales}\n")
            f.write(f"     - Etiquetas                    : {etiquetas}\n\n")

            f.write("2. TABLA DE DIRECCIONES\n")
            f.write("-" * 78 + "\n")
            filas_direcciones = [('No.', 'DIRECCION', 'TIPO')]
            indice = 0
            for tipo in ('nombre', 'constante', 'temporal', 'etiqueta'):
                for valor, clase in self.direcciones.items():
                    if clase == tipo:
                        indice += 1
                        filas_direcciones.append((str(indice), valor, clase))
            anchos_dir = [max(len(fila[i]) for fila in filas_direcciones)
                          for i in range(3)]
            for fila in filas_direcciones:
                f.write('  '.join(fila[i].ljust(anchos_dir[i])
                                  for i in range(3)).rstrip() + '\n')
            f.write("\n")

            f.write("3. CODIGO DE TRES DIRECCIONES (TAC)\n")
            f.write("-" * 78 + "\n")
            f.write(f"{'RENGLON':>7} {'NUM':>5}  INSTRUCCION\n")
            f.write("-" * 78 + "\n")
            for cuadruplo in self.cuadruplos:
                f.write(f"{cuadruplo['renglon']:>7} {cuadruplo['numero']:>5}  "
                        f"{self._texto_tac(cuadruplo)}\n")
            f.write("\n")

            f.write("4. TABLA DE CUADRUPLOS (OP, ARG1, ARG2, RESULTADO)\n")
            f.write("-" * 78 + "\n")
            encabezado = ('No.', 'Op', 'Arg1', 'Arg2', 'Resultado', 'Renglon')
            filas = [tuple(str(campo) for campo in encabezado)]
            for cuadruplo in self.cuadruplos:
                filas.append((
                    str(cuadruplo['numero']),
                    cuadruplo['op'],
                    self._mostrar(cuadruplo['arg1']),
                    self._mostrar(cuadruplo['arg2']),
                    self._mostrar(cuadruplo['resultado']),
                    str(cuadruplo['renglon']),
                ))
            anchos = [max(len(fila[i]) for fila in filas)
                      for i in range(len(encabezado))]
            for fila in filas:
                f.write('  '.join(fila[i].ljust(anchos[i])
                                  for i in range(len(fila))).rstrip() + '\n')
            f.write("\n")

            f.write("5. TIPOS DE INSTRUCCIONES GENERADOS\n")
            f.write("-" * 78 + "\n")
            f.write("   - x = y op z        : Asignacion binaria\n")
            f.write("   - x = op y          : Asignacion unaria (uminus)\n")
            f.write("   - x = y              : Asignacion por copia\n")
            f.write("   - goto L             : Salto incondicional\n")
            f.write("   - if x goto L       : Salto condicional\n")
            f.write("   - ifFalse x goto L  : Salto condicional (negacion)\n")
            f.write("   - if x relop y goto L: Salto condicional relacional\n")
            f.write("   - param x / call f,n: Llamadas a funciones de E/S\n")
            f.write("   - L:                 : Etiqueta de destino\n\n")

            f.write("6. OBSERVACIONES\n")
            f.write("-" * 78 + "\n")
            if temporales:
                f.write(f"   - Se generaron {temporales} temporales para guardar valores intermedios.\n")
            if etiquetas:
                f.write(f"   - Se generaron {etiquetas} etiquetas para representar el flujo de control.\n")
            f.write("   - Las direcciones son: nombres, constantes, temporales y etiquetas.\n")
            f.write("   - Las instrucciones se representan como cuadruplos (op, arg1, arg2, resultado).\n")
            f.write("   - Se aplica corto circuito en 'y' y 'o'.\n")
            f.write("   - No se aplica eliminacion de subexpresiones comunes.\n")
            f.write("=" * 78 + "\n")
        print(f"[OK] Codigo intermedio generado: {ruta_salida}")


def _errores_unificados(errores_lexicos, errores_semanticos):
    """Preserva clasificacion, tipos y coordenadas de las tres fases."""
    unificados = []
    for error in errores_lexicos:
        descripcion = error['descripcion']
        clase = ('Comentario sin cierre' if descripcion.startswith('Comentario') else
                 'Cadena sin cierre' if descripcion.startswith('Cadena') else
                 'Identificador invalido' if 'identificador' in descripcion.lower() else
                 'Simbolo no reconocido')
        unificados.append(dict(renglon=error['linea'], columna=error['columna'],
            fase='Lexico', tipo_error=clase, tipo_dato='no aplica',
            tipo_esperado=None, tipo_obtenido=None, descripcion=descripcion))
    unificados.extend(dict(error) for error in errores_semanticos)
    return sorted(unificados, key=lambda e: (e['renglon'], e['columna']))


def _formatear_error(error):
    return (f"Renglon: {error['renglon']}, Columna: {error['columna']}, "
            f"Tipo de error: {error['tipo_error']}, "
            f"Tipo de dato: {error['tipo_dato']}, {error['descripcion']}")


# ===========================================================================
# FUNCION PRINCIPAL
# ===========================================================================
class OptimizadorCodigoIntermedio:
    """Optimizador de codigo intermedio (TAC y cuadruplos) para PF2025.

    Implementa optimizaciones correspondientes a la Unidad IV:
      - 3.1.1 Locales: Particion en bloques basicos, plegado de constantes,
              propagacion de constantes y copias, eliminacion de subexpresiones
              comunes locales (CSE), simplificaciones algebraicas y eliminacion
              de codigo muerto local.
      - 3.1.4 De mirilla: Reversion de saltos sobre saltos condicionales,
              eliminacion de saltos contiguos, encadenamiento de saltos
              (jump threading) y eliminacion de etiquetas no referenciadas.
    """

    OPS_INVERSO = {
        'if==': 'if!=',
        'if!=': 'if==',
        'if>': 'if<=',
        'if<': 'if>=',
        'if>=': 'if<',
        'if<=': 'if>',
        'if': 'ifFalse',
        'ifFalse': 'if',
    }

    OPS_CONMUTATIVAS = {'+', '*', '==', '!=', 'if==', 'if!='}
    OPS_SALTO_RELACIONAL = {'if==', 'if!=', 'if>', 'if<', 'if>=', 'if<='}

    def __init__(self, cuadruplos, direcciones, declarados, nombre_programa='(sin nombre)'):
        self.cuadruplos_originales = [dict(c) for c in cuadruplos]
        self.direcciones_originales = dict(direcciones)
        self.declarados = set(declarados)
        self.nombre_programa = nombre_programa

        self.cuadruplos_opt = [dict(c) for c in cuadruplos]
        self.direcciones_opt = dict(direcciones)
        self.bitacora = []
        self.pasadas = 0

    def registrar(self, fase, descripcion, antes=None, despues=None):
        self.bitacora.append({
            'pasada': self.pasadas,
            'fase': fase,
            'descripcion': descripcion,
            'antes': antes,
            'despues': despues
        })

    # ------------------------------------------------------------------
    # 3.1.4 Optimizacion de mirilla (Peephole)
    # ------------------------------------------------------------------
    def optimizar_mirilla(self, cuadruplos):
        """Aplica transformaciones de ventana deslizante sobre los cuadruplos."""
        cambiado = True
        iter_mirilla = 0
        actuales = [dict(c) for c in cuadruplos]

        while cambiado and iter_mirilla < 10:
            cambiado = False
            iter_mirilla += 1
            nuevos = []
            i = 0
            n = len(actuales)

            # Contar referencias a etiquetas
            usos_etiquetas = {}
            for c in actuales:
                op = c.get('op')
                if op in ('goto', 'if', 'ifFalse') or op in self.OPS_INVERSO:
                    dest = c.get('resultado')
                    if dest:
                        usos_etiquetas[dest] = usos_etiquetas.get(dest, 0) + 1

            while i < n:
                c1 = actuales[i]
                c2 = actuales[i+1] if i + 1 < n else None
                c3 = actuales[i+2] if i + 2 < n else None

                # Patron 1: Salto condicional sobre salto incondicional
                # if cond goto L1
                # goto L2
                # L1:
                # -> se convierte en:
                # if (inverso cond) goto L2
                if (c1 and c2 and c3 and
                    c1.get('op') in self.OPS_INVERSO and
                    c2.get('op') == 'goto' and
                    c3.get('op') == 'label' and
                    c1.get('resultado') == c3.get('resultado')):

                    l1 = c1.get('resultado')
                    l2 = c2.get('resultado')
                    op_inv = self.OPS_INVERSO[c1.get('op')]

                    nuevo_c1 = dict(c1)
                    nuevo_c1['op'] = op_inv
                    nuevo_c1['resultado'] = l2
                    nuevos.append(nuevo_c1)

                    self.registrar(
                        'Mirilla (Reversion de salto)',
                        f"Transformacion de if-{c1.get('op')} sobre salto a {op_inv} goto {l2}",
                        f"{c1.get('op')} ... goto {l1}; goto {l2}",
                        f"{op_inv} ... goto {l2}"
                    )

                    usos_etiquetas[l1] = usos_etiquetas.get(l1, 1) - 1
                    if usos_etiquetas.get(l1, 0) <= 0:
                        i += 3
                        self.registrar('Mirilla (Etiqueta muerta)', f"Eliminacion de etiqueta no referenciada {l1}")
                    else:
                        nuevos.append(c3)
                        i += 3
                    cambiado = True
                    continue

                # Patron 2: Salto a la instruccion inmediatamente contigua
                if (c1 and c2 and
                    c1.get('op') == 'goto' and
                    c2.get('op') == 'label' and
                    c1.get('resultado') == c2.get('resultado')):

                    self.registrar('Mirilla (Salto redundante)', f"Eliminacion de salto a etiqueta contigua {c1.get('resultado')}")
                    nuevos.append(c2)
                    i += 2
                    cambiado = True
                    continue

                # Patron 3: Copia neutra redundante x = x
                if c1.get('op') == '=' and c1.get('arg1') == c1.get('resultado'):
                    self.registrar('Mirilla (Copia neutra)', f"Eliminacion de copia redundante {c1.get('resultado')} = {c1.get('resultado')}")
                    i += 1
                    cambiado = True
                    continue

                # Patron 4: Codigo muerto tras salto incondicional
                if c1.get('op') == 'goto':
                    nuevos.append(c1)
                    i += 1
                    while i < n and actuales[i].get('op') != 'label':
                        self.registrar('Mirilla (Codigo inalcanzable)', f"Eliminacion de instruccion inalcanzable tras goto: {actuales[i].get('op')}")
                        cambiado = True
                        i += 1
                    continue

                nuevos.append(c1)
                i += 1

            # Encadenamiento de saltos (Jump threading)
            mapa_etq_a_goto = {}
            for idx, c in enumerate(nuevos):
                if c.get('op') == 'label':
                    etq = c.get('resultado')
                    j = idx + 1
                    while j < len(nuevos) and nuevos[j].get('op') == 'label':
                        j += 1
                    if j < len(nuevos) and nuevos[j].get('op') == 'goto':
                        destino_final = nuevos[j].get('resultado')
                        if destino_final and destino_final != etq:
                            mapa_etq_a_goto[etq] = destino_final

            if mapa_etq_a_goto:
                for c in nuevos:
                    op = c.get('op')
                    if op in ('goto', 'if', 'ifFalse') or op in self.OPS_INVERSO:
                        dest = c.get('resultado')
                        if dest in mapa_etq_a_goto:
                            c['resultado'] = mapa_etq_a_goto[dest]
                            cambiado = True
                            self.registrar('Mirilla (Jump threading)', f"Redireccion de salto {dest} -> {mapa_etq_a_goto[dest]}")

            # Limpieza de etiquetas no referenciadas
            referencias = set()
            for c in nuevos:
                op = c.get('op')
                if op in ('goto', 'if', 'ifFalse') or op in self.OPS_INVERSO:
                    if c.get('resultado'):
                        referencias.add(c.get('resultado'))

            nuevos_limpios = []
            for c in nuevos:
                if c.get('op') == 'label' and c.get('resultado') not in referencias:
                    self.registrar('Mirilla (Etiqueta huerfana)', f"Eliminacion de etiqueta no referenciada: {c.get('resultado')}")
                    cambiado = True
                else:
                    nuevos_limpios.append(c)

            actuales = nuevos_limpios

        return actuales

    # ------------------------------------------------------------------
    # ------------------------------------------------------------------
    # 3.1.1 Particion en Bloques Basicos para Optimizaciones Locales
    # ------------------------------------------------------------------
    def particionar_bloques_basicos(self, cuadruplos):
        """Divide la lista de cuadruplos en bloques basicos segun sus lideres."""
        if not cuadruplos:
            return []

        lideres = set()
        lideres.add(0)

        etq_indices = {}
        for idx, c in enumerate(cuadruplos):
            if c.get('op') == 'label':
                etq_indices[c.get('resultado')] = idx

        for idx, c in enumerate(cuadruplos):
            op = c.get('op')
            if op in ('goto', 'if', 'ifFalse') or op in self.OPS_INVERSO:
                dest = c.get('resultado')
                if dest in etq_indices:
                    lideres.add(etq_indices[dest])
                if idx + 1 < len(cuadruplos):
                    lideres.add(idx + 1)
            elif op == 'label':
                lideres.add(idx)

        indices_lideres = sorted(list(lideres))
        bloques = []

        for b_idx, start_idx in enumerate(indices_lideres):
            end_idx = indices_lideres[b_idx + 1] if b_idx + 1 < len(indices_lideres) else len(cuadruplos)
            insts = cuadruplos[start_idx:end_idx]
            if insts:
                bloque = {
                    'id': f'B{len(bloques) + 1}',
                    'instrucciones': insts
                }
                bloques.append(bloque)

        return bloques

    # ------------------------------------------------------------------
    # 3.1.1 Optimizaciones locales dentro del Bloque Basico
    # ------------------------------------------------------------------
    def optimizar_bloque_local(self, bloque):
        """Aplica plegado, propagacion, CSE, simplificaciones algebraicas dentro del bloque."""
        insts = [dict(c) for c in bloque['instrucciones']]
        cambiado = True
        iter_local = 0

        while cambiado and iter_local < 8:
            cambiado = False
            iter_local += 1

            const_map = {}
            copy_map = {}
            expr_map = {}
            nuevas = []

            for inst in insts:
                c = dict(inst)
                op = c.get('op')
                a1 = c.get('arg1')
                a2 = c.get('arg2')
                res = c.get('resultado')

                es_control = (op in ('goto', 'label', 'if', 'ifFalse') or
                              op in self.OPS_INVERSO or
                              op in ('param', 'call'))

                # 1. Propagacion de constantes y copias
                if a1 in const_map:
                    c['arg1'] = const_map[a1]
                    a1 = c['arg1']
                    cambiado = True
                    self.registrar('Local (Propagacion de constante)', f"Reemplazo {inst.get('arg1')} por constante {a1} en {op}")
                elif a1 in copy_map:
                    c['arg1'] = copy_map[a1]
                    a1 = c['arg1']
                    cambiado = True
                    self.registrar('Local (Propagacion de copia)', f"Reemplazo {inst.get('arg1')} por {a1} en {op}")

                if a2 in const_map:
                    c['arg2'] = const_map[a2]
                    a2 = c['arg2']
                    cambiado = True
                    self.registrar('Local (Propagacion de constante)', f"Reemplazo {inst.get('arg2')} por constante {a2} en {op}")
                elif a2 in copy_map:
                    c['arg2'] = copy_map[a2]
                    a2 = c['arg2']
                    cambiado = True
                    self.registrar('Local (Propagacion de copia)', f"Reemplazo {inst.get('arg2')} por {a2} en {op}")

                # 2. Plegado de constantes (Constant Folding)
                plegado = False
                if op in ('+', '-', '*', '/') and a1 is not None and a2 is not None:
                    if re.fullmatch(r'-?\d+', str(a1)) and re.fullmatch(r'-?\d+', str(a2)):
                        v1 = int(a1)
                        v2 = int(a2)
                        res_val = None
                        if op == '+':
                            res_val = v1 + v2
                        elif op == '-':
                            res_val = v1 - v2
                        elif op == '*':
                            res_val = v1 * v2
                        elif op == '/' and v2 != 0:
                            res_val = v1 // v2

                        if res_val is not None:
                            c['op'] = '='
                            c['arg1'] = str(res_val)
                            c['arg2'] = None
                            plegado = True
                            cambiado = True
                            self.registrar('Local (Plegado de constantes)', f"{a1} {op} {a2} -> {res_val} en {res}")

                elif op == 'uminus' and a1 is not None:
                    if re.fullmatch(r'-?\d+', str(a1)):
                        res_val = -int(a1)
                        c['op'] = '='
                        c['arg1'] = str(res_val)
                        c['arg2'] = None
                        plegado = True
                        cambiado = True
                        self.registrar('Local (Plegado de unario)', f"-({a1}) -> {res_val} en {res}")

                # 3. Simplificaciones algebraicas
                if not plegado and op in ('+', '-', '*', '/'):
                    if op == '+' and a2 == '0':
                        c['op'] = '='
                        c['arg1'] = a1
                        c['arg2'] = None
                        cambiado = True
                        self.registrar('Local (Identidad algebraica)', f"{a1} + 0 -> {a1}")
                    elif op == '+' and a1 == '0':
                        c['op'] = '='
                        c['arg1'] = a2
                        c['arg2'] = None
                        cambiado = True
                        self.registrar('Local (Identidad algebraica)', f"0 + {a2} -> {a2}")
                    elif op == '-' and a2 == '0':
                        c['op'] = '='
                        c['arg1'] = a1
                        c['arg2'] = None
                        cambiado = True
                        self.registrar('Local (Identidad algebraica)', f"{a1} - 0 -> {a1}")
                    elif op == '*' and a2 == '1':
                        c['op'] = '='
                        c['arg1'] = a1
                        c['arg2'] = None
                        cambiado = True
                        self.registrar('Local (Identidad algebraica)', f"{a1} * 1 -> {a1}")
                    elif op == '*' and a1 == '1':
                        c['op'] = '='
                        c['arg1'] = a2
                        c['arg2'] = None
                        cambiado = True
                        self.registrar('Local (Identidad algebraica)', f"1 * {a2} -> {a2}")
                    elif op == '*' and (a1 == '0' or a2 == '0'):
                        c['op'] = '='
                        c['arg1'] = '0'
                        c['arg2'] = None
                        cambiado = True
                        self.registrar('Local (Anulacion algebraica)', f"{a1} * {a2} -> 0")
                    elif op == '/' and a2 == '1':
                        c['op'] = '='
                        c['arg1'] = a1
                        c['arg2'] = None
                        cambiado = True
                        self.registrar('Local (Identidad algebraica)', f"{a1} / 1 -> {a1}")
                    elif op == '*' and a2 == '2':
                        c['op'] = '+'
                        c['arg2'] = a1
                        cambiado = True
                        self.registrar('Local (Reduccion de fuerza)', f"{a1} * 2 -> {a1} + {a1}")

                # 4. Eliminacion de subexpresiones comunes locales (CSE)
                op_actual = c.get('op')
                a1_actual = c.get('arg1')
                a2_actual = c.get('arg2')
                if op_actual in ('+', '-', '*', '/', 'uminus'):
                    if op_actual in self.OPS_CONMUTATIVAS and a2_actual is not None:
                        k_a1, k_a2 = sorted([str(a1_actual), str(a2_actual)])
                    else:
                        k_a1, k_a2 = str(a1_actual), str(a2_actual) if a2_actual else None

                    expr_key = (op_actual, k_a1, k_a2)
                    if expr_key in expr_map:
                        prev_res = expr_map[expr_key]
                        c['op'] = '='
                        c['arg1'] = prev_res
                        c['arg2'] = None
                        cambiado = True
                        self.registrar('Local (Eliminacion de subexpresion comun)', f"Reutilizado {prev_res} para {op_actual} {a1_actual} {a2_actual} en {res}")
                    else:
                        expr_map[expr_key] = res

                # 5. Mantenimiento de mapas de estado para asignaciones
                if not es_control and res:
                    const_map.pop(res, None)
                    copy_map.pop(res, None)
                    copy_map = {k: v for k, v in copy_map.items() if v != res}
                    expr_map = {k: v for k, v in expr_map.items() if k[1] != res and k[2] != res}

                    if c.get('op') == '=':
                        origen = c.get('arg1')
                        if origen is not None:
                            if re.fullmatch(r'-?\d+', str(origen)) or origen in ('verdadero', 'falso') or (str(origen).startswith('"') and str(origen).endswith('"')):
                                const_map[res] = str(origen)
                            else:
                                copy_map[res] = str(origen)

                nuevas.append(c)

            insts = nuevas

        bloque['instrucciones'] = insts
        return bloque

    # ------------------------------------------------------------------
    # Eliminacion de temporales muertos (Dead Code Elimination)
    # ------------------------------------------------------------------
    def eliminar_temporales_muertos(self, cuadruplos):
        """Elimina definiciones de temporales que jamas son leidos posteriormente."""
        cambiado = True
        actuales = [dict(c) for c in cuadruplos]

        while cambiado:
            cambiado = False
            usos = set()
            for c in actuales:
                op = c.get('op')
                for campo in ('arg1', 'arg2'):
                    val = c.get(campo)
                    if val:
                        usos.add(str(val))
                if op in ('param', 'call'):
                    if c.get('arg1'):
                        usos.add(str(c.get('arg1')))
                if op in ('if', 'ifFalse') or op in self.OPS_INVERSO:
                    if c.get('arg1'):
                        usos.add(str(c.get('arg1')))
                    if c.get('arg2'):
                        usos.add(str(c.get('arg2')))

            nuevos = []
            for c in actuales:
                res = c.get('resultado')
                op = c.get('op')
                if (res and res.startswith('t') and re.fullmatch(r't\d+', res) and
                    res not in self.declarados and
                    op not in ('param', 'call', 'goto', 'label', 'if', 'ifFalse') and
                    op not in self.OPS_INVERSO):
                    if res not in usos:
                        self.registrar('Local (Codigo muerto)', f"Eliminada asignacion a temporal no leido: {res} = {op} {c.get('arg1')}")
                        cambiado = True
                        continue
                nuevos.append(c)
            actuales = nuevos

        return actuales

    # ------------------------------------------------------------------
    # Ciclo de optimizacion completo
    # ------------------------------------------------------------------
    def optimizar(self):
        """Ejecuta las fases de optimizacion y renumeracion."""
        self.bitacora = []
        self.pasadas = 1

        # 1. Mirilla inicial
        cuads = self.optimizar_mirilla(self.cuadruplos_originales)

        # 2. Particion en Bloques Basicos para optimizaciones locales
        bloques = self.particionar_bloques_basicos(cuads)

        # 3. Optimizaciones locales dentro de cada bloque basico
        self.pasadas = 2
        for b in bloques:
            self.optimizar_bloque_local(b)

        # Reensamblar lista de cuadruplos
        cuads_opt = []
        for b in bloques:
            cuads_opt.extend(b['instrucciones'])

        # 4. Eliminacion de temporales muertos tras CSE y propagacion
        cuads_opt = self.eliminar_temporales_muertos(cuads_opt)

        # 5. Segunda pasada de mirilla
        self.pasadas = 3
        cuads_opt = self.optimizar_mirilla(cuads_opt)

        # 6. Renumeracion final
        self.cuadruplos_opt = self._renumerar_y_limpiar(cuads_opt)
        return self.cuadruplos_opt

    def _renumerar_y_limpiar(self, cuadruplos):
        nuevos = []
        dirs = {}
        for idx, c in enumerate(cuadruplos):
            nuevo = dict(c)
            nuevo['numero'] = idx + 1
            nuevos.append(nuevo)
            for campo in ('arg1', 'arg2', 'resultado'):
                val = nuevo.get(campo)
                if val:
                    if val in self.declarados:
                        dirs[val] = 'nombre'
                    elif val.startswith('t') and re.fullmatch(r't\d+', val):
                        dirs[val] = 'temporal'
                    elif val.startswith('L') and re.fullmatch(r'L\d+', val):
                        dirs[val] = 'etiqueta'
                    elif re.fullmatch(r'-?\d+', val) or val in ('verdadero', 'falso') or (val.startswith('"') and val.endswith('"')):
                        dirs[val] = 'constante'
                    else:
                        dirs[val] = 'nombre'

        self.direcciones_opt = dirs
        return nuevos

    def estadisticas(self):
        orig_tot = len(self.cuadruplos_originales)
        opt_tot = len(self.cuadruplos_opt)

        orig_ejec = sum(1 for c in self.cuadruplos_originales if c.get('op') != 'label')
        opt_ejec = sum(1 for c in self.cuadruplos_opt if c.get('op') != 'label')

        orig_temp = sum(1 for k, v in self.direcciones_originales.items() if v == 'temporal')
        opt_temp = sum(1 for k, v in self.direcciones_opt.items() if v == 'temporal')

        orig_etq = sum(1 for k, v in self.direcciones_originales.items() if v == 'etiqueta')
        opt_etq = sum(1 for k, v in self.direcciones_opt.items() if v == 'etiqueta')

        reduccion_inst = ((orig_tot - opt_tot) / orig_tot * 100) if orig_tot > 0 else 0
        reduccion_ejec = ((orig_ejec - opt_ejec) / orig_ejec * 100) if orig_ejec > 0 else 0

        return {
            'orig_tot': orig_tot, 'opt_tot': opt_tot,
            'orig_ejec': orig_ejec, 'opt_ejec': opt_ejec,
            'orig_temp': orig_temp, 'opt_temp': opt_temp,
            'orig_etq': orig_etq, 'opt_etq': opt_etq,
            'reduccion_inst': reduccion_inst,
            'reduccion_ejec': reduccion_ejec,
            'total_optimizaciones': len(self.bitacora)
        }

    def _texto_tac(self, c):
        op = c['op']
        arg1 = c['arg1']
        arg2 = c['arg2']
        resultado = c['resultado']

        if op == 'label':
            return f'{resultado}:'
        if op == 'goto':
            return f'goto {resultado}'
        if op == 'if':
            return f'if {arg1} goto {resultado}'
        if op == 'ifFalse':
            return f'ifFalse {arg1} goto {resultado}'
        if op in self.OPS_SALTO_RELACIONAL:
            return f'if {arg1} {op[2:]} {arg2} goto {resultado}'
        if op == '=':
            return f'{resultado} = {arg1}'
        if op == 'uminus':
            return f'{resultado} = -{arg1}'
        if op == 'param':
            return f'param {arg1}'
        if op == 'call':
            return f'call {arg1}, {arg2}'
        return f'{resultado} = {arg1} {op} {arg2}'

    @staticmethod
    def _mostrar(valor):
        return '-' if valor is None else str(valor)

    # ------------------------------------------------------------------
    # Generacion de archivos de salida optimizados
    # ------------------------------------------------------------------
    def generar_opt_ic(self, ruta_salida):
        """Genera el listado legible de codigo de tres direcciones optimizado."""
        stats = self.estadisticas()
        temporales = [k for k, v in self.direcciones_opt.items() if v == 'temporal']
        etiquetas = [k for k, v in self.direcciones_opt.items() if v == 'etiqueta']

        with open(ruta_salida, 'w', encoding='utf-8') as f:
            f.write("=" * 78 + "\n")
            f.write("   CODIGO INTERMEDIO DE TRES DIRECCIONES (TAC) OPTIMIZADO - PF2025\n")
            f.write("=" * 78 + "\n")
            f.write(f"Programa: {self.nombre_programa}\n")
            f.write(f"Instrucciones optimizadas: {len(self.cuadruplos_opt)} "
                    f"(antes: {stats['orig_tot']}, reduccion: {stats['reduccion_inst']:.1f}%)\n\n")
            f.write(f"{'Reng.':>5} {'No.':>5}  Instruccion\n")
            f.write("-" * 78 + "\n")
            for cuadruplo in self.cuadruplos_opt:
                f.write(f"{cuadruplo['renglon']:>5} {cuadruplo['numero']:>5}  "
                        f"{self._texto_tac(cuadruplo)}\n")
            f.write("=" * 78 + "\n")
            f.write(f"Temporales: {len(temporales)}; etiquetas: {len(etiquetas)}\n")
            f.write(f"Optimizaciones aplicadas: {stats['total_optimizaciones']}\n")
        print(f"[OK] Codigo de tres direcciones optimizado generado: {ruta_salida}")

    def generar_opt_cuad(self, ruta_salida):
        """Genera la tabla de cuadruplos optimizados y direcciones resultantes."""
        encabezado = ('No.', 'Op', 'Arg1', 'Arg2', 'Resultado', 'Renglon')
        filas = [tuple(str(campo) for campo in encabezado)]
        for cuadruplo in self.cuadruplos_opt:
            filas.append((
                str(cuadruplo['numero']),
                cuadruplo['op'],
                self._mostrar(cuadruplo['arg1']),
                self._mostrar(cuadruplo['arg2']),
                self._mostrar(cuadruplo['resultado']),
                str(cuadruplo['renglon']),
            ))
        anchos = [max(len(fila[i]) for fila in filas) for i in range(len(encabezado))]

        ejecutables = sum(1 for c in self.cuadruplos_opt if c['op'] != 'label')
        etiquetas = sum(1 for clase in self.direcciones_opt.values() if clase == 'etiqueta')
        temporales = sum(1 for clase in self.direcciones_opt.values() if clase == 'temporal')

        with open(ruta_salida, 'w', encoding='utf-8') as f:
            f.write("=" * 78 + "\n")
            f.write("         TABLA DE CUADRUPLOS OPTIMIZADOS - PF2025\n")
            f.write("=" * 78 + "\n")
            f.write("Formato: (op, arg1, arg2, resultado); '-' = campo no utilizado.\n")
            f.write(f"Programa: {self.nombre_programa}\n")
            f.write(f"Total de instrucciones optimizadas: {len(self.cuadruplos_opt)} "
                    f"({ejecutables} ejecutables, {etiquetas} etiquetas)\n")
            f.write(f"Temporales resultantes: {temporales}\n")
            f.write(f"Etiquetas resultantes: {etiquetas}\n\n")

            f.write("--- TABLA DE DIRECCIONES OPTIMIZADA ---\n")
            filas_direcciones = [('Direccion', 'Tipo')]
            for tipo in ('nombre', 'constante', 'temporal', 'etiqueta'):
                for valor, clase in self.direcciones_opt.items():
                    if clase == tipo:
                        filas_direcciones.append((valor, clase))
            anchos_dir = [max(len(fila[i]) for fila in filas_direcciones) for i in range(2)]
            f.write(f"{'Direccion':<{anchos_dir[0]}}  {'Tipo':<{anchos_dir[1]}}\n")
            f.write("-" * (sum(anchos_dir) + 2) + "\n")
            for valor, clase in filas_direcciones[1:]:
                f.write(f"{valor:<{anchos_dir[0]}}  {clase:<{anchos_dir[1]}}\n")

            f.write("\n--- TABLA DE CUADRUPLOS OPTIMIZADOS ---\n")
            for fila in filas:
                f.write('  '.join(fila[i].ljust(anchos[i]) for i in range(len(fila))).rstrip() + '\n')
            f.write("=" * 78 + "\n")
        print(f"[OK] Tabla de cuadruplos optimizados generada: {ruta_salida}")

    def generar_opt_reporte(self, ruta_salida):
        """Genera el reporte integral de optimizacion (.opt) con metricas y analisis."""
        stats = self.estadisticas()

        with open(ruta_salida, 'w', encoding='utf-8') as f:
            f.write("=" * 78 + "\n")
            f.write("          REPORTE DE OPTIMIZACION DE CODIGO INTERMEDIO - PF2025\n")
            f.write("=" * 78 + "\n")
            f.write(f"Programa : {self.nombre_programa}\n")
            f.write(f"Archivo  : {os.path.basename(ruta_salida)}\n")
            f.write("=" * 78 + "\n\n")

            f.write("1. RESUMEN DE METRICAS (ANTES vs DESPUES)\n")
            f.write("-" * 78 + "\n")
            f.write(f"{'Metrica':<35} {'Original':<12} {'Optimizado':<12} {'Mejora':<12}\n")
            f.write("-" * 78 + "\n")
            pct_inst = f'-{stats["reduccion_inst"]:.1f}%'
            pct_ejec = f'-{stats["reduccion_ejec"]:.1f}%'
            etq_dif = stats['orig_etq'] - stats['opt_etq']
            etq_pct = (etq_dif / stats['orig_etq'] * 100) if stats['orig_etq'] else 0
            str_etq_pct = f'-{etq_pct:.1f}%'
            dif_temp = stats['orig_temp'] - stats['opt_temp']
            str_dif_temp = f'{dif_temp} menos' if dif_temp > 0 else '-'
            f.write(f"{'Instrucciones totales':<35} {stats['orig_tot']:<12} {stats['opt_tot']:<12} {pct_inst:<12}\n")
            f.write(f"{'Instrucciones ejecutables':<35} {stats['orig_ejec']:<12} {stats['opt_ejec']:<12} {pct_ejec:<12}\n")
            f.write(f"{'Etiquetas de salto':<35} {stats['orig_etq']:<12} {stats['opt_etq']:<12} {str_etq_pct:<12}\n")
            f.write(f"{'Temporales utilizados':<35} {stats['orig_temp']:<12} {stats['opt_temp']:<12} {str_dif_temp:<12}\n")
            f.write(f"{'Total optimizaciones aplicadas':<35} {'-':<12} {stats['total_optimizaciones']:<12} {'-':<12}\n\n")

            f.write("2. BITACORA DETALLADA DE TRANSFORMACIONES APLICADAS\n")
            f.write("-" * 78 + "\n")
            for idx, reg in enumerate(self.bitacora, 1):
                f.write(f"{idx:3d}. [Pasada {reg['pasada']}] {reg['fase']}: {reg['descripcion']}\n")
            f.write("\n")
            f.write("=" * 78 + "\n")
        print(f"[OK] Reporte de optimizacion generado: {ruta_salida}")

def main():
    """
    Funcion principal que ejecuta todo el proceso del analizador:
    1. Lee el archivo fuente (progfte.txt)
    2. Depura el codigo (elimina comentarios, espacios)
    3. Genera progfte.dep
    4. Realiza el analisis lexico
    5. Realiza el analisis semantico
    6. Genera progfte.tab
    7. Genera progfte.tok
    8. Genera progfte.sem y progfte.ast.json
    9. Genera progfte.ic, progfte.cuad y progfte.int (codigo de tres direcciones)
    10. Genera progfte.trip (triplos)
    """
    parser = argparse.ArgumentParser(
        description='Analizador lexico, semantico y generador de codigo intermedio PF2025.')
    parser.add_argument(
        '--entrada', help='Archivo fuente PF2025 (por omision: entrada/progfte.txt)')
    parser.add_argument(
        '--salida', help='Carpeta de salida (por omision: salida/)')
    args = parser.parse_args()

    print("=" * 70)
    print("    ANALIZADOR LEXICO - LENGUAJE DE PROGRAMACION PF2025")
    print("    Instituto Tecnologico de Cd Guzman")
    print("=" * 70)
    print()

    # Definir rutas de archivos (relativas a la raiz del proyecto)
    directorio_src = os.path.dirname(os.path.abspath(__file__))
    directorio_proyecto = os.path.dirname(directorio_src)
    carpeta_entrada = os.path.join(directorio_proyecto, 'entrada')
    carpeta_salida = (os.path.abspath(args.salida) if args.salida
                      else os.path.join(directorio_proyecto, 'salida'))
    archivo_entrada = (os.path.abspath(args.entrada) if args.entrada
                       else os.path.join(carpeta_entrada, 'progfte.txt'))
    if not os.path.exists(archivo_entrada):
        archivo_entrada = os.path.join(carpeta_entrada, 'progfte.txt')
    if not os.path.exists(archivo_entrada):
        raise FileNotFoundError('No se encontro progfte.txt en entrada/ ni el archivo indicado')
    nombre_base = os.path.splitext(os.path.basename(archivo_entrada))[0]

    archivo_dep = os.path.join(carpeta_salida, nombre_base + '.dep')
    archivo_tab = os.path.join(carpeta_salida, nombre_base + '.tab')
    archivo_tok = os.path.join(carpeta_salida, nombre_base + '.tok')
    archivo_sem = os.path.join(carpeta_salida, nombre_base + '.sem')
    archivo_ic = os.path.join(carpeta_salida, nombre_base + '.ic')
    archivo_cuad = os.path.join(carpeta_salida, nombre_base + '.cuad')
    archivo_int = os.path.join(carpeta_salida, nombre_base + '.int')
    archivo_trip = os.path.join(carpeta_salida, nombre_base + '.trip')
    archivo_opt_ic = os.path.join(carpeta_salida, nombre_base + '.opt.ic')
    archivo_opt_cuad = os.path.join(carpeta_salida, nombre_base + '.opt.cuad')
    archivo_opt_rep = os.path.join(carpeta_salida, nombre_base + '.opt')

    os.makedirs(carpeta_salida, exist_ok=True)

    # Crear instancia del analizador lexico
    analizador = AnalizadorLexico(archivo_entrada)

    # Paso 1: Leer archivo fuente
    print("\n--- PASO 1: Lectura del archivo fuente ---")
    analizador.leer_archivo()

    # Paso 2: Depurar codigo (eliminar comentarios y limpiar)
    print("\n--- PASO 2: Depuracion del codigo ---")
    analizador.depurar_codigo()

    # Paso 3: Generar archivo depurado
    print("\n--- PASO 3: Generacion de archivo .dep ---")
    analizador.generar_dep(archivo_dep)

    # Paso 4: Analisis lexico
    print("\n--- PASO 4: Analisis lexico ---")
    analizador.analizar()

    # Paso 5: Analisis semantico
    print("\n--- PASO 5: Analisis semantico ---")
    analizador_semantico = AnalizadorSemantico(analizador.lista_tokens, analizador.errores)
    analizador_semantico.analizar()

    # Paso 6: Generar tabla de simbolos
    print("\n--- PASO 6: Generacion de tabla de simbolos .tab ---")
    analizador.generar_tab(archivo_tab)

    # Paso 7: Generar lista de tokens
    print("\n--- PASO 7: Generacion de lista de tokens .tok ---")
    analizador.generar_tok(archivo_tok, analizador_semantico.errores)

    # Paso 8: Generar analisis semantico
    print("\n--- PASO 8: Generacion de analisis semantico .sem ---")
    analizador_semantico.generar_sem(archivo_sem)

    # Paso 9: Generar codigo intermedio (TAC, cuadruplos y archivo .int)
    print("\n--- PASO 9: Generacion de codigo intermedio ---")
    generador_ci = GeneradorCodigoIntermedio(analizador_semantico.ast)
    generador_ci.generar()
    generador_ci.generar_ic(archivo_ic)
    generador_ci.generar_cuad(archivo_cuad)
    generador_ci.generar_int(archivo_int)
    generador_ci.generar_trip(archivo_trip)

    # Paso 10: Optimizacion de codigo intermedio
    print("\n--- PASO 10: Optimizacion de codigo intermedio ---")
    optimizador = OptimizadorCodigoIntermedio(
        generador_ci.cuadruplos,
        generador_ci.direcciones,
        generador_ci.declarados,
        generador_ci.nombre_programa
    )
    optimizador.optimizar()
    optimizador.generar_opt_ic(archivo_opt_ic)
    optimizador.generar_opt_cuad(archivo_opt_cuad)
    optimizador.generar_opt_reporte(archivo_opt_rep)

    # Mostrar resultados
    print("\n--- RESULTADOS ---")
    analizador.mostrar_resultados()

    stats_opt = optimizador.estadisticas()
    print("\n" + "=" * 70)
    print("           RESUMEN DE OPTIMIZACION")
    print("=" * 70)
    print(f"    Instrucciones TAC : {stats_opt['orig_tot']} -> {stats_opt['opt_tot']} (reduccion: {stats_opt['reduccion_inst']:.1f}%)")
    print(f"    Inst. Ejecutables : {stats_opt['orig_ejec']} -> {stats_opt['opt_ejec']} (reduccion: {stats_opt['reduccion_ejec']:.1f}%)")
    print(f"    Etiquetas         : {stats_opt['orig_etq']} -> {stats_opt['opt_etq']}")
    print(f"    Temporales        : {stats_opt['orig_temp']} -> {stats_opt['opt_temp']}")
    print(f"    Transformaciones  : {stats_opt['total_optimizaciones']} aplicadas")
    print("=" * 70)

    errores = _errores_unificados(analizador.errores, analizador_semantico.errores)
    print("\n" + "=" * 70)
    print("           ERRORES")
    print("=" * 70)
    if errores:
        for err in errores:
            print(_formatear_error(err))
    else:
        print("No se encontraron errores.")
    print("=" * 70)

    print("\n" + "=" * 70)
    print("    ANALISIS FINALIZADO")
    print(f"    Archivos generados en: {carpeta_salida}")
    print(f"    Total de errores: {len(errores)}")
    print("=" * 70)


if __name__ == "__main__":
    main()
