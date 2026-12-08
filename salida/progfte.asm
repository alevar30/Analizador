; ==========================================================================
;   CODIGO OBJETO ENSAMBLADOR x8086 (MASM/TASM/EMU8086) - PF2025
;   Programa: EjemploCalculadora
;   ADVERTENCIA: El fuente reporto 1 error(es) previo(s); revise el archivo .sem/.tok.
; ==========================================================================
.MODEL SMALL
.STACK 100h

.DATA
    ; --- Variables globales ---
    V_a              DW 0          ; a (ent)
    V_b              DW 0          ; b (ent)
    V_resultado      DW 0          ; resultado (ent)
    V_nombreUsuario  DW 0          ; nombreUsuario (cad)
    B_nombreUsuario  DB 256 DUP(0)
    V_esValido       DW 0          ; esValido (bool)
    V_terminado      DW 0          ; terminado (bool)
    ; --- Temporales de codigo intermedio ---
    T_t12            DW 0          ; t12
    ; --- Literales de cadena ---
    S_0              DB 'Ingrese el primer numero', 0
    S_1              DB 'Ingrese el segundo numero', 0
    S_2              DB 'El resultado de la suma es:', 0
    S_3              DB 'El resultado de la multiplicacion es:', 0
    S_4              DB 'El resultado de la resta es:', 0
    S_5              DB 'El resultado de la division es:', 0
    S_6              DB 'Los numeros son iguales', 0
    S_7              DB 'Los numeros son diferentes', 0
    S_8              DB 'El primer numero es mayor', 0
    S_9              DB 'El segundo numero es mayor', 0
    S_10             DB 'El primer numero es mayor o igual', 0
    S_11             DB 'El segundo numero es mayor o igual', 0
    S_12             DB 'a es mayor y b es positivo', 0
    S_13             DB 'a es igual a b o b es cero', 0
    S_14             DB 'esValido es falso', 0
    S_15             DB 'El programa continua', 0
    S_16             DB 'Ingrese su nombre:', 0
    S_17             DB 'Hola usuario:', 0
    ; --- Datos auxiliares de E/S (DOS INT 21h) ---
    _DOS_INBUF       DB 253
    _DOS_INLEN       DB 0
    _DOS_INTXT       DB 254 DUP(0)

.CODE
MAIN PROC
    MOV AX, @DATA
    MOV DS, AX
    MOV AX, OFFSET B_nombreUsuario
    MOV V_nombreUsuario, AX
    ; [11] param "Ingrese el primer numero"
    ; [11] call impcad, 1
    MOV SI, OFFSET S_0
    CALL _PRINT_STR
    CALL _PRINT_NL
    ; [12] param a
    ; [12] call leerdig, 1
    CALL _READ_INT
    MOV V_a, AX
    ; [13] param "Ingrese el segundo numero"
    ; [13] call impcad, 1
    MOV SI, OFFSET S_1
    CALL _PRINT_STR
    CALL _PRINT_NL
    ; [14] param nombreUsuario
    ; [14] call leerdig, 1
    ; [OMITIDO] Llamada leerdig('nombreUsuario') omitida: se requiere variable ent (error semantico previo)
    ; [16] a = 10
    MOV AX, 10
    MOV V_a, AX
    ; [17] b = 2
    MOV AX, 2
    MOV V_b, AX
    ; [19] resultado = 60
    MOV AX, 60
    MOV V_resultado, AX
    ; [21] resultado = 12
    MOV AX, 12
    MOV V_resultado, AX
    ; [22] param "El resultado de la suma es:"
    ; [22] call impcad, 1
    MOV SI, OFFSET S_2
    CALL _PRINT_STR
    CALL _PRINT_NL
    ; [23] param 12
    ; [23] call impdig, 1
    MOV AX, 12
    CALL _PRINT_INT
    CALL _PRINT_NL
    ; [24] resultado = 20
    MOV AX, 20
    MOV V_resultado, AX
    ; [25] param "El resultado de la multiplicacion es:"
    ; [25] call impcad, 1
    MOV SI, OFFSET S_3
    CALL _PRINT_STR
    CALL _PRINT_NL
    ; [26] param 20
    ; [26] call impdig, 1
    MOV AX, 20
    CALL _PRINT_INT
    CALL _PRINT_NL
    ; [27] resultado = 8
    MOV AX, 8
    MOV V_resultado, AX
    ; [28] param "El resultado de la resta es:"
    ; [28] call impcad, 1
    MOV SI, OFFSET S_4
    CALL _PRINT_STR
    CALL _PRINT_NL
    ; [29] param 8
    ; [29] call impdig, 1
    MOV AX, 8
    CALL _PRINT_INT
    CALL _PRINT_NL
    ; [30] resultado = 5
    MOV AX, 5
    MOV V_resultado, AX
    ; [33] param "El resultado de la division es:"
    ; [33] call impcad, 1
    MOV SI, OFFSET S_5
    CALL _PRINT_STR
    CALL _PRINT_NL
    ; [34] param 5
    ; [34] call impdig, 1
    MOV AX, 5
    CALL _PRINT_INT
    CALL _PRINT_NL
    ; [36] esValido = verdadero
    MOV AX, 1
    MOV V_esValido, AX
    ; [37] terminado = falso
    MOV AX, 0
    MOV V_terminado, AX
    ; [39] if 10 != 2 goto L2
    MOV AX, 10
    CMP AX, 2
    JE PASO_1
    JMP L_L2
