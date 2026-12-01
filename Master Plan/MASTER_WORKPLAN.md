# NODE CORE OS

# MASTER WORKPLAN

## Migración funcional de Node Core OS Terminal 1.5.6 a aplicación de escritorio Linux ARM64 — LinDesk

**Proyecto:** Node Core OS by LAEV
**Repositorio:** https://github.com/byLAEV/Node-Core-OS/
**Versión de referencia funcional:** 1.5.6
**Alcance de auditoría:** GNU/Linux y Termux
**Plataforma de destino:** Linux ARM64 compatible con LinDesk
**Formato de distribución:** DEB ARM64
**Almacenamientos:** Local y distribuido mediante Kubo IPFS
**Estado del documento:** Borrador maestro para revisión y aprobación
**Estado del repositorio:** Sin modificaciones
**Regla de ejecución:** Ninguna modificación del repositorio sin autorización expresa.

***

# 1. PROPÓSITO DEL WORKPLAN

Este documento establece la metodología técnica y funcional para convertir Node Core OS de terminal Linux/Termux en una aplicación de escritorio Linux ARM64 compatible con LinDesk.

La aplicación de escritorio debe conservar las funcionalidades reales del programa original, sus motores, servicios, protocolos, mecanismos de almacenamiento, identidad del nodo y estructuras de datos.

El objetivo no es crear una aplicación nueva inspirada en Node Core OS.

El objetivo es migrar Node Core OS a un entorno gráfico, conservando su arquitectura funcional y conectando cada elemento de la interfaz con las operaciones originales.

Este documento será la referencia principal para:

- GitHub Call Tool.
- Auditoría del código original.
- Diseño de la aplicación.
- Desarrollo de servicios compartidos.
- Integración de motores.
- Adaptación de dependencias.
- Construcción del instalador DEB.
- Pruebas funcionales.
- Validación de compatibilidad ARM64 y LinDesk.

# 2. FUENTES DE VERDAD Y CONTROL DE VERSIONES

## 2.1. Versión funcional de referencia

La versión 1.5.6 será la referencia principal para reconstruir las funcionalidades que deben conservarse.

La auditoría debe identificar el código histórico correspondiente a esa versión y verificar su relación con el tag, los commits y los documentos de publicación.

No asumir que una versión identificada en un archivo VERSION equivale automáticamente a una release publicada y validada.

## 2.2. Alcance de plataformas

Se deben estudiar dos entornos originales:

A. GNU/Linux.

B. Termux sobre Android.

Ambos deben auditarse por separado para identificar:

- Diferencias de ejecución.
- Dependencias.
- Directorios.
- Permisos.
- Comandos del sistema.
- Instalación de motores.
- Servicios externos.
- Compatibilidad de binarios.
- Limitaciones de cada plataforma.

La aplicación de escritorio tendrá como destino GNU/Linux ARM64 compatible con LinDesk.

## 2.3. Referencia complementaria 1.6.0

La versión 1.6.0 se utilizará para identificar:

- Cambios arquitectónicos.
- Refactorizaciones.
- Funcionalidades trasladadas.
- Funcionalidades eliminadas.
- Motores modificados.
- Nuevas estructuras de almacenamiento.
- Cambios en dependencias.
- Mejoras y correcciones.

No se sustituirá automáticamente el comportamiento de 1.5.6 por el de 1.6.0.

Cada diferencia deberá documentarse y justificarse.

## 2.4. Control de ramas y commits

Antes de desarrollar:

1. Identificar las ramas existentes.
2. Identificar los tags.
3. Identificar los commits de referencia.
4. Identificar las ramas históricas.
5. Identificar las ramas de desarrollo gráfico.
6. Identificar pull requests abiertos, cerrados y fusionados.
7. Registrar diferencias entre ramas.
8. Identificar implementaciones reutilizables.
9. Detectar código duplicado o incompatible.

No fusionar ramas automáticamente.

No descartar implementaciones anteriores sin auditar su contenido.

No utilizar una rama de desarrollo como fuente de verdad sin verificarla.

# 3. DIRECTRICES OBLIGATORIAS

## 3.1. Código original como fuente funcional

Cada función de escritorio debe tener una correspondencia documentada con su implementación original o una justificación explícita cuando deba adaptarse.

No inventar comandos ni funcionalidades.

No reemplazar motores originales por simulaciones.

No crear implementaciones duplicadas de servicios que ya existen.

## 3.2. Auditoría antes del desarrollo

Cada módulo debe auditarse antes de implementar su equivalente gráfico.

La auditoría debe identificar:

