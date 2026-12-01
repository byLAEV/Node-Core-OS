# MASTER SOURCE INVENTORY — Node Core OS

**Proyecto:** Node Core OS byLAEV  
**Repositorio:** https://github.com/byLAEV/Node-Core-OS/  
**Documento:** `Master Plan/MASTER_SOURCE_INVENTORY.md`  
**Fecha de corte de la inspección:** 2026-11-30 19:34 (UTC-06:00)  
**Rama de referencia actual:** `main`  
**Commit de referencia de `main`:** `20f1d85c2285fe9b6f7cf9e97469a0ce520e13fe`  
**Versión de referencia funcional del Workplan:** 1.5.6  
**Alcance:** GNU/Linux y Termux; 1.6.0 como línea complementaria; escritorio Linux ARM64/LinDesk como destino.

---

## 1. Propósito y método

Este inventario registra las fuentes identificadas para iniciar la Fase 0 del Master Workplan. Se consultaron referencias Git, ramas, tags, releases, commits, PR #235 y PR #236, así como archivos de código y contratos de la línea histórica 1.5.6 conservada en `historial/`.

La inspección fue de solo lectura hasta la creación de este documento. No se modificó código funcional, configuración de motores, dependencias ni datos de usuario.

**Jerarquía para resolver discrepancias:** código ejecutable de una revisión concreta; instalador, actualizador y configuración; pruebas y CI con alcance identificable; contratos técnicos; documentación descriptiva. Un resultado de CI no demuestra por sí solo funcionamiento en un dispositivo LinDesk físico.

## 2. Estado del repositorio y versiones

| Elemento | Evidencia observada | Interpretación para la migración |
|---|---|---|
| `main` | HEAD `20f1d85c2285fe9b6f7cf9e97469a0ce520e13fe` | Línea actual del repositorio al corte de esta inspección. |
| `VERSION` en raíz de `main` | `1.6.0` | La línea principal actual declara 1.6.0. |
| `historial/VERSION` en `main` | `1.5.6` | La fuente histórica 1.5.6 está preservada bajo `historial/`. |
| `1.5.6` (tag sin prefijo) | `c3a8f789580d193fff0d4ecb8eea4a83baee1de8` | Tag histórico antiguo; no equivale a la release `v1.5.6`. |
| `v1.5.6` | Tag anotado `c8b8ec58461a226166feed51d3916c65a0b04939`, apuntando al commit `08d994574775a0ec3d9dcc4b2e88862152d1ea3b` | Tag asociado a la release publicada y a los archivos de instalación/actualización. |
| Reestructuración 1.6.0 | `324fd3090de51f6c0657256162e08452475d59a2` | Introduce la nueva línea 1.6.0 y preserva el árbol anterior en `historial/`. |
| Workplan | `20f1d85c2285fe9b6f7cf9e97469a0ce520e13fe` | Publicación documental del Master Workplan en `main`. |

**Hallazgo crítico:** el nombre `1.5.6` aparece en dos tags distintos. El tag literal `1.5.6` apunta a `c3a8f789...`; el tag `v1.5.6` es anotado y apunta al commit `08d99457...`. No deben intercambiarse ni tratarse como la misma instantánea.

La release `v1.5.6` publicada el 2026-11-07 declara como commit fuente `08d994574775a0ec3d9dcc4b2e88862152d1ea3b` y contiene dos artefactos: instalador y actualizador. La descripción de esa release limita el objetivo automatizado GNU/Linux a Ubuntu 24.04 x86_64 y señala que las pruebas físicas Termux/Android deben registrarse por separado.

## 3. Tags y releases identificados

