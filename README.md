<img src="assets/haydato-icon.svg" width="64" height="64" alt="Logo de Haydato">

# Haydato RUC para Odoo Enterprise

El módulo agrega una pestaña **Haydato** a los contactos. Consulta el RUC de la identificación fiscal, y guarda razón social, estado y condición en campos propios del contacto. La clave de API permanece en el servidor y la consulta exige permiso de escritura sobre el contacto.

## Versiones

| Odoo Enterprise | Rama | ZIP instalable | Validación disponible |
| --- | --- | --- | --- |
| 16 | [16.0](https://github.com/haydato/haydato-odoo/tree/16.0) | [Descargar ZIP](https://github.com/haydato/haydato-odoo/releases/download/v16.0.0.1.0/haydato-ruc-odoo16-v16.0.0.1.0.zip) | Instalación con web_enterprise oficial, consulta real y tres pruebas nativas verificadas. |
| 17 | [17.0](https://github.com/haydato/haydato-odoo/tree/17.0) | [Descargar ZIP](https://github.com/haydato/haydato-odoo/releases/download/v17.0.0.1.0/haydato-ruc-odoo17-v17.0.0.1.0.zip) | Instalación con web_enterprise oficial, consulta real y tres pruebas nativas verificadas. |
| 18 | [18.0](https://github.com/haydato/haydato-odoo/tree/18.0) | [Descargar ZIP](https://github.com/haydato/haydato-odoo/releases/download/v18.0.0.1.1/haydato-ruc-odoo18-v18.0.0.1.1.zip) | Instalación con web_enterprise oficial, consulta real y tres pruebas nativas verificadas. |
| 19 | [19.0](https://github.com/haydato/haydato-odoo/tree/19.0) | [Descargar ZIP](https://github.com/haydato/haydato-odoo/releases/download/v19.0.0.1.0/haydato-ruc-odoo19-v19.0.0.1.0.zip) | Instalación con web_enterprise oficial, consulta real y tres pruebas nativas verificadas. |
| 20 | [20.0](https://github.com/haydato/haydato-odoo/tree/20.0) | [Descargar ZIP](https://github.com/haydato/haydato-odoo/releases/download/v20.0.0.1.0/haydato-ruc-odoo20-v20.0.0.1.0.zip) | Instalación con web_enterprise oficial, consulta real y tres pruebas nativas verificadas. |

Cada rama documenta su instalación y las pruebas nativas. La instalación y la consulta a la API de Haydato con el RUC público de SUNAT se verificaron en bases de prueba de cada serie. Consulta la [política oficial de soporte de Odoo](https://www.odoo.com/documentation/20.0/administration/supported_versions.html) para evaluar las series anteriores.

## Instalación

1. Descarga el ZIP de la misma versión mayor que tu instancia y extráelo.
2. Copia la carpeta `haydato_ruc` a una ruta incluida en `addons_path`. En Odoo.sh, incorpora la carpeta al repositorio de módulos personalizados y usa primero un entorno de pruebas.
3. Configura `HAYDATO_API_KEY` en el proceso de Odoo. Actualiza la lista de aplicaciones e instala **Haydato RUC**.
4. Abre un contacto editable con un RUC autorizado y pulsa **Consultar RUC** en la pestaña **Haydato**.

Abre los cambios contra la rama de la versión que modificas. Para portar una corrección, revisa y prueba el cambio en cada rama de destino. Este repositorio distribuye el conector de Haydato. Odoo Enterprise se obtiene con la licencia correspondiente.

[Haydato](https://haydato.com) · [Documentación API](https://haydato.com/documentacion#endpoint-ruc) · [Organización en GitHub](https://github.com/haydato)

## Guía para desarrolladores

### Requisitos

Odoo Enterprise 16, 17, 18, 19 o 20 con soporte para módulos personalizados y acceso a la configuración del servidor.

### Flujo de consulta

El módulo extiende res.partner. Comprueba el permiso de escritura y guarda la razón social, el estado y la condición en haydato_razon_social, haydato_estado y haydato_condicion. Conserva el nombre y la identificación fiscal originales.

Todos los conectores consultan `GET https://haydato.com/api/ruc/{ruc}` desde el servidor. Mantén la clave fuera del repositorio y usa un RUC autorizado. Consulta los parámetros y la respuesta en la [referencia de RUC](https://haydato.com/documentacion#endpoint-ruc).

### Diagnóstico

Si no aparece la pestaña, revisa que el módulo esté instalado y que el ZIP corresponda a tu versión mayor. Si la consulta falla, revisa el RUC, la clave y la conexión HTTPS desde Odoo.

### Verificación

En una base temporal, instala web_enterprise y haydato_ruc con --test-tags=/haydato_ruc. El script tests/odoo_install_probe.py se ejecuta con odoo-bin shell para una consulta real y revierte el contacto de prueba.

[Guía en Haydato](https://haydato.com/documentacion#odoo)