- Archivo de origen.
- Líneas relevantes.
- Funciones.
- Clases.
- Métodos.
- Entradas.
- Procesamiento.
- Salidas.
- Dependencias.
- Archivos utilizados.
- Servicios relacionados.
- Errores.
- Permisos.
- Operaciones de almacenamiento.

## 3.3. Transparencia técnica

Toda funcionalidad debe indicar su estado real.

Estados permitidos:

- Identificada.
- Auditada.
- Documentada.
- Implementada.
- Probada.
- Validada.
- Suspendida.
- Obsoleta.
- Bloqueada por dependencia.

No declarar una función funcional sin pruebas.

No ocultar errores, limitaciones ni dependencias pendientes.

## 3.4. Desarrollo conservador

Se priorizará una implementación funcional, verificable y mantenible sobre una implementación pequeña pero incompleta.

No simplificar operaciones originales si se pierde funcionalidad.

No eliminar mecanismos de seguridad por facilitar la migración.

No modificar estructuras de datos sin documentar sus consecuencias.

## 3.5. Separación de privilegios

La aplicación debe ejecutarse como usuario normal.

Las operaciones que requieran privilegios administrativos deberán solicitar autorización específica.

Los motores y servicios no deben ejecutarse como root sin una justificación técnica.

***

# 4. ESTRUCTURA DOCUMENTAL DEL PROYECTO

Se propone mantener cinco documentos maestros relacionados.

## 4.1. MASTER_SOURCE_INVENTORY.md

Contendrá:

- Versiones.
- Tags.
- Commits.
- Ramas.
- Archivos.
- Módulos.
- Documentación existente.
- Implementaciones históricas.
- Pull requests.
- Código experimental.

## 4.2. MASTER_FUNCTIONAL_AUDIT.md

Contendrá la auditoría del funcionamiento original:

- Comandos.
- Menús.
- Funciones.
- Motores.
- Servicios.
- Dependencias.
- Almacenamiento.
- Protocolos.
- Seguridad.

## 4.3. MASTER_MIGRATION_WORKPLAN.md

Contendrá la traducción funcional de terminal a escritorio:

- Pantallas.
- Componentes gráficos.
- Controles.
- Acciones.
- Servicios.
- Motores.
- Entradas.
- Salidas.
- Estados.
- Errores.
- Criterios de aceptación.

## 4.4. MASTER_PLATFORM_DEPENDENCIES.md

Contendrá:

- Arquitectura ARM64.
- LinDesk.
- GNU/Linux.
- Termux.
- Dependencias.
- Librerías.
- Kubo.
- Paquetes.
- Servicios.
- Instalador.
- Compatibilidad.

## 4.5. MASTER_VALIDATION.md

Contendrá:

- Pruebas.
- Resultados.
- Evidencias.
- Errores.
- Correcciones.
- Comparaciones.
- Compatibilidad.
- Aprobación funcional.

Los cinco documentos deben compartir identificadores únicos de funcionalidades.

***

# 5. METODOLOGÍA DE AUDITORÍA LÍNEA POR LÍNEA

La auditoría no debe limitarse a leer los archivos principales.

Debe seguir el flujo real de ejecución.

## 5.1. Identificación de puntos de entrada

Localizar:

- Ejecutables.
- Scripts.
- Archivos main.
- Funciones main.
- Inicializadores.
- Constructores de runtime.
- Instaladores.
- Lanzadores.
- Menús principales.

## 5.2. Seguimiento de ejecución

Para cada punto de entrada:

1. Identificar qué función ejecuta.
2. Seguir sus llamadas.
3. Identificar las clases utilizadas.
4. Identificar los servicios inicializados.
5. Seguir las dependencias.
6. Identificar las operaciones de lectura y escritura.
7. Identificar los procesos externos.
8. Identificar el resultado final.

No detenerse en el primer archivo si la función delega su operación a otros módulos.

## 5.3. Ficha de auditoría obligatoria

Cada función debe documentarse con esta estructura:

**Identificador:** NCOS-XXX.

**Nombre de la funcionalidad:**

**Archivo original:**

**Versión:**

**Líneas de referencia:**

**Función o método:**

**Descripción funcional:**

**Entrada:**

**Procesamiento:**

**Salida:**

**Archivos afectados:**

**Servicios utilizados:**

**Motores relacionados:**

**Dependencias:**

**Permisos requeridos:**

**Operaciones de almacenamiento:**

**Errores posibles:**

**Comportamiento GNU/Linux:**

**Comportamiento Termux:**

**Equivalente gráfico requerido:**

