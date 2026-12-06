# Huawei OptiXstar HG8145B7N-50

Ficha técnica y guía de documentación segura para el terminal GPON suministrado por Totalplay en México. Este README describe el modelo y recomendaciones generales; no confirma los ajustes activos de una instalación específica.

## Resumen

El Huawei OptiXstar HG8145B7N-50 es un terminal óptico GPON con Wi‑Fi 7 en las bandas de 2.4 GHz y 5 GHz. La guía rápida de Huawei para México/Totalplay documenta sus interfaces y especificaciones. La disponibilidad de opciones de administración depende del firmware y de la configuración de Totalplay.

## Especificaciones publicadas

| Característica | Especificación |
| --- | --- |
| Tipo | Terminal óptico GPON |
| Wi‑Fi | Wi‑Fi 7; bandas de 2.4 GHz y 5 GHz |
| Ethernet | 4 puertos: 1 × 2.5GE y 3 × GE |
| Telefonía | 1 puerto POTS |
| USB | 1 puerto |
| Alimentación | +12 V DC, 1.5 A, según la etiqueta del equipo |
| Consumo máximo del sistema | 18 W |
| Temperatura de operación | 0 °C a +40 °C |
| Humedad de operación | 5 %–95 %, sin condensación |
| Dimensiones | 40 × 150 × 108 mm, sin antenas ni paneles externos |
| Peso | Aproximadamente 282 g |

