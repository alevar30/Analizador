#!/usr/bin/env python3
import sys
import os
import traceback

sys.path.insert(0, 'src')
from analizador_lexico import AnalizadorLexico, AnalizadorSemantico, GeneradorCodigoIntermedio

try:
    # 1. Analizador lexico
    print("=== PASO 1: Leyendo archivo ===")
    analizador = AnalizadorLexico('entrada/progfte.txt')
    analizador.leer_archivo()
    print("OK: Archivo leido")
    
    print("=== PASO 2: Depurando codigo ===")
    analizador.depurar_codigo()
    print("OK: Codigo depurado")
    
    print("=== PASO 3: Analisis lexico ===")
    analizador.analizar()
    print(f"OK: Tokens: {len(analizador.lista_tokens)}, Simbolos: {len(analizador.tabla_simbolos)}")
    
    # Errores lexicos
    print(f"Errores lexicos: {len(analizador.errores)}")
    
    # 2. Analizador semantico
    print("=== PASO 4: Analisis semantico ===")
    sem = AnalizadorSemantico(analizador.lista_tokens, analizador.errores)
    errores_sem = sem.analizar()
    print(f"OK: Variables: {len(sem.variables)}, Errores: {len(errores_sem)}")
    
    # 3. Generar código intermedio
    print("=== PASO 5: Generando codigo intermedio ===")
    gen = GeneradorCodigoIntermedio(sem.ast)
    cuadruplos = gen.generar()
    print(f"OK: Cuadruplos generados: {len(cuadruplos)}")
    
    # 4. Generar ensamblador
    print("=== PASO 6: Generando ensamblador ===")
    # El método generar de GeneradorCodigoIntermedio regresa cuadruplos
    # Para generar el ensamblador, revisemos si hay un método o atributo
    print(f"Atributos del generador: {[a for a in dir(gen) if not a.startswith('__')]}")
    
    # Ver si el archivo .asm ya existe de una corrida anterior
    if os.path.exists('salida/progfte.asm'):
        print("OK: Archivo .asm ya existía")
        with open('salida/progfte.asm', 'r') as f:
            contenido = f.read()
        imp_cadena = contenido.count('IMP_CADENA')
        imp_entero = contenido.count('IMP_ENTERO')
        include_macros = 'INCLUDE macros' in contenido
        print(f"  IMP_CADENA: {imp_cadena}, IMP_ENTERO: {imp_entero}, Include: {include_macros}")
    else:
        print("No existe archivo .asm previo")
        # Intentar generar el ensamblador - revisar el método
        if hasattr(gen, 'lineas_asm'):
            print(f"OK: Tiene lineas_asm con {len(gen.lineas_asm)} líneas")
            # Escribir las primeras líneas
            with open('salida/progfte.asm', 'w') as f:
                for line in gen.lineas_asm[:20]:
                    f.write(line + '\n')
            print("OK: Escribió primeras 20 líneas del ensamblador")
        else:
            print("No tiene atributo lineas_asm")
    
except Exception as e:
    print(f"EXCEPCION: {type(e).__name__}: {e}")
    traceback.print_exc()