**Pruebas necesarias:**

**Estado de auditoría:**

**Observaciones:**

Las referencias de líneas deberán actualizarse si cambia el archivo de origen.

***

# 6. FASES DE EJECUCIÓN

# FASE 0 — CONGELACIÓN E INVENTARIO DE FUENTES

### Objetivo

Establecer una referencia verificable del código original y del trabajo gráfico existente.

### Actividades

1. Identificar la versión histórica 1.5.6.
2. Verificar tags y commits.
3. Identificar el árbol histórico.
4. Identificar el código vigente.
5. Identificar las ramas de desarrollo.
6. Identificar las implementaciones de escritorio.
7. Examinar PR #235 y otros trabajos relacionados.
8. Comparar sus cambios con el código original.
9. Identificar funcionalidades ya implementadas.
10. Identificar funcionalidades incompletas.

### Resultado

Inventario completo de fuentes y versiones.

### Criterio de aceptación

Todas las fuentes relevantes deben tener una referencia verificable.

Ninguna rama será seleccionada como base de desarrollo sin una evaluación documentada.

***

# FASE 1 — RECONSTRUCCIÓN FUNCIONAL DEL NODE CORE OS TERMINAL

### Objetivo

Comprender qué hace Node Core OS 1.5.6 desde que se ejecuta hasta que termina sus operaciones.

### Actividades

1. Auditar el archivo de entrada.
2. Auditar la construcción de NodeRuntime.
3. Auditar su inicialización.
4. Auditar los servicios compartidos.
5. Auditar el menú principal.
6. Auditar cada opción.
7. Auditar cada submenú.
8. Seguir las llamadas entre módulos.
9. Identificar operaciones de almacenamiento.
10. Identificar operaciones de red.
11. Identificar procesos externos.
12. Identificar errores y recuperación.

### Flujo identificado inicialmente

main.py → NodeRuntime → boot() → menu() → MainMenu.run().

Esta secuencia deberá verificarse en la versión de referencia y ampliarse con todas sus llamadas internas.

### Resultado

Mapa funcional completo de la versión terminal.

### Criterio de aceptación

Cada opción del menú y cada operación ejecutable deben tener una ficha de auditoría.

***

# FASE 2 — AUDITORÍA DEL SISTEMA BIOS

### Objetivo

Traducir todas las funciones de Node Core BIOS a una especificación gráfica.

### Secciones identificadas inicialmente

1. Storage.
2. Kubo.
3. Network.
4. Services.
5. Configuration.
6. Security.
7. Diagnostics.
8. Updates.
9. Lifecycle.
10. Identity.
11. Domain Verification.
12. GitHub Identity Pool.
13. GitHub Node Binding.

### Actividades por sección

1. Identificar la función original.
2. Identificar sus opciones.
3. Identificar sus entradas.
4. Identificar sus resultados.
5. Identificar sus servicios.
6. Identificar sus dependencias.
7. Identificar sus permisos.
8. Identificar errores.
9. Definir su equivalente gráfico.
10. Definir pruebas.

### Traducción gráfica

BIOS debe convertirse en un módulo de administración del nodo.

Cada sección debe tener su propia vista o panel.

Los botones deben ejecutar las operaciones originales mediante servicios compartidos.

No se considerará migrado un submenú si únicamente abre una terminal externa, salvo que esa delegación esté expresamente justificada y documentada como solución transitoria.

### Criterio de aceptación

Las trece secciones deben estar auditadas y cada operación debe tener un estado documentado.

***

# FASE 3 — IDENTIDAD DEL NODO Y ADMINISTRADOR

### Objetivo

Conservar la identidad personal declarada y la identidad técnica del nodo.

### Actividades

1. Auditar IdentityProfileStore.
2. Auditar el archivo de perfil.
3. Identificar sus campos.
4. Identificar su estructura JSON.
5. Identificar su ubicación.
6. Identificar su mecanismo de lectura.
7. Identificar su mecanismo de escritura.
8. Identificar sus permisos.
9. Identificar el Node ID asociado.
10. Identificar las relaciones con identidad de red.
11. Identificar mecanismos de verificación.
12. Identificar operaciones de asociación y desasociación.

### Traducción gráfica

Crear un módulo de identidad con:

- Perfil del administrador.
- Identidad técnica del nodo.
- Identificadores.
- Asociación del administrador con el nodo.
- Estado de identidad.
- Fechas de creación.
- Fechas de modificación.
- Información de verificación.

Los campos deben corresponder a los datos reales de la versión original.

### Privacidad

La información personal debe conservarse íntegramente en el almacenamiento privado.

