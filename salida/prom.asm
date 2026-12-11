; ===========================================================================
; Inclusión de librería de macros PF2025
; ===========================================================================
INCLUDE macros\macros.lib

.MODEL SMALL
.STACK 100h

.DATA
    ; --- Variables globales ---
    V_alumnos        DW 0          ; alumnos (ent)
    V_i              DW 0          ; i (ent)
    V_nota           DW 0          ; nota (ent)
    V_suma           DW 0          ; suma (ent)
    V_promedio       DW 0          ; promedio (ent)
    V_mayor          DW 0          ; mayor (ent)
    V_menor          DW 0          ; menor (ent)
    V_aprobados      DW 0          ; aprobados (ent)
    V_reprobados     DW 0          ; reprobados (ent)
    ; --- Temporales de codigo intermedio ---
    T_t1             DW 0          ; t1
    T_t2             DW 0          ; t2
    T_t3             DW 0          ; t3
    T_t4             DW 0          ; t4
    T_t5             DW 0          ; t5
    ; --- Literales de cadena ---
    S_0              DB '          +=============== PROMEDIO DE CALIFICACIONES ===============+'
                     DB 0
    S_1              DB '          +----------------------------------------------------------+'
                     DB 0
    S_2              DB '          |          Cuantos alumnos (1-99)     : '
                     DB 0
    S_3              DB '          |          Cantidad invalida (1-99)   : '
                     DB 0
    S_4              DB '          |          Alumno                     : '
                     DB 0
    S_5              DB '          |          Nota del alumno            : '
                     DB 0
    S_6              DB '          |          Nota invalida (0-100)      : '
                     DB 0
    S_7              DB '          +----------------------- RESULTADOS -----------------------+'
                     DB 0
    S_8              DB '          |          Alumnos .................. : '
                     DB 0
    S_9              DB '          |          Suma de notas ............ : '
                     DB 0
    S_10             DB '          |          Promedio (entero) ........ : '
                     DB 0
    S_11             DB '          |          Nota mayor ............... : '
                     DB 0
    S_12             DB '          |          Nota menor ............... : '
                     DB 0
    S_13             DB '          |          Aprobados ................ : '
                     DB 0
    S_14             DB '          |          Reprobados ............... : '
                     DB 0
    S_15             DB '          +==========================================================+'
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
    ; [13] param "          +=============== PROMEDIO DE CALIFICACIONES ===============+"
    ; [13] call impcad, 1
    IMP_CAD_LIT S_0
    ; [14] param "          +----------------------------------------------------------+"
    ; [14] call impcad, 1
    IMP_CAD_LIT S_1
    ; [15] param "          |          Cuantos alumnos (1-99)     : "
    ; [15] call impcad, 1
    IMP_CAD_LIT_FILA S_2
    ; [16] param alumnos
    ; [16] call leerdig, 1
    LEER_DIG
    MOV V_alumnos, AX
    ; [18] L1:
L_L1:
    ; [18] if alumnos < 1 goto L3
    MOV AX, V_alumnos
    CMP AX, 1
    JGE PASO_1
    JMP L_L3
PASO_1:
    ; [18] if alumnos <= 99 goto L4
    MOV AX, V_alumnos
    CMP AX, 99
    JG PASO_2
    JMP L_L4
PASO_2:
    ; [18] L3:
L_L3:
    ; [19] param "          |          Cantidad invalida (1-99)   : "
    ; [19] call impcad, 1
    IMP_CAD_LIT_FILA S_3
    ; [20] param alumnos
    ; [20] call leerdig, 1
    LEER_DIG
    MOV V_alumnos, AX
    ; [18] goto L1
    JMP L_L1
    ; [18] L4:
L_L4:
    ; [23] i = 1
    MOV AX, 1
    MOV V_i, AX
    ; [24] suma = 0
    MOV AX, 0
    MOV V_suma, AX
    ; [25] aprobados = 0
    MOV V_aprobados, AX
    ; [26] reprobados = 0
    MOV V_reprobados, AX
    ; [27] mayor = 0
    MOV V_mayor, AX
    ; [28] menor = 100
    MOV AX, 100
    MOV V_menor, AX
    ; [30] param "          +----------------------------------------------------------+"
    ; [30] call impcad, 1
    IMP_CAD_LIT S_1
    ; [31] L5:
L_L5:
    ; [31] if i > alumnos goto L18
    MOV AX, V_i
    CMP AX, V_alumnos
    JLE PASO_3
    JMP L_L18
PASO_3:
    ; [32] param "          |          Alumno                     : "
    ; [32] call impcad, 1
    IMP_CAD_LIT_FILA S_4
    ; [33] param i
    ; [33] call impdig, 1
    MOV AX, V_i
    IMP_DIG_FILA 69
    ; [34] param "          |          Nota del alumno            : "
    ; [34] call impcad, 1
    IMP_CAD_LIT_FILA S_5
    ; [35] param nota
    ; [35] call leerdig, 1
    LEER_DIG
    MOV V_nota, AX
    ; [37] L7:
