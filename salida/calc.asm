; ===========================================================================
; Inclusión de librería de macros PF2025
; ===========================================================================
INCLUDE macros\macros.lib

.MODEL SMALL
.STACK 100h

.DATA
    ; --- Variables globales ---
    V_num1           DW 0          ; num1 (ent)
    V_num2           DW 0          ; num2 (ent)
    V_suma           DW 0          ; suma (ent)
    V_resta          DW 0          ; resta (ent)
    V_multiplicacion DW 0          ; multiplicacion (ent)
    V_division       DW 0          ; division (ent)
    V_opcion         DW 0          ; opcion (ent)
    ; --- Temporales de codigo intermedio ---
    T_t1             DW 0          ; t1
    T_t2             DW 0          ; t2
    T_t3             DW 0          ; t3
    T_t4             DW 0          ; t4
    ; --- Literales de cadena ---
    S_0              DB '          +=============== CALCULADORA BASICA PF2025 ================+'
                     DB 0
    S_1              DB '          +----------------------------------------------------------+'
                     DB 0
    S_2              DB '          |          Primer numero              : '
                     DB 0
    S_3              DB '          |          Segundo numero             : '
                     DB 0
    S_4              DB '          +------------------ MENU DE OPERACIONES -------------------+'
                     DB 0
    S_5              DB '          |                1) Suma                                   |'
                     DB 0
    S_6              DB '          |                2) Resta                                  |'
                     DB 0
    S_7              DB '          |                3) Multiplicacion                         |'
                     DB 0
    S_8              DB '          |                4) Division                               |'
                     DB 0
    S_9              DB '          |          Seleccione una opcion      : '
                     DB 0
    S_10             DB '          |          Opcion no valida (1-4)     : '
                     DB 0
    S_11             DB '          +----------------------- RESULTADOS -----------------------+'
                     DB 0
    S_12             DB '          |          Operacion elegida ........ : Suma               |'
                     DB 0
    S_13             DB '          |          Operacion elegida ........ : Resta              |'
                     DB 0
    S_14             DB '          |          Operacion elegida ........ : Multiplicacion     |'
                     DB 0
    S_15             DB '          |          Operacion elegida ........ : Division           |'
                     DB 0
    S_16             DB '          |          Suma ..................... : '
                     DB 0
    S_17             DB '          |          Resta .................... : '
                     DB 0
    S_18             DB '          |          Multiplicacion ........... : '
                     DB 0
    S_19             DB '          |          Division ................. : no definida (b=0)  |'
                     DB 0
    S_20             DB '          |          Division ................. : '
                     DB 0
    S_21             DB '          +==========================================================+'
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
    ; [13] param "          +=============== CALCULADORA BASICA PF2025 ================+"
    ; [13] call impcad, 1
    IMP_CAD_LIT S_0
    ; [14] param "          +----------------------------------------------------------+"
    ; [14] call impcad, 1
    IMP_CAD_LIT S_1
    ; [15] param "          |          Primer numero              : "
    ; [15] call impcad, 1
    IMP_CAD_LIT_FILA S_2
    ; [16] param num1
    ; [16] call leerdig, 1
    LEER_DIG
    MOV V_num1, AX
    ; [17] param "          +----------------------------------------------------------+"
    ; [17] call impcad, 1
    IMP_CAD_LIT S_1
    ; [18] param "          |          Segundo numero             : "
    ; [18] call impcad, 1
    IMP_CAD_LIT_FILA S_3
    ; [19] param num2
    ; [19] call leerdig, 1
    LEER_DIG
    MOV V_num2, AX
    ; [20] param "          +----------------------------------------------------------+"
    ; [20] call impcad, 1
    IMP_CAD_LIT S_1
    ; [21] param "          +------------------ MENU DE OPERACIONES -------------------+"
    ; [21] call impcad, 1
    IMP_CAD_LIT S_4
    ; [22] param "          |                1) Suma                                   |"
    ; [22] call impcad, 1
    IMP_CAD_LIT S_5
    ; [23] param "          |                2) Resta                                  |"
    ; [23] call impcad, 1
    IMP_CAD_LIT S_6
    ; [24] param "          |                3) Multiplicacion                         |"
    ; [24] call impcad, 1
    IMP_CAD_LIT S_7
    ; [25] param "          |                4) Division                               |"
    ; [25] call impcad, 1
    IMP_CAD_LIT S_8
    ; [26] param "          |          Seleccione una opcion      : "
    ; [26] call impcad, 1
    IMP_CAD_LIT_FILA S_9
    ; [27] param opcion
    ; [27] call leerdig, 1
    LEER_DIG
    MOV V_opcion, AX
    ; [29] L1:
L_L1:
    ; [29] if opcion < 1 goto L3
    MOV AX, V_opcion
    CMP AX, 1
    JGE PASO_1
    JMP L_L3
PASO_1:
    ; [29] if opcion <= 4 goto L4
    MOV AX, V_opcion
    CMP AX, 4
    JG PASO_2
    JMP L_L4
