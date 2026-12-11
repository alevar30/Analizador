; ===========================================================================
; Inclusión de librería de macros PF2025
; ===========================================================================
INCLUDE macros\macros.lib

.MODEL SMALL
.STACK 100h

.DATA
    ; --- Variables globales ---
    V_unidades       DW 0          ; unidades (ent)
    V_i              DW 0          ; i (ent)
    V_nota           DW 0          ; nota (ent)
    V_suma           DW 0          ; suma (ent)
    V_promedio       DW 0          ; promedio (ent)
    ; --- Temporales de codigo intermedio ---
    T_t1             DW 0          ; t1
    T_t2             DW 0          ; t2
    T_t3             DW 0          ; t3
    ; --- Literales de cadena ---
    S_0              DB '          +================= PROMEDIO DE UN ALUMNO ==================+'
                     DB 0
    S_1              DB '          +----------------------------------------------------------+'
                     DB 0
    S_2              DB '          |          Unidades a evaluar (1-99)  : '
                     DB 0
    S_3              DB '          |          Cantidad invalida (1-99)   : '
                     DB 0
    S_4              DB '          |          Unidad                     : '
                     DB 0
    S_5              DB '          |          Calificacion (0-100)       : '
                     DB 0
    S_6              DB '          |          Nota invalida (0-100)      : '
                     DB 0
    S_7              DB '          +----------------------- RESULTADOS -----------------------+'
                     DB 0
    S_8              DB '          |          Unidades evaluadas ....... : '
                     DB 0
    S_9              DB '          |          Suma de calificaciones ... : '
                     DB 0
    S_10             DB '          |          Promedio ................. : '
                     DB 0
    S_11             DB '          |          Estado ................... : APROBADO           |'
                     DB 0
    S_12             DB '          |          Estado ................... : REPROBADO          |'
                     DB 0
    S_13             DB '          +==========================================================+'
                     DB 0
    ; --- Datos auxiliares de E/S (DOS INT 21h) ---
    _COL_ACT         DW 0          ; columna actual del cursor
    _TXT_DIV0        DB 'Error en ejecucion: division por cero', 0
    _DOS_INBUF       DB 253
    _DOS_INLEN       DB 0
    _DOS_INTXT       DB 254 DUP(0)

.CODE
MAIN PROC
    MOV AX, @DATA
    MOV DS, AX
    ; [12] param "          +================= PROMEDIO DE UN ALUMNO ==================+"
    ; [12] call impcad, 1
    IMP_CAD_LIT S_0
    ; [13] param "          +----------------------------------------------------------+"
    ; [13] call impcad, 1
    IMP_CAD_LIT S_1
    ; [14] param "          |          Unidades a evaluar (1-99)  : "
    ; [14] call impcad, 1
    IMP_CAD_LIT_FILA S_2
    ; [15] param unidades
    ; [15] call leerdig, 1
    LEER_DIG
    MOV V_unidades, AX
    ; [17] L1:
L_L1:
    ; [17] if unidades < 1 goto L3
    MOV AX, V_unidades
    CMP AX, 1
    JGE PASO_1
    JMP L_L3
PASO_1:
    ; [17] if unidades <= 99 goto L4
    MOV AX, V_unidades
    CMP AX, 99
    JG PASO_2
    JMP L_L4
PASO_2:
    ; [17] L3:
L_L3:
    ; [18] param "          |          Cantidad invalida (1-99)   : "
    ; [18] call impcad, 1
    IMP_CAD_LIT_FILA S_3
    ; [19] param unidades
    ; [19] call leerdig, 1
    LEER_DIG
    MOV V_unidades, AX
    ; [17] goto L1
    JMP L_L1
    ; [17] L4:
L_L4:
    ; [22] i = 1
    MOV AX, 1
    MOV V_i, AX
    ; [23] suma = 0
    MOV AX, 0
    MOV V_suma, AX
    ; [25] param "          +----------------------------------------------------------+"
    ; [25] call impcad, 1
    IMP_CAD_LIT S_1
    ; [26] L5:
L_L5:
    ; [26] if i > unidades goto L11
    MOV AX, V_i
    CMP AX, V_unidades
    JLE PASO_3
    JMP L_L11