La interfaz puede aplicar ocultación visual de datos sensibles.

Los registros no deben divulgar números de documentos ni otros datos personales innecesariamente.

No confundir identidad declarada con identidad verificada.

### Criterio de aceptación

Los datos del perfil deben coincidir con el almacenamiento original y conservarse después de reiniciar la aplicación.

***

# FASE 4 — ALMACENAMIENTO LOCAL

### Objetivo

Conservar las operaciones originales de almacenamiento local.

### Actividades

1. Auditar StorageManager.
2. Identificar directorios.
3. Identificar archivos.
4. Identificar categorías de almacenamiento.
5. Identificar permisos.
6. Identificar operaciones de lectura.
7. Identificar operaciones de escritura.
8. Identificar eliminación.
9. Identificar recuperación.
10. Identificar límites y errores.
11. Identificar integración con otros motores.
12. Identificar configuraciones de almacenamiento.

### Traducción gráfica

Crear un administrador de almacenamiento local.

Debe permitir mostrar y administrar las operaciones existentes.

No crear una estructura de almacenamiento incompatible con la original.

### Criterio de aceptación

Las operaciones gráficas deben producir resultados equivalentes a las operaciones originales de terminal.

***

# FASE 5 — KUBO E IPFS

### Objetivo

Conservar la capacidad de almacenamiento distribuido descentralizado.

### Actividades

1. Auditar KuboManager.
2. Identificar instalación.
3. Identificar descarga.
4. Identificar arquitectura de binario.
5. Identificar versión compatible.
6. Identificar inicialización del repositorio.
7. Identificar arranque.
8. Identificar detención.
9. Identificar estado del daemon.
10. Identificar API.
11. Identificar gateway.
12. Identificar publicación.
13. Identificar recuperación.
14. Identificar operaciones de pinning.
15. Identificar configuración de red.
16. Identificar errores y recuperación.
17. Identificar persistencia del repositorio.

### Traducción gráfica

Crear un módulo IPFS que muestre:

- Estado de Kubo.
- Versión.
- Estado del daemon.
- Estado de conexión.
- Repositorio.
- Espacio utilizado, si está disponible.
- API.
- Gateway.
- Operaciones de contenido.
- Errores.
- Diagnósticos.

### Instalación

El instalador DEB debe resolver la instalación de Kubo cuando sea necesario.

Debe comprobar arquitectura, integridad del binario y compatibilidad.

No descargar ni ejecutar binarios sin verificar su procedencia e integridad.

No destruir ni reinicializar un repositorio existente durante una actualización.

### Criterio de aceptación

Kubo debe funcionar como motor real y conservar el repositorio del usuario.

Las operaciones IPFS deben ser comprobables mediante los servicios originales.

***

# FASE 6 — CONTENT MANAGER Y CID

### Objetivo

Migrar las operaciones de administración de contenido.

### Actividades

1. Auditar ContentManager.
2. Identificar publicación.
3. Identificar recuperación.
4. Identificar CIDs.
5. Identificar metadatos.
6. Identificar registros.
7. Identificar relaciones con StorageManager.
8. Identificar relaciones con KuboManager.
9. Identificar bibliotecas externas.
10. Identificar errores.

### Traducción gráfica

Crear un administrador de contenido.

Debe mostrar los identificadores y operaciones reales.

Cada acción debe utilizar el motor original.

### Criterio de aceptación

La aplicación debe poder realizar las operaciones de contenido existentes y comprobar los resultados.

***

# FASE 7 — EVIDENCE MANAGER

### Objetivo

Migrar la gestión de evidencias.

### Actividades

1. Auditar EvidenceManager.
2. Identificar tipos de evidencia.
3. Identificar formatos.
4. Identificar metadatos.
5. Identificar almacenamiento.
6. Identificar identificadores.
7. Identificar relaciones con IPFS.
8. Identificar mecanismos de integridad.
9. Identificar operaciones de recuperación.
10. Identificar dependencias.

### Traducción gráfica

Crear una interfaz de gestión de evidencias.

Debe permitir consultar y ejecutar las operaciones que realmente existan.

No incorporar mecanismos criptográficos nuevos sin documentar su arquitectura y compatibilidad.

### Criterio de aceptación

Las evidencias deben conservar su integridad y poder recuperarse mediante los mecanismos originales.

***

# FASE 8 — RED, NODOS Y COMUNICACIONES

### Objetivo

Migrar los servicios de conectividad y administración de nodos.

### Actividades

