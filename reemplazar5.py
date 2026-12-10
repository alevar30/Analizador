#!/usr/bin/env python3
import sys

with open('src/analizador_lexico.py', 'r', encoding='utf-8') as f:
    content = f.read()

# El viejo contenido exacto de _traducir_llamada (basado en el contenido real del archivo)
# Capturado de las líneas 2680-2736 del archivo actual
old_func = """    def _traducir_llamada(self, funcion, arg):
        if arg is None:
            return
        tipo_arg = self._tipo_de(arg)

        if funcion == 'impcad':
            self._emit(f'    MOV SI, {self._operando_valor(arg)}')
            self._emit('    CALL _PRINT_STR')
            self._emit('    CALL _PRINT_NL')
            self.requiere.update({'PRINT_STR', 'PRINT_NL'})

        elif funcion == 'impdig':
            if tipo_arg == 'cad':
                self._emit(f'    MOV SI, {self._operando_valor(arg)}')
                self._emit('    CALL _PRINT_STR')
                self.requiere.add('PRINT_STR')
            else:
                self._cargar_ax(arg)
                self._emit('    CALL _PRINT_INT')
                self.requiere.add('PRINT_INT')
            self._emit('    CALL _PRINT_NL')
            self.requiere.add('PRINT_NL')

        elif funcion == 'impBool':
            if tipo_arg == 'cad':
                self._emit(f'    MOV SI, {self._operando_valor(arg)}')
                self._emit('    CALL _PRINT_STR')
                self.requiere.add('PRINT_STR')
            else:
                self._cargar_ax(arg)
                self._emit('    CALL _PRINT_BOOL')
                self.requiere.update({'PRINT_BOOL', 'PRINT_STR'})
            self._emit('    CALL _PRINT_NL')
            self.requiere.add('PRINT_NL')

        elif funcion == 'leerdig':
            if arg not in self.mapa_vars or tipo_arg != 'ent':
                msg = "Llamada leerdig('{0}') omitida: se requiere variable ent (error semantico previo)".format(arg)
                self.advertencias.append(msg)
                self._emit("    ; [OMITIDO] {}".format(msg))
            else:
                self._emit('    CALL _READ_INT')
                self._emit(f'    MOV {self._destino_mem(arg)}, AX')
                self.requiere.update({'READ_INT', 'PRINT_NL'})

        elif funcion == 'leercad':
            if tipo_arg != 'cad' or arg not in self.mapa_bufs:
                msg = "Llamada leercad('{0}') omitida: se requiere variable cad".format(arg)
                self.advertencias.append(msg)
                self._emit("    ; [OMITIDO] {}".format(msg))
            else:
                buf = self.mapa_bufs[arg]
                self._emit(f'    MOV DI, OFFSET {buf}')
                self._emit('    CALL _READ_STR')
                self._emit(f'    MOV AX, OFFSET {buf}')
                self._emit(f'    MOV {self.mapa_vars[arg]}, AX')
                self.requiere.update({'READ_STR', 'PRINT_NL'})"""

# Nuevo contenido con macros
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

if old_func in content:
    new_content = content.replace(old_func, new_func)
    with open('src/analizador_lexico.py', 'w', encoding='utf-8') as f:
        f.write(new_content)
    print('Reemplazo completado exitosamente')
else:
    print('No se encontró el contenido antiguo para reemplazar')
    # Mostrar posición de la función
    idx = content.find('def _traducir_llamada')
    if idx >= 0:
        print('Función encontrada en posición', idx)
        # Mostrar los primeros 150 caracteres
        print('Contexto:', repr(content[idx:idx+150]))
