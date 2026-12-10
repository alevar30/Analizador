#!/usr/bin/env python3
import sys
sys.path.insert(0, 'src')
from analizador_lexico import AnalizadorLexico, AnalizadorSemantico

try:
    # 1. Analizador lexico
    analizador = AnalizadorLexico('entrada/progfte.txt')
    analizador.leer_archivo()
    analizador.depurar_codigo()
    analizador.analizar()
    
    print(f"Tokens: {len(analizador.lista_tokens)}")
    print(f"Simbolos: {len(analizador.tabla_simbolos)}")
    print(f"Errores lexicos: {len(analizador.errores)}")
    
    # 2. Analizador semantico
    sem = AnalizadorSemantico(analizador.lista_tokens, analizador.errores)
    sem.analizar()
    
    print(f"Variables: {len(sem.variables)}")
    print(f"Errores semanticos: {len(sem.errores)}")
    
    # 3. Generar código intermedio
    gen = GeneradorCodigoIntermedio(sem.ast)
    cuadruplos = gen.generar()
    print(f"Cuadruplos generados: {len(cuadruplos)}")
    
    # 4. Generar ensamblador
    asm_lines = gen.lineas_asm if hasattr(gen, 'lineas_asm') else []
    print(f"Líneas de ensamblador generadas: {len(asm_lines)}")
    
    # 5. Verificar contenido del ensamblador
    if asm_lines:
        with open('salida/progfte.asm', 'r') as f:
            contenido = f.read()
        # Buscar macros
        imp_cadena = contenido.count('IMP_CADENA')
        imp_entero = contenido.count('IMP_ENTERO')
        include_macros = 'INCLUDE macros' in contenido
        print(f"Llamadas IMP_CADENA en archivo: {imp_cadena}")
        print(f"Llamadas IMP_ENTERO en archivo: {imp_entero}")
        print(f"Include de macros: {include_macros}")
        
except Exception as e:
    print(f"Excepcion: {e}")
    import traceback
    traceback.print_exc()