1. Auditar NodeNetwork.
2. Auditar identidad IPFS.
3. Auditar Native P2P.
4. Auditar TLS Transport.
5. Auditar Trust Store.
6. Auditar Record Replicator.
7. Auditar certificados.
8. Auditar conexiones.
9. Auditar autenticación.
10. Auditar operaciones entre nodos.
11. Auditar errores.
12. Identificar puertos y dependencias.

### Traducción gráfica

Crear un módulo de red que permita visualizar:

- Identidad del nodo.
- Estado de conectividad.
- Nodos conocidos.
- Servicios de comunicación.
- Certificados.
- Estado de confianza.
- Registros de conexión.
- Errores.

No mostrar un nodo como conectado si no existe evidencia de conectividad real.

### Criterio de aceptación

Las operaciones de red deben funcionar con los protocolos originales y sus controles de seguridad.

***

# FASE 9 — APLICACIONES Y MOTORES INTERNOS

### Objetivo

Auditar y migrar los módulos que se ejecutan dentro de Node Core OS.

### Módulos que deben investigarse

- Node Core.
- My Life / Node Blog.
- HashPaper.
- ExternalCIDLibrary.
- P2P Contracts.
- Otros módulos descubiertos durante la auditoría.

### Actividades

Para cada módulo:

1. Identificar su estado.
2. Identificar su código.
3. Identificar su entrada.
4. Identificar sus funciones.
5. Identificar sus dependencias.
6. Identificar sus motores.
7. Identificar su almacenamiento.
8. Identificar sus relaciones.
9. Definir su interfaz gráfica.
10. Definir sus pruebas.

### Estados especiales

Un módulo suspendido debe conservar su estado documental.

Un módulo experimental no debe presentarse como funcional.

Un módulo documentado pero no implementado debe mantenerse separado de los módulos ejecutables.

### Criterio de aceptación

Cada aplicación debe tener su propia ficha de auditoría y validación.

***

# FASE 10 — AUDITORÍA DE LA GUI EXISTENTE

### Objetivo

Aprovechar el desarrollo gráfico existente y evitar duplicaciones.

### Referencia inicial

PR #235: conexión de Node Core OS 1.5.6 con servicios compartidos.

También deben revisarse:

- PR #236.
- feat/desktop-gui-v1.5.6.
- feat/gui-deb-1.5.6.
- gui-arm64-v1.5.6.
- terminal-deb-1.5.6.

### Actividades

1. Revisar cada rama.
2. Revisar cada PR.
3. Identificar archivos gráficos.
4. Identificar servicios.
5. Identificar conexiones con runtime.
6. Identificar motores conectados.
7. Identificar operaciones simuladas.
8. Identificar operaciones reales.
9. Identificar pantallas incompletas.
10. Identificar dependencias.
11. Identificar errores.
12. Identificar pruebas existentes.
13. Comparar contra la versión 1.5.6.

### Criterio de aceptación

Disponer de un inventario de reutilización que determine qué código puede conservarse, qué debe corregirse y qué debe desarrollarse.

No duplicar módulos que ya estén implementados correctamente.

***

# FASE 11 — COMPATIBILIDAD LINUX ARM64 Y LINDESK

### Objetivo

Establecer la plataforma real de destino.

### Actividades

1. Identificar distribución Linux.
2. Identificar versión.
3. Identificar arquitectura.
4. Identificar ABI.
5. Identificar libc.
6. Identificar gestor de paquetes.
7. Identificar entorno gráfico.
8. Identificar librerías gráficas.
9. Identificar soporte de servicios.
10. Identificar permisos.
11. Identificar herramientas disponibles.
12. Identificar restricciones de seguridad.

### Dependencias

Clasificar:

- Python.
- Librerías Python.
- Herramientas de terminal.
- Librerías del sistema.
- Motores nativos.
- Kubo.
- Componentes gráficos.
- Servicios.
- Certificados.
- Dependencias ARM64.

### Matriz de compatibilidad

Cada dependencia debe registrar:

- Nombre.
- Versión.
- Arquitectura.
- Procedencia.
- Tipo.
- Dependencias adicionales.
- Método de instalación.
- Compatibilidad.
- Resultado de prueba.

### Criterio de aceptación

No se aprobará una dependencia únicamente porque exista un paquete ARM64.

Debe comprobarse su compatibilidad con el sistema real de LinDesk.

***

# FASE 12 — ARQUITECTURA COMPARTIDA DE SERVICIOS

### Objetivo

Conectar la interfaz gráfica con los motores originales.

### Directriz arquitectónica

La GUI no debe implementar por separado la lógica de los motores.