PASO_1:
    ; [40] param "Los numeros son iguales"
    ; [40] call impcad, 1
    MOV SI, OFFSET S_6
    CALL _PRINT_STR
    CALL _PRINT_NL
    ; [39] goto L3
    JMP L_L3
    ; [39] L2:
L_L2:
    ; [42] param "Los numeros son diferentes"
    ; [42] call impcad, 1
    MOV SI, OFFSET S_7
    CALL _PRINT_STR
    CALL _PRINT_NL
    ; [39] L3:
L_L3:
    ; [44] if a == b goto L5
    MOV AX, V_a
    CMP AX, V_b
    JNE PASO_2
    JMP L_L5
PASO_2:
    ; [45] param "Los numeros son diferentes"
    ; [45] call impcad, 1
    MOV SI, OFFSET S_7
    CALL _PRINT_STR
    CALL _PRINT_NL
    ; [44] L5:
L_L5:
    ; [47] if a <= b goto L7
    MOV AX, V_a
    CMP AX, V_b
    JG PASO_3
    JMP L_L7
PASO_3:
    ; [48] param "El primer numero es mayor"
    ; [48] call impcad, 1
    MOV SI, OFFSET S_8
    CALL _PRINT_STR
    CALL _PRINT_NL
    ; [47] L7:
L_L7:
    ; [50] if a >= b goto L9
    MOV AX, V_a
    CMP AX, V_b
    JL PASO_4
    JMP L_L9
PASO_4:
    ; [51] param "El segundo numero es mayor"
    ; [51] call impcad, 1
    MOV SI, OFFSET S_9
    CALL _PRINT_STR
    CALL _PRINT_NL
    ; [50] L9:
L_L9:
    ; [53] if a < b goto L11
    MOV AX, V_a
    CMP AX, V_b
    JGE PASO_5
    JMP L_L11
PASO_5:
    ; [54] param "El primer numero es mayor o igual"
    ; [54] call impcad, 1
    MOV SI, OFFSET S_10
    CALL _PRINT_STR
    CALL _PRINT_NL
    ; [53] L11:
L_L11:
    ; [56] if a > b goto L13
    MOV AX, V_a
    CMP AX, V_b
    JLE PASO_6
    JMP L_L13
PASO_6:
    ; [57] param "El segundo numero es mayor o igual"
    ; [57] call impcad, 1
    MOV SI, OFFSET S_11
    CALL _PRINT_STR
    CALL _PRINT_NL
    ; [56] L13:
L_L13:
    ; [60] if a <= b goto L16
    MOV AX, V_a
    CMP AX, V_b
    JG PASO_7
    JMP L_L16
