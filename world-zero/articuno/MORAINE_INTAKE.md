# Moraine Intake • Articuno • Level 3

Una captación antigua bajo la morrena conduce el deshielo lejos del sendero. Su
salida quedó obstruida y el agua atraviesa la cámara en pulsos. No hay altar, huevo
ni encuentro con el ave aquí: es el primer hito, de lectura y posición.

- Exterior y boca: sector Shelterwood; eje hacia el sur desde (145,73,385).
- Introducción (145,73,393): válvula secundaria. Se muestra a salvo el patrón
  charge → surge → exposed del agua, sin daño.
- Prueba (135,70,405): el jugador atraviesa el canal después de leer el aviso y
  usa el manómetro desde el borde mineral más alto. La rampa no exige salto.
- Combinación (147,68,421): **Frostline** es el nombre de trabajo del guardián.
  Verificar especie silvestre con registro antes de fijar su modelo; no
  rebalancea habilidades de vínculo. Cada ciclo empieza con señal de 30 ticks,
  sigue con crecida de 15 y ofrece 55 ticks de exposición; tres ventanas,
  un impacto validado por ventana. Dos márgenes protegidos; sin bloqueo físico.
- Retorno opcional (152,68,425): tras la victoria, interacción hacia un
  punto seguro comprobado en la boca. Siempre se puede desandar el trayecto.
  No añadir puertas por jugador a bloques compartidos del mundo.

## Contrato de integración
El generador exterior llama `architecture(put,top)` después de colocar relieve
y antes de serializar. Coordenadas Y representan pies en puntos de interacción,
no el bloque inferior. No sustituir aire explícito durante la serialización.
El harness exacto verifica entrada a sala, dimensiones y el modelo de fases
local; no comprueba el cliente, entidades ni teletransporte real.

Conectar en una fase posterior al runtime del servidor: identidad de grupo +
mundo para estado de intento; comprobar distancia y visión al objeto; determinar
borde seguro a partir de zona real, no del dato enviado por cliente; repetir
aviso visual y auditivo, sin depender solo de color; pasar tick monotónico
servidor; restablecer en salida general/reinicio sin bloquear el acceso; saldo
exactamente una vez por identificador de victoria persistente (el booleano de
modelo solo demuestra transición). No hay daño, XP, loot, ni enlace Cobblemon
habilitados por este módulo Python. No conectar de forma pública sin esos tests.