Debe comunicarse con una capa de servicios compartidos que utilice los componentes originales de Node Core OS.

### Responsabilidades de la capa compartida

1. Inicializar runtime.
2. Gestionar ciclo de vida.
3. Ejecutar operaciones.
4. Validar entradas.
5. Gestionar permisos.
6. Comunicar resultados.
7. Comunicar errores.
8. Actualizar estados.
9. Gestionar procesos.
10. Administrar eventos.

### Reglas

No duplicar servicios.

No sustituir operaciones reales por respuestas simuladas.

No ejecutar comandos arbitrarios construidos directamente desde entradas de usuario.

Utilizar interfaces de servicios controladas.

Gestionar correctamente procesos asíncronos y operaciones prolongadas.

No bloquear la interfaz gráfica durante operaciones de motores.

### Criterio de aceptación

Cada módulo gráfico debe demostrar su conexión con el servicio correspondiente.

***

# FASE 13 — DESARROLLO DE LA INTERFAZ GRÁFICA

### Objetivo

Traducir las operaciones originales a una experiencia de escritorio.

### Organización inicial propuesta

1. Dashboard.
2. Identidad.
3. Node Core.
4. BIOS.
5. Storage.
6. IPFS.
7. Content.
8. Evidence.
9. Network.
10. Applications.
11. Security.
12. Diagnostics.
13. Configuration.

Esta organización es provisional y debe ajustarse a los resultados de la auditoría.

### Reglas de interfaz

Cada pantalla debe tener:

- Nombre del módulo.
- Estado del servicio.
- Información real.
- Operaciones disponibles.
- Acciones.
- Resultados.
- Mensajes de error.
- Indicadores de actividad.

Los controles deben representar funciones existentes.

Un botón debe tener una acción real.

No presentar elementos ficticios como si fueran servicios activos.

### Criterio de aceptación

Cada pantalla debe estar conectada a sus servicios y superar las pruebas correspondientes.

***

# FASE 14 — INSTALADOR DEB ARM64

### Objetivo

Crear un paquete DEB instalable y funcional.

### Actividades

1. Identificar dependencias.
2. Definir estructura del paquete.
3. Preparar ejecutables.
4. Preparar servicios.
5. Preparar archivos de configuración.
6. Preparar entradas de escritorio.
7. Preparar iconos.
8. Preparar permisos.
9. Preparar scripts de instalación.
10. Preparar scripts de actualización.
11. Preparar desinstalación.
12. Integrar instalación de Kubo.
13. Verificar arquitectura.
14. Construir el paquete.
15. Instalarlo en LinDesk.

### Reglas de instalación

La instalación debe ser reproducible.

Debe detectar dependencias existentes.

Debe evitar sobrescribir información del usuario.

Debe preservar repositorios IPFS.

Debe permitir actualizar la aplicación sin perder datos.

Debe separar archivos del programa de los datos personales del nodo.

La descarga de dependencias externas debe comprobar origen e integridad.

### Criterio de aceptación

El DEB debe instalarse, iniciar, funcionar, actualizarse y desinstalarse correctamente sin destruir datos del usuario.

***

# FASE 15 — VALIDACIÓN FUNCIONAL

### Objetivo

Comprobar que la aplicación de escritorio conserva las funcionalidades originales.

### Tipos de pruebas

1. Pruebas unitarias.
2. Pruebas de integración.
3. Pruebas de servicios reales.
4. Pruebas de almacenamiento.
5. Pruebas IPFS.
6. Pruebas de red.
7. Pruebas de identidad.
8. Pruebas de seguridad.
9. Pruebas gráficas.
10. Pruebas ARM64.
11. Pruebas de instalación.
12. Pruebas de actualización.
13. Pruebas de recuperación.

### Comparación terminal/escritorio

Para cada operación:

A. Ejecutar la operación original en terminal.

B. Registrar entradas.

C. Registrar resultados.

D. Ejecutar la operación equivalente en escritorio.

E. Registrar entradas.

F. Registrar resultados.

G. Comparar ambos comportamientos.

H. Documentar diferencias.

I. Corregir discrepancias.

J. Repetir pruebas.

### Criterio de aceptación

Una operación solo puede marcarse como validada cuando existe evidencia de equivalencia funcional y se han comprobado sus dependencias.

***

# 7. IDENTIFICADORES Y TRAZABILIDAD

Cada funcionalidad tendrá un identificador único.

Ejemplo:

NCOS-ID-001 — Identidad del nodo.

NCOS-BIOS-001 — Storage.

NCOS-BIOS-002 — Kubo.