PASO_7:
    ; [60] if b <= 0 goto L16
    MOV AX, V_b
    CMP AX, 0
    JG PASO_8
    JMP L_L16
PASO_8:
    ; [61] param "a es mayor y b es positivo"
    ; [61] call impcad, 1
    MOV SI, OFFSET S_12
    CALL _PRINT_STR
    CALL _PRINT_NL
    ; [60] L16:
L_L16:
    ; [63] if a == b goto L18
    MOV AX, V_a
    CMP AX, V_b
    JNE PASO_9
    JMP L_L18
PASO_9:
    ; [63] if b != 0 goto L19
    MOV AX, V_b
    CMP AX, 0
    JE PASO_10
    JMP L_L19
PASO_10:
    ; [63] L18:
L_L18:
    ; [64] param "a es igual a b o b es cero"
    ; [64] call impcad, 1
    MOV SI, OFFSET S_13
    CALL _PRINT_STR
    CALL _PRINT_NL
    ; [63] L19:
L_L19:
    ; [66] if esValido goto L21
    MOV AX, V_esValido
    CMP AX, 0
    JE PASO_11
    JMP L_L21
PASO_11:
    ; [67] param "esValido es falso"
    ; [67] call impcad, 1
    MOV SI, OFFSET S_14
    CALL _PRINT_STR
    CALL _PRINT_NL
    ; [66] L21:
L_L21:
    ; [69] if terminado goto L24
    MOV AX, V_terminado
    CMP AX, 0
    JE PASO_12
    JMP L_L24
PASO_12:
    ; [69] if a <= 0 goto L24
    MOV AX, V_a
    CMP AX, 0
    JG PASO_13
    JMP L_L24
PASO_13:
    ; [70] param "El programa continua"
    ; [70] call impcad, 1
    MOV SI, OFFSET S_15
    CALL _PRINT_STR
    CALL _PRINT_NL
    ; [69] L24:
L_L24:
    ; [73] param "Ingrese su nombre:"
    ; [73] call impcad, 1
    MOV SI, OFFSET S_16
    CALL _PRINT_STR
    CALL _PRINT_NL
    ; [74] param nombreUsuario
    ; [74] call leercad, 1
    MOV DI, OFFSET B_nombreUsuario
    CALL _READ_STR
    MOV AX, OFFSET B_nombreUsuario
    MOV V_nombreUsuario, AX
    ; [75] param "Hola usuario:"
    ; [75] call impcad, 1
    MOV SI, OFFSET S_17
    CALL _PRINT_STR
    CALL _PRINT_NL
    ; [76] param nombreUsuario
    ; [76] call impcad, 1
    MOV SI, V_nombreUsuario
    CALL _PRINT_STR
    CALL _PRINT_NL
    ; [77] t12 = a + b
    MOV AX, V_a
    ADD AX, V_b
    MOV T_t12, AX
    ; [77] resultado = t12
    MOV V_resultado, AX
    ; Fin del programa PF2025
    MOV AX, 4C00h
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
    LOOP _PI_OUT
    POP DX
    POP CX
    POP BX
    POP AX
    RET
_PRINT_INT ENDP

; Entrada: DI = buffer destino (256 bytes)
_READ_STR PROC
    PUSH AX
    PUSH CX
    PUSH DX
    PUSH SI
    PUSH DI
    MOV _DOS_INBUF, 253
    MOV _DOS_INLEN, 0
    MOV DX, OFFSET _DOS_INBUF
    MOV AH, 0Ah
    INT 21h
    CALL _PRINT_NL
    XOR CH, CH
    MOV CL, _DOS_INLEN
    MOV SI, OFFSET _DOS_INTXT
_RS_COPY:
    CMP CX, 0
    JE _RS_END
    MOV AL, [SI]
    MOV [DI], AL
    INC SI
    INC DI
    DEC CX
    JMP _RS_COPY
_RS_END:
    MOV BYTE PTR [DI], 0
    POP DI
    POP SI
    POP DX
    POP CX
    POP AX
    RET
_READ_STR ENDP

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
    CALL _PRINT_NL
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
