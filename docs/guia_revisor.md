# Guía para quien revisa un despliegue (verificación cruzada)

Gracias por ayudar. Tu tarea es comprobar si otra persona, sin conocer este
proyecto, puede levantarlo **siguiendo solo el README**. Toma entre 45 y 60
minutos. Necesitas Docker con Compose instalado (`docker compose version`).

## Reglas (todas importan)

1. **Clon limpio.** Clona el repositorio en una carpeta nueva. No uses una
   copia del autor.
2. **Solo el README.** No preguntes al autor ni uses lo que sepas del proyecto.
   Si un paso no está escrito, no existe: anótalo como hallazgo.
3. **El autor mira y no ayuda.** Si te atascas, él anota dónde. Ese atasco es
   el hallazgo.
4. **Evidencia, no impresiones.** Cada resultado lleva el comando que
   ejecutaste y lo que apareció, no "me pareció que...".
5. **No pegues la salida de `docker compose config`** en ningún lado: imprime
   secretos. Usa `docker compose config --quiet`.

## Pasos

    git clone URL-DEL-REPOSITORIO revision-limpia
    cd revision-limpia

Luego sigue el README paso a paso, de arriba abajo. Para cada paso fíjate en
si funcionó a la primera, en lo que dice que debías ver y en si coincide con
lo que viste.

## Los seis criterios

Marca cada uno como PASA o FALLA, con el comando y lo que apareció:

| Criterio | Qué compruebas |
|---|---|
| VC-1 Clon limpio | El repositorio clonado tiene todo lo necesario para construir, sin depender de archivos locales del autor. |
| VC-2 Configuración documentada | Existe `.env.example` y el README explica qué variables completar y de dónde sale cada valor. |
| VC-3 Arranque con un comando | Un solo comando de Compose levanta toda la solución, sin pasos ocultos. |
| VC-4 Servicios sanos y alcanzables | Todos los servicios aparecen `healthy` y responden en las direcciones que el README documenta. |
| VC-5 Comportamiento verificable | Los pasos de comprobación del README (y, si quieres, `python verificar_stack.py`) dan el resultado que prometen. |
| VC-6 Sin secretos y apagado limpio | No hay claves en el repositorio ni en las imágenes, y apagar con el comando del README no deja contenedores. |

## Cómo registrar lo que viste

Copia `docs/verificacion_cruzada_plantilla.md` como
`docs/verificacion_cruzada.md` en **tu clon de revisión** y complétalo. Envíaselo
al autor (por correo o mensaje, como archivo). Tu nombre va en la línea
`Revisor:`.

- Cada criterio con FALLA debe tener al menos un hallazgo que lo cite.
- Si no encontraste nada, escribe la frase exacta `Sin hallazgos`.
- Un hallazgo describe lo que **observaste**, no una opinión. Ejemplo
  correcto: "el README no dice que la interfaz queda en el puerto 8080".
- Las líneas `Decisión:` las completa el autor, no tú.
