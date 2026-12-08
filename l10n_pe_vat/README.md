# Haydato Localización Perú para Odoo Enterprise

Adaptación del módulo original `l10n_pe_vat` creado por Amet Marcelo y atribuido a HFoc en su manifiesto. Mantiene el nombre técnico, las vistas, campos fiscales y el catálogo postal. El complemento funciona con la localización peruana de Odoo y usa exclusivamente `https://haydato.com/api/`.

## Instalación o actualización

1. Escoge el ZIP de la misma versión mayor de Odoo. En una base de pruebas, sustituye la carpeta anterior `l10n_pe_vat` si ya está instalada, y actualiza el módulo; si es nueva, instala Haydato Localización Perú.
2. Configura `HAYDATO_API_KEY` en el entorno del proceso de Odoo y reinicia. Este módulo ya no necesita `api_data_token`; otros complementos pueden seguir utilizándolo.
3. Guarda un contacto peruano con RUC en el campo fiscal o DNI en identificadores adicionales y pulsa **Consultar RUC/DNI**. El módulo actualiza el nombre y, para RUC, los datos fiscales y el domicilio disponibles. Resuelve el ubigeo nativo y aplica la regla postal existente al cambiar de distrito.
4. Para buenos contribuyentes, retención, percepción y entidades exceptuadas, abre **Datos SUNAT · Haydato** y pulsa **Consultar padrones en Haydato**. Se hacen hasta cuatro consultas independientes que pueden consumir créditos. Un resultado no confirmado no certifica que el contribuyente esté fuera de un padrón.

Las consultas exitosas con el documento vigente actualizan la ficha; los errores del servicio no reemplazan los datos básicos. Haydato devuelve el nombre completo del DNI y el módulo no intenta reconstruir apellidos separados. El código postal se basa en el [catálogo del MTC](https://www.datosabiertos.gob.pe/dataset/mtc-codigo-postal-peru/resource/111b6346-7b29-42ca-a7c7-463fe0de1141) y debe verificarse para la dirección exacta.

**Operado por AM CODE DESARROLLOS DIGITALES E.I.R.L.** · RUC 20614758695 · [Haydato](https://haydato.com/) · [Documentación](https://haydato.com/documentacion)
