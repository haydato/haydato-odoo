# Haydato para Odoo Enterprise

Módulo oficial de AM CODE DESARROLLOS DIGITALES E.I.R.L. para consultar RUC, DNI y padrones SUNAT desde Contactos. Su nombre técnico es `l10n_pe_vat`. Incluye los campos fiscales del módulo original, autocompletado de domicilio, ubigeo y catálogo de códigos postales peruanos.

## Descargas

| Odoo Enterprise | Rama | ZIP instalable |
| --- | --- | --- |
| 16 | [16.0](https://github.com/haydato/haydato-odoo/tree/16.0) | [Descargar ZIP](https://github.com/haydato/haydato-odoo/releases/download/l10n-pe-vat-v16.0.2.0.0/haydato-localizacion-peru-odoo16-l10n-pe-vat-v16.0.2.0.0.zip) |
| 17 | [17.0](https://github.com/haydato/haydato-odoo/tree/17.0) | [Descargar ZIP](https://github.com/haydato/haydato-odoo/releases/download/l10n-pe-vat-v17.0.2.0.0/haydato-localizacion-peru-odoo17-l10n-pe-vat-v17.0.2.0.0.zip) |
| 18 | [18.0](https://github.com/haydato/haydato-odoo/tree/18.0) | [Descargar ZIP](https://github.com/haydato/haydato-odoo/releases/download/l10n-pe-vat-v18.0.2.0.0/haydato-localizacion-peru-odoo18-l10n-pe-vat-v18.0.2.0.0.zip) |
| 19 | [19.0](https://github.com/haydato/haydato-odoo/tree/19.0) | [Descargar ZIP](https://github.com/haydato/haydato-odoo/releases/download/l10n-pe-vat-v19.0.2.0.1/haydato-localizacion-peru-odoo19-l10n-pe-vat-v19.0.2.0.1.zip) |
| 20 | [20.0](https://github.com/haydato/haydato-odoo/tree/20.0) | [Descargar ZIP](https://github.com/haydato/haydato-odoo/releases/download/l10n-pe-vat-v20.0.2.0.0/haydato-localizacion-peru-odoo20-l10n-pe-vat-v20.0.2.0.0.zip) |

La rama main corresponde a Odoo 18. Instala la descarga de la misma versión mayor de tu instancia.

## Instalación y actualización

1. Coloca la carpeta `l10n_pe_vat` del ZIP en `addons_path`.
2. Configura `HAYDATO_API_KEY` en el entorno del proceso de Odoo y reinicia el servicio.
3. Actualiza la lista de aplicaciones e instala **Haydato Localización Perú**. Si ya utilizas `l10n_pe_vat`, sustituye su carpeta y actualiza ese módulo primero en una base de pruebas.
4. Guarda el contacto con su tipo de documento peruano y pulsa **Consultar RUC/DNI**. La consulta actualiza el nombre y los datos fiscales disponibles. En Odoo 20, el DNI se introduce en Identificadores adicionales.
5. En **Datos SUNAT · Haydato**, consulta buenos contribuyentes, retención, percepción y entidades exceptuadas. Se hacen hasta cuatro consultas que pueden consumir créditos.

El catálogo postal propone un código por distrito y permite escoger otro. Verifica el código de la dirección exacta. Los errores de consulta conservan los datos básicos del contacto y los resultados de padrones sin confirmar se muestran como tales.

## Instalaciones de la edición anterior

`haydato_ruc` quedó retirado. Las nuevas instalaciones usan `l10n_pe_vat`. Si instalaste la edición anterior, exporta sus resultados consultados antes de desinstalarla y realiza el cambio en una copia de tu base. Conserva el respaldo hasta verificar los contactos. Los datos de `l10n_pe_vat` se mantienen al actualizar ese mismo módulo.

## Verificación

```sh
python tests/odoo_client_test.py
python tests/l10n_pe_vat_client_test.py
odoo-bin -d haydato_qa -i web_enterprise,l10n_pe_vat --test-enable --test-tags=/l10n_pe_vat --without-demo=all --http-interface=127.0.0.1 --stop-after-init
```

Las pruebas usan respuestas simuladas. La adaptación conserva la licencia LGPL-3 y la atribución original en el módulo.

[Guía e instalación](https://haydato.com/integraciones/odoo) · [Documentación del módulo](l10n_pe_vat/README.md) · [API de Haydato](https://haydato.com/documentacion)
