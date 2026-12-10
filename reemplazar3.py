#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Script para reemplazar la función _traducir_llamada
en el archivo analizador_lexico.py
"""

with open('src/analizador_lexico.py', 'r', encoding='utf-8') as f:
    content = f.read()

# Leer la función exacta desde el archivo de respaldo
with open('func_actual.txt', 'r', encoding='utf-8') as f:
    actual_func = f.read()

# Nueva función con macros
new_func = """    def _traducir_llamada(self, funcion, arg):
        if arg is None:
            return
        tipo_arg = self._tipo_de(arg)

        if funcion == 'impcad':
            self._emit('    IMP_CADENA {0}'.format(self._operando_valor(arg)))
            self.requiere.add('PRINT_STR')

        elif funcion == 'impdig':
            if tipo_arg == 'cad':
                self._emit('    IMP_CADENA {0}'.format(self._operando_valor(arg)))
                self.requiere.add('PRINT_STR')
            else:
                self._cargar_ax(arg)
                self._emit('    IMP_ENTERO')
                self.requiere.add('PRINT_INT')
            self._emit('    CALL _PRINT_NL')
            self.requiere.add('PRINT_NL')

        elif funcion == 'impBool':
            if tipo_arg == 'cad':
                self._emit('    IMP_CADENA {0}'.format(self._operando_valor(arg)))
                self.requiere.add('PRINT_STR')
            else:
                self._cargar_ax(arg)
                self._emit('    CMP AX, 0')
                self._emit('    JE _IMP_FALSE')
                self._emit('    IMP_CADENA OFFSET _TXT_TRUE')
                self.requiere.add('PRINT_STR')
                self._emit('    JMP _IMP_END')
                self._emit('_IMP_FALSE:')
                self._emit('    IMP_CADENA OFFSET _TXT_FALSE')
                self.requiere.add('PRINT_STR')
                self._emit('_IMP_END:')
            self._emit('    CALL _PRINT_NL')
            self.requiere.add('PRINT_NL')

        elif funcion == 'leerdig':
            if arg not in self.mapa_vars or tipo_arg != 'ent':
                msg = "Llamada leerdig('{0}') omitida: se requiere variable ent (error semantico previo)".format(arg)
                self.advertencias.append(msg)
                self._emit("    ; [OMITIDO] {}".format(msg))
            else:
                self._emit('    LEER_ENTERO_AX')
                self._emit('    ASIGNAR {0}, AL'.format(arg))
                self.requiere.add('READ_INT')

        elif funcion == 'leercad':
            if tipo_arg != 'cad' or arg not in self.mapa_bufs:
                msg = "Llamada leercad('{0}') omitida: se requiere variable cad".format(arg)
                self.advertencias.append(msg)
                self._emit("    ; [OMITIDO] {}".format(msg))
            else:
                self._emit('    LEER_CADENA _DOS_INBUF, 256')
                self._emit('    ASIGNAR {0}, SI'.format(arg))
                self.requiere.add('READ_STR')"""

# Reemplazo simple de string
if actual_func in content:
    new_content = content.replace(actual_func, new_func)
    with open('src/analizador_lexico.py', 'w', encoding='utf-8') as f:
        f.write(new_content)
    print('Reemplazo completado exitosamente')
else:
    print('La función real no se encontró en el contenido')
    # Mostrar qué dice la primera línea de la función real
    print('Primera línea de la función real:')
    for line in actual_func.split('\n')[:2]:
        print(repr(line))