PASO_3:
    ; [27] param "          |          Unidad                     : "
    ; [27] call impcad, 1
    IMP_CAD_LIT_FILA S_4
    ; [28] param i
    ; [28] call impdig, 1
    MOV AX, V_i
    IMP_DIG_FILA 69
    ; [29] param "          |          Calificacion (0-100)       : "
    ; [29] call impcad, 1
    IMP_CAD_LIT_FILA S_5
    ; [30] param nota
    ; [30] call leerdig, 1
    LEER_DIG
    MOV V_nota, AX
    ; [32] L7:
L_L7:
    ; [32] if nota < 0 goto L9
    MOV AX, V_nota
    CMP AX, 0
    JGE PASO_4
    JMP L_L9
PASO_4:
    ; [32] if nota <= 100 goto L10
    MOV AX, V_nota
    CMP AX, 100
    JG PASO_5
    JMP L_L10
PASO_5:
    ; [32] L9:
L_L9:
    ; [33] param "          |          Nota invalida (0-100)      : "
    ; [33] call impcad, 1
    IMP_CAD_LIT_FILA S_6
    ; [34] param nota
    ; [34] call leerdig, 1
    LEER_DIG
    MOV V_nota, AX
    ; [32] goto L7
    JMP L_L7
    ; [32] L10:
L_L10:
    ; [37] t1 = suma + nota
    MOV AX, V_suma
    ADD AX, V_nota
    MOV T_t1, AX
    ; [37] suma = t1
    MOV V_suma, AX
    ; [38] t2 = i + 1
    MOV AX, V_i
    ADD AX, 1
    MOV T_t2, AX
    ; [38] i = t2
    MOV V_i, AX
    ; [26] goto L5
    JMP L_L5
    ; [26] L11:
L_L11:
    ; [41] t3 = suma / unidades
    MOV AX, V_suma
    MOV BX, V_unidades
    CMP BX, 0
    JNE DIVOK_6
    JMP _ERR_DIV_CERO
DIVOK_6:
    CWD
    IDIV BX
    MOV T_t3, AX
    ; [41] promedio = t3
    MOV V_promedio, AX
    ; [43] param "          +----------------------- RESULTADOS -----------------------+"
    ; [43] call impcad, 1
    IMP_CAD_LIT S_7
    ; [44] param "          |          Unidades evaluadas ....... : "
    ; [44] call impcad, 1
    IMP_CAD_LIT_FILA S_8
    ; [45] param unidades
    ; [45] call impdig, 1
    MOV AX, V_unidades
    IMP_DIG_FILA 69
    ; [46] param "          |          Suma de calificaciones ... : "
    ; [46] call impcad, 1
    IMP_CAD_LIT_FILA S_9
    ; [47] param suma
    ; [47] call impdig, 1
    MOV AX, V_suma
    IMP_DIG_FILA 69
    ; [48] param "          |          Promedio ................. : "
    ; [48] call impcad, 1
    IMP_CAD_LIT_FILA S_10
    ; [49] param t3
    ; [49] call impdig, 1
    MOV AX, T_t3
    IMP_DIG_FILA 69
    ; [51] if t3 < 70 goto L13
    MOV AX, T_t3
    CMP AX, 70
    JGE PASO_7
    JMP L_L13
PASO_7:
    ; [52] param "          |          Estado ................... : APROBADO           |"
    ; [52] call impcad, 1
    IMP_CAD_LIT S_11
    ; [51] goto L14
    JMP L_L14
    ; [51] L13:
L_L13:
    ; [54] param "          |          Estado ................... : REPROBADO          |"
    ; [54] call impcad, 1
    IMP_CAD_LIT S_12
    ; [51] L14:
L_L14:
    ; [57] param "          +==========================================================+"
    ; [57] call impcad, 1
    IMP_CAD_LIT S_13
    ; Fin del programa PF2025
    MOV AX, 4C00h
    INT 21h

    ; Manejo de division por cero en tiempo de ejecucion
_ERR_DIV_CERO:
    MOV SI, OFFSET _TXT_DIV0
    CALL _PRINT_STR
    CALL _PRINT_NL
    MOV AX, 4C01h
    INT 21h
MAIN ENDP