NCOS-STORAGE-001 — Lectura local.

NCOS-IPFS-001 — Estado de daemon.

NCOS-CONTENT-001 — Publicación de contenido.

NCOS-NETWORK-001 — Conectividad.

NCOS-GUI-001 — Dashboard.

NCOS-PKG-001 — Instalador DEB.

Los identificadores no deben cambiar cuando se actualicen los documentos.

Cada identificador debe enlazar:

- Código original.
- Auditoría.
- Especificación gráfica.
- Implementación.
- Pruebas.
- Evidencias.

# 8. ESTADOS OFICIALES DE LAS FUNCIONALIDADES

Estados permitidos:

**IDENTIFICADA:** localizada en el código.

**AUDITADA:** comportamiento comprendido.

**DOCUMENTADA:** especificación escrita.

**IMPLEMENTADA:** existe código de escritorio.

**PROBADA:** existen pruebas ejecutadas.

**VALIDADA:** se comprobó equivalencia funcional.

**SUSPENDIDA:** implementación detenida por decisión documentada.

**OBSOLETA:** no debe migrarse sin una decisión expresa.

**BLOQUEADA:** depende de una funcionalidad pendiente.

No utilizar el estado VALIDADA para funcionalidades que solamente compilan o muestran una interfaz.

# 9. PROTOCOLO DE TRABAJO PARA GITHUB CALL TOOL

El agente debe respetar el siguiente procedimiento.

## 9.1. Antes de trabajar

1. Leer este Workplan.
2. Consultar los documentos maestros.
3. Identificar el módulo autorizado.
4. Consultar su ficha de auditoría.
5. Identificar sus dependencias.
6. Identificar su estado.
7. Confirmar qué puede modificarse.

## 9.2. Durante la auditoría

1. Utilizar operaciones de lectura.
2. Consultar el código original.
3. Registrar referencias.
4. Seguir las dependencias.
5. Documentar resultados.
6. Identificar dudas.
7. No modificar código.

## 9.3. Durante el desarrollo autorizado

1. Trabajar únicamente en el módulo aprobado.
2. Conservar los servicios originales.
3. No alterar funcionalidades ajenas.
4. No modificar datos de usuario durante pruebas sin respaldo.
5. Implementar pruebas.
6. Documentar cambios.
7. Presentar diferencias.
8. Solicitar revisión antes de integrar.

## 9.4. Al terminar una tarea

Informar:

- Identificador del módulo.
- Archivos consultados.
- Archivos modificados.
- Funciones auditadas.
- Dependencias.
- Cambios realizados.
- Pruebas ejecutadas.
- Resultados.
- Errores.
- Limitaciones.
- Estado final.
- Próxima tarea recomendada.

## 9.5. Acciones prohibidas sin autorización

- Modificar la rama principal.
- Fusionar ramas.
- Crear releases.
- Publicar paquetes.
- Eliminar archivos.
- Reemplazar motores.
- Cambiar estructuras de datos.
- Modificar configuraciones del usuario.
- Ejecutar migraciones destructivas.
- Cambiar protocolos originales.

***

# 10. ORDEN DE EJECUCIÓN Y DEPENDENCIAS

El orden obligatorio es:

**ETAPA A — INVESTIGACIÓN**

Fase 0: Inventario de fuentes.

Fase 1: Reconstrucción funcional.

Fase 2: BIOS.

Fase 3: Identidad.

Fase 4: Storage.

Fase 5: Kubo/IPFS.

Fase 6: Content.

Fase 7: Evidence.

Fase 8: Network.

Fase 9: Aplicaciones.

Fase 10: Auditoría GUI existente.

Fase 11: Compatibilidad.

**ETAPA B — DISEÑO**

Fase 12: Arquitectura compartida.

Fase 13: Especificación gráfica.

**ETAPA C — DESARROLLO**

Implementación por módulos, respetando las dependencias identificadas.

**ETAPA D — DISTRIBUCIÓN**

Fase 14: Instalador DEB.

**ETAPA E — VALIDACIÓN**

Fase 15: Pruebas y aceptación.

No es obligatorio esperar a que toda la auditoría termine para diseñar un módulo ya auditado, pero ningún módulo puede implementarse sin su especificación funcional y sus dependencias conocidas.

Las dependencias cruzadas deben estar resueltas antes de aprobar la integración.

***

# 11. CRITERIOS DE ACEPTACIÓN GLOBAL

La migración se considerará terminada cuando:

