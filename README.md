# Haydato RUC y DNI para Odoo Enterprise

Conector de AM CODE DESARROLLOS DIGITALES E.I.R.L. para consultar documentos peruanos desde Contactos en Odoo. El nombre técnico sigue siendo `haydato_ruc`, por lo que puedes actualizar instalaciones anteriores de ese conector.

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
