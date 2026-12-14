section .text
global ciei_horizon_reflect
global ciei_decode_cell
global ciei_encode_cell
global ciei_fano_neighbor

ciei_horizon_reflect:
    mov     eax, 503
    sub     eax, edi
    mov     edx, eax
    sar     edx, 31
    not     edx
    and     eax, edx
    ret

ciei_decode_cell:
    push    rbx
    mov     r8, rsi
    mov     r9, rdx
    mov     r10, rcx
    mov     eax, edi
    xor     edx, edx
    mov     ebx, 168
    div     ebx
    mov     [r8], eax
    mov     eax, edx
    xor     edx, edx
    mov     ebx, 21
    div     ebx
    mov     [r9], eax
    mov     [r10], edx
    pop     rbx
    ret

ciei_encode_cell:
    imul    eax, edi, 168
    imul    ecx, esi, 21
    add     eax, ecx
    add     eax, edx
    ret

ciei_fano_neighbor:
    cmp     esi, 4
    jne     .step_orbit
    mov     eax, 20
    sub     eax, edi
    ret
.step_orbit:
    lea     eax, [rdi + rsi + 1]
    xor     edx, edx
    mov     ecx, 21
    div     ecx
    mov     eax, edx
    ret