1. Todas las funcionalidades originales seleccionadas estén inventariadas.
2. Todas las funcionalidades seleccionadas tengan especificaciones.
3. Los motores originales estén integrados.
4. No existan simulaciones presentadas como operaciones reales.
5. Los servicios compartidos estén conectados.
6. La identidad del nodo se conserve.
7. La identidad del administrador se conserve.
8. El almacenamiento local funcione.
9. Kubo/IPFS funcione.
10. Los módulos de red funcionen según sus capacidades originales.
11. Las aplicaciones internas estén clasificadas y conectadas según su estado.
12. Las dependencias estén verificadas.
13. El DEB ARM64 esté construido.
14. El instalador funcione en LinDesk.
15. Las pruebas funcionales estén documentadas.
16. Los datos del usuario sobrevivan a actualizaciones.
17. Los errores y limitaciones estén documentados.
18. La aplicación pueda utilizarse sin depender de una terminal abierta permanentemente, salvo operaciones justificadas.

# 12. REGISTRO DE RIESGOS

Se deben mantener registrados como mínimo:

- Diferencias entre GNU/Linux y Termux.
- Incompatibilidad de binarios.
- Dependencias no disponibles en ARM64.
- Diferencias entre libc.
- Incompatibilidad gráfica.
- Cambios de arquitectura entre 1.5.6 y 1.6.0.
- Motores suspendidos.
- Funciones parcialmente implementadas.
- Diferencias entre ramas.
- Pérdida de datos.
- Problemas de permisos.
- Fallos de Kubo.
- Servicios no disponibles.
- Operaciones que todavía dependen de terminal.
- Riesgos de privacidad.
- Errores de actualización.

Cada riesgo debe tener:

- Identificador.
- Descripción.
- Impacto.
- Probabilidad.
- Dependencias.
- Solución.
- Estado.

# 13. PROTECCIÓN DE DATOS Y SEGURIDAD

La aplicación debe conservar las medidas de protección originales y documentar las nuevas que sean necesarias.

Se debe comprobar:

- Permisos de archivos.
- Propietarios.
- Protección de claves.
- Protección de certificados.
- Datos personales.
- Autenticación.
- Comunicaciones.
- Procesos privilegiados.
- Acceso a API.
- Integridad de archivos.

Los datos deben mantenerse transparentes para el administrador autorizado.

La incorporación futura de mecanismos de conocimiento cero se evaluará después de demostrar el funcionamiento completo de las operaciones que correspondan.

No introducir pruebas de conocimiento cero de manera improvisada ni utilizarlas para ocultar errores de implementación.

# 14. ENTREGABLES FINALES

Al terminar el proyecto deberán existir:

1. Inventario de código original.
2. Auditoría funcional completa.
3. Catálogo de motores.
4. Catálogo de dependencias.
5. Workplan de migración.
6. Especificaciones de pantallas.
7. Arquitectura compartida.
8. Aplicación gráfica.
9. Integración de motores.
10. Instalador DEB ARM64.
11. Matriz de compatibilidad LinDesk.
12. Informe de pruebas.
13. Informe de seguridad.
14. Registro de limitaciones.
15. Manual de instalación.
16. Manual de administración.
17. Manual de recuperación.

# 15. ESTADO INICIAL DEL PROYECTO

Al aprobar este Workplan:

- La versión de referencia será 1.5.6.
- Se auditarán GNU/Linux y Termux.
- La versión 1.6.0 será referencia complementaria.
- Se revisarán las implementaciones gráficas existentes.
- El repositorio permanecerá sin modificaciones durante la auditoría.
- No se autoriza todavía la creación de commits.
- No se autoriza todavía la fusión de ramas.
- No se autoriza todavía la construcción de releases.
- No se autoriza todavía la publicación de paquetes.

La primera actividad será completar el inventario de fuentes y reconstruir el flujo de ejecución de la versión original.

***

# 16. PRINCIPIO FINAL DEL PROYECTO

Node Core OS Desktop debe ser una representación gráfica funcional del Node Core OS original.

La aplicación no debe perder su identidad arquitectónica, sus motores, sus protocolos ni sus capacidades de almacenamiento descentralizado.

Cada función debe poder rastrearse hasta su origen.

Cada implementación debe poder comprobarse.

Cada dependencia debe conocerse.

Cada resultado debe ser transparente.

Cada operación debe funcionar realmente.

**Primero comprender. Después documentar. Luego implementar. Finalmente comprobar.**

Este Workplan es la referencia de ingeniería para conducir la migración de Node Core OS Terminal 1.5.6 hacia Node Core OS Desktop Linux ARM64 compatible con LinDesk.

**FIN DEL MASTER WORKPLAN.**