_PRINT_NL PROC
    PUSH AX
    PUSH DX
    MOV AH, 02h
    MOV DL, 0Dh
    INT 21h
    MOV DL, 0Ah
    INT 21h
    MOV _COL_ACT, 0
    POP DX
    POP AX
    RET
_PRINT_NL ENDP

; Entrada: SI = offset de cadena terminada en 0
_PRINT_STR PROC
    PUSH AX
    PUSH DX
    PUSH SI
_PS_LOOP:
    MOV AL, [SI]
    CMP AL, 0
    JE _PS_FIN
    MOV DL, AL
    MOV AH, 02h
    INT 21h
    INC _COL_ACT
    INC SI
    JMP _PS_LOOP
_PS_FIN:
    POP SI
    POP DX
    POP AX
    RET
_PRINT_STR ENDP

; Entrada: AX = entero con signo de 16 bits
_PRINT_INT PROC
    PUSH AX
    PUSH BX
    PUSH CX
    PUSH DX
    CMP AX, 0
    JGE _PI_POS
    PUSH AX
    MOV AH, 02h
    MOV DL, '-'
    INT 21h
    INC _COL_ACT
    POP AX
    NEG AX
_PI_POS:
    XOR CX, CX
    MOV BX, 10
_PI_DIV:
    XOR DX, DX
    DIV BX
    PUSH DX
    INC CX
    CMP AX, 0
    JNE _PI_DIV
_PI_OUT:
    POP DX
    ADD DL, '0'
    MOV AH, 02h
    INT 21h
    INC _COL_ACT
    LOOP _PI_OUT
    POP DX
    POP CX
    POP BX
    POP AX
    RET
_PRINT_INT ENDP

; Cierra una fila del marco: BX = columna del borde derecho
_FIN_FILA PROC
    PUSH AX
    PUSH CX
    PUSH DX
    MOV CX, BX
    SUB CX, _COL_ACT
    JLE _FF_BORDE
_FF_BUCLE:
    MOV DL, 20h
    MOV AH, 02h
    INT 21h
    LOOP _FF_BUCLE
_FF_BORDE:
    MOV DL, '|'
    MOV AH, 02h
    INT 21h
    CALL _PRINT_NL
    POP DX
    POP CX
    POP AX
    RET
_FIN_FILA ENDP

; Salida: AX = entero con signo de 16 bits leido
_READ_INT PROC
    PUSH BX
    PUSH CX
    PUSH DX
    PUSH SI
    MOV _DOS_INBUF, 253
    MOV _DOS_INLEN, 0
    MOV DX, OFFSET _DOS_INBUF
    MOV AH, 0Ah
    INT 21h
    ; El Enter ya avanzo el cursor: no se agrega otro salto
    MOV _COL_ACT, 0
    XOR CH, CH
    MOV CL, _DOS_INLEN
    MOV SI, OFFSET _DOS_INTXT
    XOR AX, AX
    XOR BX, BX
_RI_SKIP:
    CMP CX, 0
    JE _RI_DONE
    MOV DL, [SI]
    CMP DL, ' '
    JE _RI_NEXT_SKIP
    CMP DL, 09h
    JNE _RI_SIGN
_RI_NEXT_SKIP:
    INC SI
    DEC CX
    JMP _RI_SKIP
_RI_SIGN:
    CMP DL, '-'
    JNE _RI_CHK_PLUS
    MOV BL, 1
    INC SI
    DEC CX
    JMP _RI_DIGITS
_RI_CHK_PLUS:
    CMP DL, '+'
    JNE _RI_DIGITS
    INC SI
    DEC CX
_RI_DIGITS:
    CMP CX, 0
    JE _RI_APPLY_SIGN
    MOV DL, [SI]
    CMP DL, '0'
    JB _RI_APPLY_SIGN
    CMP DL, '9'
    JA _RI_APPLY_SIGN
    PUSH DX
    PUSH CX
    MOV CX, 10
    MUL CX
    POP CX
    POP DX
    SUB DL, '0'
    XOR DH, DH
    ADD AX, DX
    INC SI
    DEC CX
    JMP _RI_DIGITS
_RI_APPLY_SIGN:
    CMP BL, 1
    JNE _RI_DONE
    NEG AX
_RI_DONE:
    POP SI
    POP DX
    POP CX
    POP BX
    RET
_READ_INT ENDP

END MAIN