| Tag | Commit u objeto | Release observada | Nota |
|---|---|---|---|
| `1.5.6` | `c3a8f789580d193fff0d4ecb8eea4a83baee1de8` | No es la release `v1.5.6` | Snapshot histórico anterior. |
| `v1.5.6` | Objeto anotado `c8b8ec58461a226166feed51d3916c65a0b04939`; commit objetivo `08d994574775a0ec3d9dcc4b2e88862152d1ea3b` | Publicada; dos artefactos | Referencia de la release 1.5.6. |
| `v1.5.5` | `3be941a06c5f2f5f740629ecc21636dc0bfbc614` | Publicada | Línea anterior. |
| `v1.5.4` | `af4f10cea716c52f9bb95c78939c7fe0b4168439` | Publicada | Línea anterior. |
| `v1.5.2` | `e60f143c009fe439a1bdcdf7d05047cd49490085` | Publicada | Línea anterior. |
| `Node_Core_OS_byLAEV_v1.5.1` | `7215f71b6f964fe88178eca1b4b86aa9f8c3f9d5` | Publicada | Tag legado. |
| `Node_Core_OS_byLAEV_v1.4.2` | `da09cb24238dd0519ac6cd4f3afe65c576b9707e` | Histórica | Tag legado. |
| `Node_Core_OS_byLAEV_v1.4.1` | `4a7a0320bc7e0b40b89adc439991af5b727c39e8` | Histórica | Tag legado. |
| `Node_Core_OS_byLAEV` | `f0edd1eac886bf5c61afcae8033524ab9e54f794` | Histórica | Tag legado sin versión semántica. |

### 3.1 Artefactos de la release v1.5.6

| Archivo | SHA-256 publicado |
|---|---|
| `node-core-os-install-1.5.6.tar.gz` | `90cc6441f484d4d17e3602aed298c0372010ea7f1d7de16b54e2e946a3e962fc` |
| `node-core-os-update-1.5.6.tar.gz` | `dbf553160265f1c4856e288dab8eb86eb7c0fb06a2ede45eedc49a20f06427a3` |

Los hashes anteriores son los declarados por la metadata de GitHub Release. Este inventario no descargó ni volvió a calcular los hashes de los archivos.

## 4. Comparación de referencias Git

Las comparaciones se realizaron contra el HEAD de `main` indicado en la cabecera.

| Base | Head | Resultado de GitHub Compare | Lectura |
|---|---|---|---|
| Tag literal `1.5.6` (`c3a8f789...`) | `main` (`20f1d85c...`) | `main` 252 commits adelante, 0 detrás | La rama actual contiene una evolución considerable respecto al tag antiguo. |
| Commit de release `v1.5.6` (`08d99457...`) | `main` (`20f1d85c...`) | `main` 153 commits adelante, 0 detrás | La línea 1.6.0 y cambios posteriores están por delante de la release 1.5.6. |
| Tag literal `1.5.6` (`c3a8f789...`) | Commit de release `v1.5.6` (`08d99457...`) | `v1.5.6` 99 commits adelante, 0 detrás | Los dos tags 1.5.6 no son sinónimos ni apuntan al mismo commit. |

Los conteos son los reportados por GitHub Compare en la fecha de corte y pueden cambiar si se agregan commits.

## 5. Ramas relevantes identificadas

Se consultaron las primeras 200 entradas de la colección de ramas y búsquedas dirigidas por nombre. La tabla siguiente es un inventario de ramas relevantes para la migración, no una lista de todas las ramas existentes.

| Rama | HEAD observado | Relación / uso |
|---|---|---|
| `main` | `20f1d85c2285fe9b6f7cf9e97469a0ce520e13fe` | Línea principal actual 1.6.0. |
| `Termux` | `87fde3334fffcf552996c857691fa6852e7dfc76` | Rama de trabajo relacionada con Termux. |
| `feat/desktop-gui-v1.5.6` | `0d742329fd89e11fa4d9d72d5dede1cdf826ebad` | Desarrollo GUI histórico 1.5.6. |
| `feat/gui-deb-1.5.6` | `30d6b0d0d1b645f426095acaf5a3d2510785c4c7` | Rama HEAD del PR #235. |
| `gui-arm64-v1.5.6` | `aab34fd4b6743b9c042a36b7074022ef8cd42025` | Rama gráfica ARM64 histórica. |
| `feature/desktop-arm64-lindesk` | `c4980ff53eea5eb00847231babd88c4e6e60c4ac` | Trabajo relacionado con escritorio ARM64/LinDesk. |
| `feature/desktop-kubo-integration` | `cfa7b45f509dbc06a612acdea73bb652549efca1` | Integración Kubo para escritorio. |
| `feat/lobby-desktop-foundation` | `d66cd55a2610db84fb3b808d5b12b72fe0e6c917` | Rama HEAD del PR #236. |
| `release/1.5.6` | Base declarada por PR #235 | Rama objetivo declarada del PR #235; revisar su HEAD en la siguiente pasada de auditoría. |