L_L7:
    ; [37] if nota < 0 goto L9
    MOV AX, V_nota
    CMP AX, 0
    JGE PASO_4
    JMP L_L9
PASO_4:
    ; [37] if nota <= 100 goto L10
    MOV AX, V_nota
    CMP AX, 100
    JG PASO_5
    JMP L_L10
PASO_5:
    ; [37] L9:
L_L9:
    ; [38] param "          |          Nota invalida (0-100)      : "
    ; [38] call impcad, 1
    IMP_CAD_LIT_FILA S_6
    ; [39] param nota
    ; [39] call leerdig, 1
    LEER_DIG
    MOV V_nota, AX
    ; [37] goto L7
    JMP L_L7
    ; [37] L10:
L_L10:
    ; [42] t1 = suma + nota
    MOV AX, V_suma
    ADD AX, V_nota
    MOV T_t1, AX
    ; [42] suma = t1
    MOV V_suma, AX
    ; [43] if nota <= mayor goto L12
    MOV AX, V_nota
    CMP AX, V_mayor
    JG PASO_6
    JMP L_L12
PASO_6:
    ; [44] mayor = nota
    MOV AX, V_nota
    MOV V_mayor, AX
    ; [43] L12:
L_L12:
    ; [46] if nota >= menor goto L14
    MOV AX, V_nota
    CMP AX, V_menor
    JL PASO_7
    JMP L_L14
PASO_7:
    ; [47] menor = nota
    MOV AX, V_nota
    MOV V_menor, AX
    ; [46] L14:
L_L14:
    ; [49] if nota < 70 goto L16
    MOV AX, V_nota
    CMP AX, 70
    JGE PASO_8
    JMP L_L16
PASO_8:
    ; [50] t2 = aprobados + 1
    MOV AX, V_aprobados
    ADD AX, 1
    MOV T_t2, AX
    ; [50] aprobados = t2
    MOV V_aprobados, AX
    ; [49] goto L17
    JMP L_L17
    ; [49] L16:
L_L16:
    ; [52] t3 = reprobados + 1
    MOV AX, V_reprobados
    ADD AX, 1
    MOV T_t3, AX
    ; [52] reprobados = t3
    MOV V_reprobados, AX
    ; [49] L17:
L_L17:
    ; [54] t4 = i + 1
    MOV AX, V_i
    ADD AX, 1
    MOV T_t4, AX
    ; [54] i = t4
    MOV V_i, AX
    ; [31] goto L5
    JMP L_L5
    ; [31] L18:
L_L18:
    ; [57] t5 = suma / alumnos
    MOV AX, V_suma
    MOV BX, V_alumnos
    CMP BX, 0
    JNE DIVOK_9
    JMP _ERR_DIV_CERO
DIVOK_9:
    CWD
    IDIV BX
    MOV T_t5, AX
    ; [57] promedio = t5
    MOV V_promedio, AX
    ; [59] param "          +----------------------- RESULTADOS -----------------------+"
    ; [59] call impcad, 1
    IMP_CAD_LIT S_7
    ; [60] param "          |          Alumnos .................. : "
    ; [60] call impcad, 1
    IMP_CAD_LIT_FILA S_8
    ; [61] param alumnos
    ; [61] call impdig, 1
    MOV AX, V_alumnos
    IMP_DIG_FILA 69
    ; [62] param "          |          Suma de notas ............ : "
    ; [62] call impcad, 1
    IMP_CAD_LIT_FILA S_9
    ; [63] param suma
    ; [63] call impdig, 1
    MOV AX, V_suma
    IMP_DIG_FILA 69
    ; [64] param "          |          Promedio (entero) ........ : "
    ; [64] call impcad, 1
    IMP_CAD_LIT_FILA S_10
    ; [65] param t5
    ; [65] call impdig, 1
    MOV AX, T_t5
    IMP_DIG_FILA 69
    ; [66] param "          |          Nota mayor ............... : "
    ; [66] call impcad, 1
    IMP_CAD_LIT_FILA S_11
    ; [67] param mayor
    ; [67] call impdig, 1
    MOV AX, V_mayor
    IMP_DIG_FILA 69
    ; [68] param "          |          Nota menor ............... : "
    ; [68] call impcad, 1
    IMP_CAD_LIT_FILA S_12
    ; [69] param menor
    ; [69] call impdig, 1
    MOV AX, V_menor
    IMP_DIG_FILA 69
    ; [70] param "          |          Aprobados ................ : "
    ; [70] call impcad, 1
    IMP_CAD_LIT_FILA S_13
    ; [71] param aprobados
    ; [71] call impdig, 1
    MOV AX, V_aprobados
    IMP_DIG_FILA 69
    ; [72] param "          |          Reprobados ............... : "
    ; [72] call impcad, 1
    IMP_CAD_LIT_FILA S_14
    ; [73] param reprobados
    ; [73] call impdig, 1
    MOV AX, V_reprobados
    IMP_DIG_FILA 69
    ; [75] param "          +==========================================================+"
    ; [75] call impcad, 1
    IMP_CAD_LIT S_15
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
