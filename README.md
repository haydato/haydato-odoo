# Haydato RUC y DNI para Odoo Enterprise

Conector de AM CODE DESARROLLOS DIGITALES E.I.R.L. para consultar documentos peruanos desde Contactos en Odoo. El nombre técnico sigue siendo `haydato_ruc`, por lo que puedes actualizar instalaciones anteriores de ese conector.

## Versiones

| Odoo Enterprise | Rama | ZIP instalable |
| --- | --- | --- |
| 16 | [16.0](https://github.com/haydato/haydato-odoo/tree/16.0) | [Descargar ZIP](https://github.com/haydato/haydato-odoo/releases/download/v16.0.0.2.0/haydato-ruc-odoo16-v16.0.0.2.0.zip) |
| 17 | [17.0](https://github.com/haydato/haydato-odoo/tree/17.0) | [Descargar ZIP](https://github.com/haydato/haydato-odoo/releases/download/v17.0.0.2.0/haydato-ruc-odoo17-v17.0.0.2.0.zip) |
| 18 | [18.0](https://github.com/haydato/haydato-odoo/tree/18.0) | [Descargar ZIP](https://github.com/haydato/haydato-odoo/releases/download/v18.0.0.2.0/haydato-ruc-odoo18-v18.0.0.2.0.zip) |
| 19 | [19.0](https://github.com/haydato/haydato-odoo/tree/19.0) | [Descargar ZIP](https://github.com/haydato/haydato-odoo/releases/download/v19.0.0.2.0/haydato-ruc-odoo19-v19.0.0.2.0.zip) |
| 20 | [20.0](https://github.com/haydato/haydato-odoo/tree/20.0) | [Descargar ZIP](https://github.com/haydato/haydato-odoo/releases/download/v20.0.0.2.0/haydato-ruc-odoo20-v20.0.0.2.0.zip) |

La rama main refleja Odoo 18. Usa la rama o el ZIP de la misma serie que tu instancia.

## Haydato Localización Perú

Si ya usas `l10n_pe_vat`, instala la edición de Localización Perú correspondiente a tu Odoo. Conserva ese nombre técnico, el catálogo postal y los campos originales. El conector `haydato_ruc` de la tabla anterior es una edición independiente.

| Odoo Enterprise | ZIP de Localización Perú |
| --- | --- |
| 16 | [Descargar](https://github.com/haydato/haydato-odoo/releases/download/l10n-pe-vat-v16.0.2.0.0/haydato-localizacion-peru-odoo16-l10n-pe-vat-v16.0.2.0.0.zip) |
| 17 | [Descargar](https://github.com/haydato/haydato-odoo/releases/download/l10n-pe-vat-v17.0.2.0.0/haydato-localizacion-peru-odoo17-l10n-pe-vat-v17.0.2.0.0.zip) |
| 18 | [Descargar](https://github.com/haydato/haydato-odoo/releases/download/l10n-pe-vat-v18.0.2.0.0/haydato-localizacion-peru-odoo18-l10n-pe-vat-v18.0.2.0.0.zip) |
| 19 | [Descargar](https://github.com/haydato/haydato-odoo/releases/download/l10n-pe-vat-v19.0.2.0.1/haydato-localizacion-peru-odoo19-l10n-pe-vat-v19.0.2.0.1.zip) |
| 20 | [Descargar](https://github.com/haydato/haydato-odoo/releases/download/l10n-pe-vat-v20.0.2.0.0/haydato-localizacion-peru-odoo20-l10n-pe-vat-v20.0.2.0.0.zip) |

[Guía de actualización](l10n_pe_vat/README.md) · [Descargas en Haydato](https://haydato.com/integraciones/odoo-localizacion-peru)

## Instalación

1. Descarga la versión correspondiente a tu Odoo y coloca la carpeta `haydato_ruc` en `addons_path`.
2. Define `HAYDATO_API_KEY` en el entorno del proceso de Odoo y reinicia el servicio. La clave nunca se guarda en la ficha.
3. Actualiza la lista de aplicaciones e instala o actualiza **Haydato RUC y DNI**.
4. Abre un contacto editable y guardado. Coloca el RUC de 11 dígitos o el DNI de 8 dígitos en Identificación fiscal y pulsa el botón correspondiente en **Haydato**.

El resultado queda separado de los datos existentes. **Usar nombre consultado** exige confirmación y comprueba que el documento sigue siendo el mismo. El domicilio y ubigeo se muestran si Haydato los devuelve. El código postal es referencial y no se copia automáticamente al contacto.

## Alcance y procedencia

El flujo se adaptó del módulo peruano `l10n_pe_vat`, atribuido a HFoc en su manifiesto LGPL-3. El catálogo local conserva el código predeterminado por distrito del cruce del piloto con el [catálogo postal del MTC](https://www.datosabiertos.gob.pe/dataset/mtc-codigo-postal-peru/resource/111b6346-7b29-42ca-a7c7-463fe0de1141). Verifica el código exacto antes de usarlo.

Este complemento utiliza los endpoints RUC y DNI de Haydato. Los padrones, el mantenimiento de ubigeos y los flujos específicos de proveedores del módulo original quedan fuera de esta edición. Es un módulo distinto de `l10n_pe_vat` y no migra sus campos ni su configuración en instalaciones existentes.

## Pruebas

```sh
python tests/odoo_client_test.py
odoo-bin -d haydato_qa -i web_enterprise,haydato_ruc --test-enable --test-tags=/haydato_ruc --without-demo=all --http-interface=127.0.0.1 --stop-after-init
```

Las pruebas usan respuestas simuladas y no consumen créditos. El repositorio incluye un sondeo real opcional para un entorno autorizado en `tests/odoo_install_probe.py`.

[Haydato](https://haydato.com/) · [Documentación API](https://haydato.com/documentacion) · [Guía de Odoo](https://haydato.com/integraciones/odoo)