No se recomienda fusionar ramas por similitud de nombre. Cada rama debe compararse por su base, commits, archivos, pruebas y compatibilidad con el runtime de referencia.

## 6. Pull requests comparados

### 6.1 PR #235 — GUI de Node Core OS 1.5.6

- URL: https://github.com/byLAEV/Node-Core-OS/pull/235
- Estado observado: abierto, draft.
- Base: `release/1.5.6`.
- Head: `feat/gui-deb-1.5.6`.
- Head SHA: `30d6b0d0d1b645f426095acaf5a3d2510785c4c7`.
- 66 commits y 23 archivos modificados en la metadata consultada.

**Objetivo declarado:** convertir la GUI 1.5.6 en una interfaz de administración del runtime terminal original, no en un motor paralelo.

**Componentes relevantes del diff:** `packaging/gui/gui.py`, `packaging/gui/services.py`, launcher DEB, workflow ARM64, pruebas `tests/test_desktop_services.py` y diagnóstico `tools/diagnose-lindesk.sh`.

**Servicios que el PR declara conectados:** Overview, Storage, Content/CID, Evidence, My Life, Identity, Kubo/IPFS y Network/Nodes. BIOS ofrece diagnósticos y apertura del BIOS original en terminal; no todos sus submenús están migrados a controles gráficos nativos. HashPaper y P2P Contracts permanecen como módulos `PENDING`.

**Validación declarada en el PR:** suite terminal GNU/Linux de 475 pruebas (con una prueba de layout HashPaper intencionalmente omitida mientras está PENDING), pruebas de fachada de servicios, construcción DEB ARM64 y E2E de instalador/Kubo en Ubuntu 24.04 con y sin user-systemd.

**Límite explícito:** el propio PR declara que CI exitoso no es prueba en dispositivo LinDesk ARM64. La instalación y ejecución gráfica en el equipo real, así como operaciones reales de Kubo y storage/IPFS allí, siguen pendientes. El PR debe permanecer draft hasta superar esa compuerta.

### 6.2 PR #236 — Primera interfaz desktop 1.6.0

- URL: https://github.com/byLAEV/Node-Core-OS/pull/236
- Estado observado: abierto, draft.
- Base: `main`.
- Head: `feat/lobby-desktop-foundation`.
- Head SHA: `d66cd55a2610db84fb3b808d5b12b72fe0e6c917`.
- 28 commits y 11 archivos modificados en la metadata consultada.

**Objetivo declarado:** añadir la primera interfaz Tk y la base local-first para el runtime 1.6.0.

**Componentes relevantes del diff:** `src/node_core_os/desktop.py`, `src/node_core_os/config.py`, `src/node_core_os/storage.py`, launcher y packaging Debian, pruebas de configuración/storage y desktop.

**Capacidades declaradas:** dashboard respaldado por `node-core-os status`; inicialización local explícita; almacenamiento con confinamiento de rutas; detección de Kubo y consulta de estado; operaciones Kubo confirmadas por el usuario; publicación IPFS explícita con CID/pin/unpin; diagnósticos de red de solo lectura.

**Límites explícitos:** es una base/preview desktop 1.6.0, no la migración completa del BIOS histórico 1.5.5/1.5.6. Los módulos históricos de identidad, P2P, servicios, content registry, evidence, aplicaciones y BIOS amplio todavía requieren migración. Kubo es opcional y externo en este PR; no se instala silenciosamente ni se presenta como incluido. La instalación nativa y el lanzamiento GUI en LinDesk no están verificados en la descripción del PR.

### 6.3 Matriz comparativa PR #235 / PR #236

