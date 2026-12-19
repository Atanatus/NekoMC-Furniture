# Consistencia y rendimiento

## Antes de cambiar la base

1. Ejecutar el comprobador con el pack correcto. No mezclar un JAR nuevo con un pack anterior.
2. En un mundo de prueba: entrar como jugador invitado, comprobar descarga y modelo, colocar y retirar una pieza de cada menú (`/muebles`, `/plantas`, `/coches`), y reconectar para verificar persistencia. Verificar selección y colisión por separado.
3. Probar trayecto completo en ascensor y llamada exterior; abrir y cerrar persiana y bolardo; comprobar conducción y descenso; recorrer una ruta peatonal y salir de su zona. Probar los materiales WorldEdit en una selección pequeña y deshacer.
4. Si el cambio es de rendimiento, comparar la misma ruta, distancia, chunks y número de jugadores. Medir MSPT mediana y p95, cargas de chunks y entidades con spark en la copia de prueba; repetir con y sin cambio. No aprobar un cambio que altere comportamiento o empeore el p95 de forma consistente. Revisar primero tareas periódicas y entidades cuando no hay jugadores cerca, antes de tocar distancias o límites.

## Evidencia de esta base

Se contrastaron binarios y pack contra el manifiesto y se leyó un arranque de la instalación existente. No se repitieron todas las pruebas jugando ni se tomó un perfil de ticks comparable. El siguiente refactor debe aislarse y validarse aparte: esta marca conserva el estado, no certifica que todo esté libre de tirones.
