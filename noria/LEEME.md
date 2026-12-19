# Noria Sunset · NekoMC 1.0.0

Atracción multijugador para Paper 26.4-66. Casi 32 bloques de alto, 8 cabinas de dos plazas, acero cromado y rosa/amarillo con iluminación visual al anochecer. Los faroles brillan en el modelo, pero no cambian la luz del suelo. No necesita modificar el pack de texturas ni reemplaza bloques de la base.

## Instalar y montar

1. Detén Paper desde su consola con `stop`. Extrae `NekoMC-Noria-Update.zip` dentro de Descargas y ejecuta:
   ```powershell
   powershell.exe -NoProfile -ExecutionPolicy Bypass -File "$env:USERPROFILE\Downloads\NekoMC-Noria-Update\Instalar-Noria.ps1"
   ```
2. Arranca Paper desde tu consola normal. Sube a la plataforma y, con permisos OP, ejecuta:
   ```text
   /noria comprobar -3218 66.5 1377 x-
   /noria montar -3218 66.5 1377 x-
   ```
   `x-` coloca el embarque junto a la escalera oeste. Ejecuta `montar` solo si la primera orden confirma el hueco. La orden no cambia bloques y la posición se conserva entre arranques.
3. Clic derecho en el cartel para elegir cabina; luego `/noria iniciar` desde el asiento, o usa la esmeralda del menú desde el embarque. `Mayús` o `/noria salir` devuelven al embarque. El menú está cerrado durante el giro y, al parar, todos bajan al andén.

La cabina 1 siempre queda abajo: el giro termina en una vuelta completa, sin dejar deriva. `/noria vueltas 4` selecciona cuatro (el valor por defecto es tres). Dura unos 84 o 112 segundos a 20 TPS. Puedes viajar de día o noche.

## Mantenimiento

Instalación aditiva encima de Base 01: un solo JAR nuevo, sin migración. El instalador comprueba Paper y la huella del JAR, no pisa una versión distinta y verifica la copia. `-Comprobar` no escribe nada. `/noria retirar confirmar` retira la atracción sin tocar la base. Para desinstalar el complemento, retírala y, con Paper apagado, quita solo `NekoMCNoria.jar`.

El dibujo usa entidades vanilla no persistentes. Se descarga al quedar sin espectadores cerca, no genera bloques de luz ni actualiza transformaciones cuando está parada. El alcance real depende de los ajustes de vista y seguimiento del servidor/cliente.