| Criterio | PR #235 | PR #236 |
|---|---|---|
| Línea objetivo | 1.5.6 | 1.6.0 |
| Base | `release/1.5.6` | `main` |
| Head | `feat/gui-deb-1.5.6` | `feat/lobby-desktop-foundation` |
| Relación con runtime | Fachada compartida que delega en gestores originales `NodeRuntime` | Interfaz y gestores propios de la base 1.6.0 |
| Almacenamiento | Declara usar directorio de datos original | Implementa `StorageManager` local-first en el nuevo runtime |
| Kubo | Instalador canónico integra Kubo v0.43.1 para GNU/Linux ARM64 con verificación SHA-512, según el PR | Kubo opcional/externo; detecta CLI y API, no lo instala |
| GUI | Paneles conectados a varios servicios originales; BIOS parcial | Dashboard y operaciones base de almacenamiento/Kubo/red |
| HashPaper / P2P Contracts | Fuente preservada; estado GUI PENDING | No constituye migración funcional de los módulos históricos |
| CI declarada | Suite terminal, fachada, DEB ARM64 y E2E Ubuntu/Kubo | Unit tests y build DEB ARM64 |
| LinDesk físico | Pendiente | Pendiente |
| Interpretación | Candidato para conservar la continuidad funcional 1.5.6, sujeto a validación real | Base 1.6.0 distinta; no sustituye automáticamente la migración histórica |

**Conclusión comparativa:** PR #235 es la referencia prioritaria para estudiar la traducción gráfica del runtime 1.5.6 porque declara delegar en sus gestores originales. PR #236 debe estudiarse como línea 1.6.0 y fuente de componentes/decisiones reutilizables solo después de contrastar contratos y comportamiento. No deben fusionarse conceptualmente ni considerarse equivalentes.

## 7. Reconstrucción inicial del código histórico 1.5.6

La carpeta `historial/` del commit de reestructuración `324fd3090de51f6c0657256162e08452475d59a2` conserva el árbol de código de la línea anterior. Se verificaron directamente los siguientes archivos en `main`:

| Archivo histórico | SHA de blob observado en main | Función / hallazgo |
|---|---|---|
| `historial/VERSION` | `eac1e0ada6d89d9aae6e38b1d168a63d65310dba` | Declara 1.5.6. |
| `historial/main.py` | `3bdae638912cd0828e9e1a7455a9e4ac634e7e13` | Construye `NodeRuntime`, ejecuta `boot()` y luego `menu()`. |
| `historial/node_core/runtime.py` | Archivo consultado; ver enlace | Orquesta configuración, StorageManager, KuboManager, NodeNetwork, ContentManager, EvidenceManager, identidad, ExternalCIDLibrary y MyLifeBlog. |
| `historial/installer/install.sh` | `1f866803c219d077cd964d96225d0cdcce0792cc` | Instalador canónico; rechaza root, hace preflight, resuelve dependencias, crea entorno Python, valida criptografía, instala Kubo y verifica la instalación. |
| `historial/docs/REPOSITORY-COHERENCE.md` | `0d2997c15f8dd2907f92d56e88996f01d083fc46` | Contrato de coherencia, límites de capacidades y advertencia de divergencia de tags. |
| `historial/docs/REPOSITORY-CONTRACT.json` | `217390c968d3e7c84a4d065b2ae89400f8939795` | Contrato de versión, plataformas, dependencias, Kubo, permisos y estado de módulos. |
| `historial/docs/DEPENDENCIES.md` | `5b0602f3e3379a0856d95084947b7a0ff2a67b6f` | Dependencias y estrategias por plataforma. |
| `historial/tests/test_runtime.py` | `2e59bbdf218081be9b7d250cbca5fdc62ab6d519` | Pruebas de runtime, storage, configuración, contenido y Kubo simulado. |

