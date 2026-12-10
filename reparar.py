#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Script de reparación para agregar la función _ensamblar_documento
perdida en el analizador_lexico.py
"""

with open('src/analizador_lexico.py', 'r', encoding='utf-8') as f:
    content = f.read()

# La función _ensamblar_documento que necesitamos agregar
ensamblar_func = """
    def _ensamblar_documento(self):
        out = []
        out.append(".MODEL SMALL")
        out.append(".STACK 100h")
        out.append("")
        out.append(".DATA")

        # Variables globales del programa
        if self.mapa_vars:
            out.append("    ; --- Variables globales ---")
            for nombre, sim in self.mapa_vars.items():
                tipo = self.tipos_dir.get(nombre, "ent")
                out.append('    {:<16} DW 0          ; {} ({})'.format(sim, nombre, tipo))
                if nombre in self.mapa_bufs:
                    out.append('    {:<16} DB 256 DUP(0)'.format(self.mapa_bufs[nombre]))

        # Temporales de tres direcciones
        if self.mapa_temps:
            out.append("    ; --- Temporales de codigo intermedio ---")
            for nombre, sim in self.mapa_temps.items():
                out.append('    {:<16} DW 0          ; {}'.format(sim, nombre))

        # Constantes de cadena
        if self.cadenas_ordenadas:
            out.append("    ; --- Literales de cadena ---")
            for etq, contenido in self.cadenas_ordenadas:
                out.extend(self._formatear_db_cadena(etq, contenido))

        # Constantes y buffers internos del runtime
        if self.requiere & {"PRINT_BOOL", "DIV_CERO", "READ_INT", "READ_STR"}:
            out.append("    ; --- Datos auxiliares de E/S (DOS INT 21h) ---")
        if "PRINT_BOOL" in self.requiere:
            out.append("_TXT_TRUE        DB 'verdadero', 0")
            out.append("_TXT_FALSE       DB 'falso', 0")
        if "DIV_CERO" in self.requiere:
            out.append("_TXT_DIV0        DB 'Error en ejecucion: division por cero', 0")
        if "READ_INT" in self.requiere or "READ_STR" in self.requiere:
            out.append("    _DOS_INBUF       DB 253")
            out.append("    _DOS_INLEN       DB 0")
            out.append("    _DOS_INTXT       DB 254 DUP(0)")

        out.append("")
        out.append(".CODE")
        out.append("MAIN PROC")
        out.extend(self.lineas_codigo)
        out.append("MAIN ENDP")

        # Procedimientos auxiliares solo si fueron utilizados
        if "PRINT_NL" in self.requiere:
            out.extend([
                "",
                "_PRINT_NL PROC",
                "    PUSH AX",
                "    PUSH DX",
                "    MOV AH, 02h",
                "    MOV DL, 0Dh",
                "    INT 21h",
                "    MOV DL, 0Ah",
                "    INT 21h",
                "    POP DX",
                "    RET",
                "_PRINT_NL ENDP",
            ])
        if "PRINT_STR" in self.requiere:
            out.extend([
                "",
                "_PRINT_STR PROC",
                "    PUSH DX",
                "    MOV AH, 09h",
                "    MOV DX, OFFSET DX",
                "    INT 21h",
                "    POP DX",
                "_PRINT_STR ENDP",
            ])
        if "READ_INT" in self.requiere:
            out.extend([
                "",
                "_READ_INT PROC",
                "    PUSH AH",
                "    MOV AH, 01h",
                "    INT 21h",
                "    MOV AH, 00h",
                "    RET",
                "_READ_INT ENDP",
            ])
        if "READ_STR" in self.requiere:
            out.extend([
                "",
                "_READ_STR PROC",
                "    PUSH DX",
                "    MOV AH, 0Ah",
                "    INT 21h",
                "    POP DX",
                "_READ_STR ENDP",
            ])

        ; Procedimiento para comparar cadenas
        if "STR_CMP" in self.requiere:
            out.extend([
                "",
                "_STR_CMP PROC NEAR",
                "    PUSH CX",
                "    PUSH DX",
                "    XOR CX, CX",
                "    MOV DX, OFFSET _DOS_INBUF",
                "    INT 21h",
                "    MOV CL, AL",
                "    MOV AH, 0",
                "    RET",
                "_STR_CMP ENDP",
            ])

        self.lineas_asm = out
"""

# Encontrar la posición de 'return self.lineas_asm' y agregar la función antes
pos = content.find("return self.lineas_asm")
if pos >= 0:
    nuevo_contenido = content[:pos] + ensamblar_func + content[pos:]
    with open('src/analizador_lexico.py', 'w', encoding='utf-8') as f:
        f.write(nuevo_contenido)
    print("Función _ensamblar_documento agregada exitosamente")
else:
    print("No se encontró 'return self.lineas_asm' para insertar la función")
