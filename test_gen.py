#!/usr/bin/env python3
import sys
sys.path.insert(0, 'src')
from analizador_lexico import AnalizadorLexico

try:
    analizador = AnalizadorLexico('entrada/progfte.txt')
    analizador.leer_archivo()
    analizador.depurar_codigo()
    analizador.analizar()
    
    print(f"Tokens: {len(analizador.lista_tokens)}")
    print(f"Simbolos: {len(analizador.tabla_simbolos)}")
    print(f"Errores lexicos: {len(analizador.errores)}")
    
    # Intentar generar código intermedio
    if hasattr(analizador, 'semantico') and analizador.semantico:
        print(f"Variables: {len(analizador.semantico.variables)}")
        print(f"Errores semanticos: {len(analizador.semantico.errores)}")
    
    # Generar código intermedio
    from analizador_lexico import GeneradorCodigoIntermedio
    gen = GeneradorCodigoIntermedio(analizador.ast)
    cuadruplos = gen.generar()
    print(f"Cuadruplos generados: {len(cuadruplos)}")
    
    # Generar ensamblador
    asm_lines = gen.generar_asm()
    print(f"Líneas de ensamblador: {len(asm_lines)}")
    
except Exception as e:
    print(f"Excepcion: {e}")
    import traceback
    traceback.print_exc()