Las especificaciones de puertos, Wi‑Fi, consumo y dimensiones se toman de la [guía rápida oficial de Huawei para México/Totalplay](https://support.huawei.com/carrier/docview!docview?nid=DOC1101400828&topicId=d42e830d). La alimentación se transcribe de la etiqueta del equipo; Huawei indica consultar esa etiqueta para la fuente de alimentación.

## Documentación segura de la red

El esquema de referencia es **servicio de fibra de Totalplay → terminal GPON → conexiones Ethernet y Wi‑Fi**. No se ha accedido al panel administrativo de la instalación; por tanto, no se afirma que una opción esté habilitada o deshabilitada.

| Ajuste | Estado documentado |
| --- | --- |
| Bandas compatibles | 2.4 GHz y 5 GHz, según la guía del modelo |
| Cifrado Wi‑Fi activo | No verificado |
| Contraseña administrativa cambiada | No verificado |
| Administración remota, WPS y UPnP | No verificado; consultar la interfaz de Totalplay |
| Red de invitados | No verificado; depende de las opciones disponibles |
| Firmware instalado | No verificado; solicitar actualizaciones a Totalplay |

Al registrar una configuración, anota únicamente estados seguros y no secretos —por ejemplo, “WPA3 habilitado” o “WPS deshabilitado”—. No publiques los valores de las credenciales ni los nombres de red.

## Recomendaciones de seguridad

Estas medidas combinan indicaciones del manual de Huawei con recomendaciones generales de CISA para redes Wi‑Fi domésticas. Aplica cada ajuste solo si aparece en el firmware de Totalplay; la disponibilidad puede variar.

1. **Protege el acceso de administración.** Huawei indica cambiar la contraseña inicial del panel después del primer inicio de sesión. Usa una clave larga, única y distinta de la contraseña Wi‑Fi. No la incluyas en este repositorio.
2. **Usa cifrado Wi‑Fi seguro.** CISA recomienda WPA3 Personal o WPA2-AES. Evita redes abiertas y protocolos antiguos como WEP, WPA o WPA2-TKIP. Si el firmware no ofrece una opción segura, consulta a Totalplay.
3. **Evita datos personales en el nombre de la red.** Usa un SSID no identificable y una contraseña Wi‑Fi larga y exclusiva. Este README no registra ninguno de los dos valores.
4. **Reduce funciones innecesarias.** Si el panel lo permite y no las necesitas, desactiva la administración remota, WPS y UPnP. No se ha verificado su estado en este equipo.
5. **Separa dispositivos cuando sea posible.** Si el firmware ofrece una red de invitados, considera usarla para visitas y dispositivos IoT que solo necesiten acceso a Internet.
6. **Actualiza el firmware con el proveedor.** Huawei advierte que el firmware del ONT debe ser compatible con las versiones del OLT y del sistema de gestión de red. Solicita el software correcto a Totalplay; no instales firmware no oficial.
7. **Evita el restablecimiento de fábrica sin preparación.** Huawei advierte que puede borrar la configuración y causar problemas de acceso a Internet. Consulta primero con Totalplay.
8. **Cuida la ubicación física y la cobertura.** Mantén el espacio de ventilación recomendado y coloca el ONT en una zona elevada y despejada, lejos de obstáculos e interferencias. Huawei recomienda dejar 10 cm libres alrededor del equipo.

La guía de Huawei también indica que, tras tres intentos de inicio de sesión incorrectos consecutivos, el sistema se bloquea durante un minuto y que la sesión termina por inactividad. Son comportamientos documentados del manual; no sustituyen una contraseña robusta.

## Plantilla y revisión antes de commit

La plantilla [`.env.example`](.env.example) contiene marcadores, no valores de la instalación. No la rellenes con contraseñas, SSID ni direcciones reales. Los archivos locales `.env`, `.env.*` (excepto `.env.example`), `config.local.json` y `secrets.*` están excluidos por `.gitignore`.

Antes de preparar cambios, ejecuta:

```sh
python3 scripts/check_repo_secrets.py --worktree
```

Para activar una comprobación automática al hacer commit, configura el hook local una sola vez:

```sh
git config core.hooksPath .githooks
```

El hook examina los blobs preparados en el índice de Git, no los valores del área de trabajo que no formarían parte del commit. También puedes ejecutarlo manualmente con `python3 scripts/check_repo_secrets.py` después de `git add`. El escáner bloquea asignaciones sospechosas de credenciales o identificadores, direcciones MAC, IP privadas/locales y archivos binarios que no puede inspeccionar; sus mensajes muestran solo ruta, línea y categoría, nunca el valor detectado. Las redes reservadas para documentación están permitidas.

El workflow [`.github/workflows/secret-check.yml`](.github/workflows/secret-check.yml) ejecuta la misma revisión en cada Pull Request dirigido a `main`, en cada push a `main` y bajo demanda desde **Actions → Secret pattern scan → Run workflow**. En CI se usa `--worktree`, ya que el índice staged local no se aplica al checkout del runner. El job requiere solo lectura del contenido y no usa secretos del repositorio. Para impedir la fusión cuando falle, configura una regla de protección para `main` y exige el check **Escáner de secretos**.

Dependabot está configurado en [`.github/dependabot.yml`](.github/dependabot.yml) para revisar semanalmente las versiones de GitHub Actions y limitar a cinco los Pull Requests abiertos a la vez.

El workflow [`.github/workflows/codeql.yml`](.github/workflows/codeql.yml) ejecuta CodeQL sobre Python y GitHub Actions en Pull Requests hacia `main`, pushes a `main` y una vez por semana. Usa el conjunto `security-extended` y publica los hallazgos en **Security → Code scanning**.

El workflow [`.github/workflows/osv-scanner.yml`](.github/workflows/osv-scanner.yml) usa OSV-Scanner para revisar dependencias declaradas en manifiestos y archivos de bloqueo en Pull Requests, pushes a `main` y una ejecución semanal; los resultados se cargan en **Security → Code scanning**. Actualmente el repositorio no contiene manifiestos ni lockfiles de paquetes de terceros y el verificador Python utiliza solo la biblioteca estándar, así que OSV-Scanner no tendrá paquetes externos que evaluar hasta que se agreguen dependencias. Las alertas nativas de Dependabot son una función distinta de estas Actions.

Es una defensa preventiva basada en patrones, no una garantía de detección completa. Revisa también capturas, archivos codificados y cambios grandes; si se expone una clave, cámbiala inmediatamente. El validador no confirma qué opciones están disponibles en el firmware Totalplay.

## Privacidad

Este repositorio es público. No añadas contraseñas, SSID, direcciones de administración, direcciones MAC, números de serie, códigos de producto únicos, códigos QR ni capturas que los revelen. Mantén esos datos en un gestor de contraseñas o en un registro privado. Si una credencial se publica accidentalmente, cámbiala; borrar el archivo o el historial no invalida una credencial expuesta.

## Fuentes

- Huawei, [OptiXstar HG8145B7N-50 QSG 01 — México/Totalplay, especificaciones técnicas](https://support.huawei.com/carrier/docview!docview?nid=DOC1101400828&topicId=d42e830d).
- Huawei, [OptiXstar HG8145B7N-50 QSG 01 — México/Totalplay, preguntas frecuentes](https://support.huawei.com/carrier/docview!docview?nid=DOC1101400828&topicId=8e610658).
- CISA, [Module 5: Securing Your Home Wi‑Fi](https://www.cisa.gov/audiences/high-risk-communities/projectupskill/module5). Guía general para redes domésticas; no es una guía específica del firmware de Totalplay.
