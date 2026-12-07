<img src="assets/haydato-icon.svg" width="64" height="64" alt="Logo de Haydato">

# Haydato RUC para Odoo 16.0 Enterprise

Consulta el RUC del contacto desde la pestaña **Haydato** y guarda la razón social, el estado y la condición en campos separados de la ficha. El módulo está dirigido a instalaciones de Odoo Enterprise 16.0 que admitan complementos personalizados.

1. Copia `haydato_ruc` a una carpeta del `addons_path` de Odoo.
2. Configura la variable de entorno `HAYDATO_API_KEY` para el proceso de Odoo y reinicia el servicio.
3. Actualiza la lista de aplicaciones e instala **Haydato RUC**.
4. En un contacto editable y guardado, coloca un RUC peruano de 11 dígitos en la identificación fiscal. Abre la pestaña **Haydato** y pulsa **Consultar RUC**.

El módulo guarda razón social, estado y condición en campos propios. El nombre y la identificación fiscal conservan sus valores. Para Odoo gestionado, el alojamiento debe admitir módulos personalizados y variables de entorno.

En una base de prueba con el módulo instalado, se puede ejecutar `tests/odoo_install_probe.py` mediante `odoo-bin shell`. La prueba consulta el RUC público de SUNAT y revierte los cambios de la base de Odoo al terminar. La API de Haydato registra el consumo de la consulta.

## Validación

Instalación verificada en Odoo Enterprise 16.0 con el addon oficial `web_enterprise` y una base de datos de prueba. Las tres pruebas nativas pasaron. La consulta real a la API de Haydato devolvió el estado **ACTIVO** y la condición **HABIDO** para el RUC público de SUNAT (`20131312955`). Se verificó que el nombre del contacto conservó su valor y se revirtieron los cambios de prueba en Odoo.

## Pruebas nativas en Enterprise

En una base desechable de la misma serie, configura `addons_path` con los addons oficiales de Odoo, el repositorio Enterprise autorizado y este módulo. Ejecuta las pruebas con el servidor HTTP limitado a localhost.

```sh
odoo-bin -d haydato_qa -i web_enterprise,haydato_ruc --test-tags=/haydato_ruc \
  --without-demo=all --http-interface=127.0.0.1 --stop-after-init
```

Las pruebas verifican que la consulta actualiza únicamente los campos fiscales de Haydato, que un fallo del proveedor conserva el resultado anterior y que un usuario sin permiso de escritura no llama a la API. Usan respuestas simuladas. Para una consulta real, ejecuta también `tests/odoo_install_probe.py` en esa base.
