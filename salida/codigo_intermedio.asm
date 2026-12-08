; ==========================================================================
;   CODIGO OBJETO ENSAMBLADOR x8086 (MASM/TASM/EMU8086) - PF2025
;   Programa: EjemploCodigoIntermedio
; ==========================================================================
.MODEL SMALL
.STACK 100h

.DATA
    ; --- Variables globales ---
    V_a              DW 0          ; a (ent)
    V_b              DW 0          ; b (ent)
    V_c              DW 0          ; c (ent)
    V_resultado      DW 0          ; resultado (ent)
    V_activo         DW 0          ; activo (bool)
    ; --- Temporales de codigo intermedio ---
    T_t1             DW 0          ; t1
    T_t2             DW 0          ; t2
    T_t5             DW 0          ; t5
    T_t6             DW 0          ; t6
    T_t7             DW 0          ; t7
    T_t8             DW 0          ; t8

.CODE
MAIN PROC
    MOV AX, @DATA
    MOV DS, AX
    ; [8] t1 = -c
    MOV AX, V_c
    NEG AX
    MOV T_t1, AX
    ; [8] t2 = b * t1
    MOV AX, V_b
    MOV BX, T_t1
    IMUL BX
    MOV T_t2, AX
    ; [8] t5 = t2 + t2
    ADD AX, AX
    MOV T_t5, AX
    ; [8] a = t5
    MOV V_a, AX
    ; [11] if t5 <= b goto L2
    CMP AX, V_b
    JG PASO_1
    JMP L_L2
PASO_1:
    ; [12] t6 = a - b
    MOV AX, V_a
    SUB AX, V_b
    MOV T_t6, AX
    ; [12] resultado = t6
    MOV V_resultado, AX
    ; [11] goto L3
    JMP L_L3
    ; [11] L2:
L_L2:
    ; [14] t7 = b - a
    MOV AX, V_b
    SUB AX, V_a
    MOV T_t7, AX
    ; [14] resultado = t7
    MOV V_resultado, AX
    ; [11] L3:
L_L3:
    ; [18] activo = verdadero
    MOV AX, 1
    MOV V_activo, AX
    ; [19] L4:
L_L4:
    ; [19] if a <= 0 goto L9
    MOV AX, V_a
    CMP AX, 0
    JG PASO_2
    JMP L_L9
PASO_2:
    ; [19] ifFalse activo goto L9
    MOV AX, V_activo
    CMP AX, 0
    JNE PASO_3
    JMP L_L9
PASO_3:
    ; [20] t8 = a - 1
    MOV AX, V_a
    SUB AX, 1
    MOV T_t8, AX
    ; [20] a = t8
    MOV V_a, AX
    ; [21] if t8 != 5 goto L4
    CMP AX, 5
    JE PASO_4
    JMP L_L4
PASO_4:
    ; [22] activo = falso
    MOV AX, 0
    MOV V_activo, AX
    ; [19] goto L4
    JMP L_L4
    ; [19] L9:
L_L9:
    ; [26] param resultado
    ; [26] call impdig, 1
    MOV AX, V_resultado
    CALL _PRINT_INT
    CALL _PRINT_NL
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

END MAIN
