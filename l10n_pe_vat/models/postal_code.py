# -*- coding: utf-8 -*-

from odoo import fields, models


class PeruPostalCode(models.Model):
    _name = 'res.partner.pe.postal.code'
    _description = 'Peru Postal Code'
    _order = 'district_code, is_default desc, source_frequency desc, zipcode, name'

    name = fields.Char(required=True, index=True)
    district_code = fields.Char(required=True, index=True)
    zipcode = fields.Char(required=True, size=5, index=True)
    locality_count = fields.Integer(string='Localidades de referencia')
    source_frequency = fields.Integer(string='Frecuencia en el catálogo MTC')
    is_default = fields.Boolean(string='Código predeterminado', index=True)

    _sql_constraints = [
        (
            'district_zipcode_unique',
            'unique(district_code, zipcode)',
            'El código postal ya está registrado para este distrito.',
        ),
    ]