PASO_2:
    ; [29] L3:
L_L3:
    ; [30] param "          +----------------------------------------------------------+"
    ; [30] call impcad, 1
    IMP_CAD_LIT S_1
    ; [31] param "          |          Opcion no valida (1-4)     : "
    ; [31] call impcad, 1
    IMP_CAD_LIT_FILA S_10
    ; [32] param opcion
    ; [32] call leerdig, 1
    LEER_DIG
    MOV V_opcion, AX
    ; [29] goto L1
    JMP L_L1
    ; [29] L4:
L_L4:
    ; [35] t1 = num1 + num2
    MOV AX, V_num1
    ADD AX, V_num2
    MOV T_t1, AX
    ; [35] suma = t1
    MOV V_suma, AX
    ; [36] t2 = num1 - num2
    MOV AX, V_num1
    SUB AX, V_num2
    MOV T_t2, AX
    ; [36] resta = t2
    MOV V_resta, AX
    ; [37] t3 = num1 * num2
    MOV AX, V_num1
    MOV BX, V_num2
    IMUL BX
    MOV T_t3, AX
    ; [37] multiplicacion = t3
    MOV V_multiplicacion, AX
    ; [38] division = 0
    MOV AX, 0
    MOV V_division, AX
    ; [40] param "          +----------------------- RESULTADOS -----------------------+"
    ; [40] call impcad, 1
    IMP_CAD_LIT S_11
    ; [41] if opcion != 1 goto L6
    MOV AX, V_opcion
    CMP AX, 1
    JE PASO_3
    JMP L_L6
PASO_3:
    ; [42] param "          |          Operacion elegida ........ : Suma               |"
    ; [42] call impcad, 1
    IMP_CAD_LIT S_12
    ; [41] L6:
L_L6:
    ; [44] if opcion != 2 goto L8
    MOV AX, V_opcion
    CMP AX, 2
    JE PASO_4
    JMP L_L8
PASO_4:
    ; [45] param "          |          Operacion elegida ........ : Resta              |"
    ; [45] call impcad, 1
    IMP_CAD_LIT S_13
    ; [44] L8:
L_L8:
    ; [47] if opcion != 3 goto L10
    MOV AX, V_opcion
    CMP AX, 3
    JE PASO_5
    JMP L_L10
PASO_5:
    ; [48] param "          |          Operacion elegida ........ : Multiplicacion     |"
    ; [48] call impcad, 1
    IMP_CAD_LIT S_14
    ; [47] L10:
L_L10:
    ; [50] if opcion != 4 goto L12
    MOV AX, V_opcion
    CMP AX, 4
    JE PASO_6
    JMP L_L12
PASO_6:
    ; [51] param "          |          Operacion elegida ........ : Division           |"
    ; [51] call impcad, 1
    IMP_CAD_LIT S_15
    ; [50] L12:
L_L12:
    ; [54] param "          |          Suma ..................... : "
    ; [54] call impcad, 1
    IMP_CAD_LIT_FILA S_16
    ; [55] param suma
    ; [55] call impdig, 1
    MOV AX, V_suma
    IMP_DIG_FILA 69
    ; [56] param "          |          Resta .................... : "
    ; [56] call impcad, 1
    IMP_CAD_LIT_FILA S_17
    ; [57] param resta
    ; [57] call impdig, 1
    MOV AX, V_resta
    IMP_DIG_FILA 69
    ; [58] param "          |          Multiplicacion ........... : "
    ; [58] call impcad, 1
    IMP_CAD_LIT_FILA S_18
    ; [59] param multiplicacion
    ; [59] call impdig, 1
    MOV AX, V_multiplicacion
    IMP_DIG_FILA 69
    ; [61] if num2 != 0 goto L14
    MOV AX, V_num2
    CMP AX, 0
    JE PASO_7
    JMP L_L14
PASO_7:
    ; [62] param "          |          Division ................. : no definida (b=0)  |"
    ; [62] call impcad, 1
    IMP_CAD_LIT S_19
    ; [61] goto L15
    JMP L_L15
    ; [61] L14:
L_L14:
    ; [64] t4 = num1 / num2
    MOV AX, V_num1
    MOV BX, V_num2
    CMP BX, 0
    JNE DIVOK_8
    JMP _ERR_DIV_CERO
DIVOK_8:
    CWD
    IDIV BX
    MOV T_t4, AX
    ; [64] division = t4
    MOV V_division, AX
    ; [65] param "          |          Division ................. : "
    ; [65] call impcad, 1
    IMP_CAD_LIT_FILA S_20
    ; [66] param t4
    ; [66] call impdig, 1
    MOV AX, T_t4
    IMP_DIG_FILA 69
    ; [61] L15:
L_L15:
    ; [69] param "          +==========================================================+"
    ; [69] call impcad, 1
    IMP_CAD_LIT S_21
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