Enlaces directos:
- [Runtime histórico](https://github.com/byLAEV/Node-Core-OS/blob/main/historial/node_core/runtime.py)
- [Entrada histórica](https://github.com/byLAEV/Node-Core-OS/blob/main/historial/main.py)
- [Instalador histórico](https://github.com/byLAEV/Node-Core-OS/blob/main/historial/installer/install.sh)
- [Contrato de coherencia](https://github.com/byLAEV/Node-Core-OS/blob/main/historial/docs/REPOSITORY-COHERENCE.md)
- [Contrato de repositorio](https://github.com/byLAEV/Node-Core-OS/blob/main/historial/docs/REPOSITORY-CONTRACT.json)
- [Dependencias](https://github.com/byLAEV/Node-Core-OS/blob/main/historial/docs/DEPENDENCIES.md)
- [Pruebas del runtime](https://github.com/byLAEV/Node-Core-OS/blob/main/historial/tests/test_runtime.py)

### 7.1 Comportamiento y límites observados

1. El punto de entrada histórico instancia un único `NodeRuntime`, ejecuta el arranque y abre el menú terminal.
2. El runtime agrupa los gestores originales y los comparte entre BIOS y Core; esta es la frontera funcional que la GUI debe reutilizar, no duplicar.
3. El instalador 1.5.6 es de usuario normal y rechaza ejecución como root. Su contrato declara Python >=3.10, `cryptography>=42.0.0`, Kubo v0.43.1 en GNU/Linux y Kubo nativo en Termux.
4. `systemd --user` es opcional. La instalación no debe asumir que está disponible.
5. La política de instalación elimina HashPaper y P2P Contracts del árbol instalado de la aplicación 1.5.6 porque están suspendidos como aplicaciones empaquetadas; sus fuentes y documentación pueden existir en el repositorio histórico sin significar que estén activas en el producto instalado.
6. Las pruebas de `test_runtime.py` usan un `FakeKubo` en pruebas de contenido. Una prueba unitaria con Kubo simulado no demuestra por sí sola integración real con un daemon Kubo.
7. La presencia de módulos de red/P2P no prueba que todas las capacidades de transporte o descubrimiento estén operativas. Se requiere evidencia por función.

### 7.2 Diferencia entre el tag literal 1.5.6 y la fuente histórica preservada

El contrato histórico en `historial/docs/REPOSITORY-COHERENCE.md` documenta que el tag literal `1.5.6` apuntaba al commit `c3a8f789...` y que `main` estaba 41 commits por delante en la auditoría de 2026-11-04. En el corte actual, GitHub Compare informa 252 commits de diferencia entre ese tag y `main`.

El tag literal `1.5.6` contiene un snapshot cuyo README conserva incluso una versión anterior en su texto, mientras que el archivo `VERSION` declara 1.5.6. Por tanto, no se debe reconstruir la versión de referencia mezclando archivos de distintos tags o ramas. Para la auditoría funcional se deben fijar explícitamente la revisión y el paquete que se ejecuten, y contrastar el tag literal, el tag de release `v1.5.6` y la fuente histórica preservada.

## 8. Dependencias de referencia 1.5.6

Según `historial/docs/REPOSITORY-COHERENCE.md` y `historial/docs/REPOSITORY-CONTRACT.json`:

| Dependencia / condición | Declaración 1.5.6 | Consecuencia para auditoría |
|---|---|---|
| Python | >=3.10; CI usa 3.12 | Verificar versión real en cada entorno. |
| `cryptography` | >=42.0.0 | Verificar importación y smoke test en el intérprete privado instalado. |
| HTTP | `urllib` estándar | `requests` no es dependencia runtime requerida según el contrato. |
| Kubo GNU/Linux | v0.43.1 | Verificar arquitectura, checksum, ejecución y API. |
| Kubo Termux | Paquete nativo `kubo` | No reutilizar binario GNU/Linux glibc en Android/Bionic. |
| Arquitecturas declaradas | GNU/Linux x86_64 y aarch64; Termux Android aarch64 | Confirmar el objetivo específico y pruebas reales. |
| Privilegios | Root/sudo prohibidos para instalación, actualización y operación normal | No migrar a un modelo privilegiado. |
| Servicio | `systemd --user` opcional | Debe existir alternativa cuando no haya user-systemd. |
| Python instalado | `~/.node-core/runtime/node-core-venv/bin/python` | Las pruebas de runtime deben usar ese intérprete cuando se audite una instalación. |

Esta tabla resume contratos declarados; no sustituye la verificación de dependencias y binarios en LinDesk.

## 9. Riesgos y discrepancias que deben conservarse visibles

| ID | Riesgo / discrepancia | Impacto | Acción requerida |
|---|---|---|---|
| F0-001 | Tags `1.5.6` y `v1.5.6` apuntan a revisiones diferentes | Alto: reproducibilidad y procedencia | Registrar siempre nombre exacto del tag y SHA. |
| F0-002 | `main` declara 1.6.0 y preserva 1.5.6 en `historial/` | Alto: rutas y módulos cambian | Auditar el árbol histórico como fuente separada. |
| F0-003 | PR #235 y #236 tienen bases y arquitecturas distintas | Alto: integración incorrecta | Mantener matrices y revisiones independientes. |
| F0-004 | PR #235 no acredita instalación física en LinDesk | Alto: riesgo de compatibilidad | Realizar pruebas reales en dispositivo ARM64 LinDesk. |
| F0-005 | PR #236 no migra el BIOS histórico completo | Alto: falsa paridad | No tomarlo como sustituto del runtime 1.5.6. |
| F0-006 | HashPaper y P2P Contracts están en estado suspendido/PENDING en la frontera de instalación/GUI 1.5.6 | Alto: alcance y expectativas | Preservar el estado; no mostrarlos como funciones validadas. |
| F0-007 | Tests con Kubo simulado no prueban Kubo real | Alto: integración | Separar unit tests, E2E con daemon y pruebas en LinDesk. |
| F0-008 | CI Ubuntu no equivale a validación física Termux ni LinDesk | Alto: compatibilidad de plataforma | Registrar entorno, arquitectura, libc y evidencia real. |
| F0-009 | Los resultados de búsqueda de ramas no constituyen por sí solos una comparación de código | Medio | Revisar commits, diffs y pruebas de cada rama candidata antes de reutilizarla. |

## 10. Matriz de fuentes y siguiente paso

| Fuente | Estado de inventario | Próxima actividad |
|---|---|---|
| Tags y releases | Identificados; dos tags 1.5.6 diferenciados | Fijar la revisión exacta que se ejecutará en pruebas. |
| Commits principales | Identificados: tag antiguo, release v1.5.6, reestructuración 1.6.0 y Workplan | Reconstruir secuencia de cambios y puntos de divergencia. |
| Ramas desktop | Ramas relevantes identificadas | Comparar cada rama contra su base y extraer funciones reutilizables. |
| PR #235 | Metadata, commits y archivos del diff inspeccionados | Revisar implementación de `DesktopServices`, GUI, launcher y pruebas por archivo. |
| PR #236 | Metadata y archivos del diff inspeccionados | Revisar arquitectura 1.6.0 por separado y determinar compatibilidad de componentes. |
| Código histórico 1.5.6 | Entrada, runtime, instalador, contratos, dependencias y pruebas inspeccionados inicialmente | Reconstruir flujo funcional módulo por módulo y verificar comandos/operaciones en terminal. |
| GNU/Linux y Termux | Contratos de plataforma identificados | Ejecutar auditoría real de instalación, motores y dependencias en ambos entornos. |
| LinDesk ARM64 | Destino pendiente de evidencia física | Identificar distribución, arquitectura, libc, gestor de paquetes y entorno gráfico; luego instalar y probar. |

**Criterio de cierre de Fase 0:** el inventario de fuentes queda iniciado y las discrepancias críticas quedan registradas. La Fase 0 no se considera completamente cerrada hasta completar la comparación detallada de ramas candidatas, confirmar la revisión exacta que se usará como baseline ejecutable y terminar el inventario de fuentes de cada motor y dependencia.

## 11. Referencias primarias

- [Repositorio](https://github.com/byLAEV/Node-Core-OS/)
- [Master Workplan](https://github.com/byLAEV/Node-Core-OS/blob/main/Master%20Plan/MASTER_WORKPLAN.md)
- [Commit de publicación del Workplan](https://github.com/byLAEV/Node-Core-OS/commit/20f1d85c2285fe9b6f7cf9e97469a0ce520e13fe)
- [Commit de reestructuración 1.6.0](https://github.com/byLAEV/Node-Core-OS/commit/324fd3090de51f6c0657256162e08452475d59a2)
- [Commit histórico del tag 1.5.6](https://github.com/byLAEV/Node-Core-OS/commit/c3a8f789580d193fff0d4ecb8eea4a83baee1de8)
- [Commit fuente de release v1.5.6](https://github.com/byLAEV/Node-Core-OS/commit/08d994574775a0ec3d9dcc4b2e88862152d1ea3b)
- [Release v1.5.6](https://github.com/byLAEV/Node-Core-OS/releases/tag/v1.5.6)
- [PR #235](https://github.com/byLAEV/Node-Core-OS/pull/235)
- [PR #236](https://github.com/byLAEV/Node-Core-OS/pull/236)

---

**Estado del documento:** inventario inicial y matriz comparativa publicados como referencia documental.  
**Estado de auditoría:** en curso.  
**Estado de implementación:** no modificado por este documento.  
**Regla:** este inventario no aprueba merges, releases, paquetes ni cambios funcionales.
