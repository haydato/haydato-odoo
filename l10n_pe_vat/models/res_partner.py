from odoo import fields, api, models, _
from odoo.exceptions import AccessError, UserError
import os
import unicodedata
import logging
from datetime import datetime

from ..client import HaydatoError, lookup_dni, lookup_padron, lookup_ruc, text_value

_logger = logging.getLogger(__name__)

class ResPartner(models.Model):
    _inherit = 'res.partner'

    def _get_pe_postal_code(self, district_id, zipcode=False):
        if not district_id:
            return self.env['res.partner.pe.postal.code']
        district_field = self._fields['l10n_pe_district']
        district = self.env[district_field.comodel_name].browse(district_id)
        domain = [('district_code', '=', district.code)]
        if zipcode:
            domain.append(('zipcode', '=', zipcode))
        return self.env['res.partner.pe.postal.code'].sudo().search(
            domain,
            order='is_default desc, source_frequency desc, zipcode asc',
            limit=1,
        )

    @api.model_create_multi
    def create(self, vals_list):
        prepared_vals = []
        for values in vals_list:
            vals = dict(values)
            district_id = vals.get('l10n_pe_district')
            if district_id:
                if vals.get('zip'):
                    postal_code = self._get_pe_postal_code(district_id, vals['zip'])
                    vals.setdefault('l10n_pe_postal_code_id', postal_code.id or False)
                else:
                    postal_code = self._get_pe_postal_code(district_id)
                    vals['zip'] = postal_code.zipcode or False
                    vals['l10n_pe_postal_code_id'] = postal_code.id or False
            prepared_vals.append(vals)
        return super().create(prepared_vals)

    def write(self, values):
        vals = dict(values)
        if 'l10n_pe_district' in vals and vals['l10n_pe_district']:
            district_id = vals['l10n_pe_district']
            if vals.get('zip'):
                postal_code = self._get_pe_postal_code(district_id, vals['zip'])
                vals.setdefault('l10n_pe_postal_code_id', postal_code.id or False)
            else:
                postal_code = self._get_pe_postal_code(district_id)
                vals['zip'] = postal_code.zipcode or False
                vals['l10n_pe_postal_code_id'] = postal_code.id or False
        elif 'zip' in vals and 'l10n_pe_postal_code_id' not in vals:
            # Keep the candidate selector synchronized with manually written C.P.
            vals['l10n_pe_postal_code_id'] = False
        if 'vat' not in vals:
            return super().write(vals)

        changed = self.filtered(lambda partner: (partner.vat or '') != (vals['vat'] or ''))
        unchanged = self - changed
        if unchanged:
            super(ResPartner, unchanged).write(vals)
        if changed:
            reset = {
                'haydato_documento_consultado': False,
                'haydato_padrones_ruc': False,
                'is_validated': False,
                'state': 'DRAFT',
                'condition': False,
                'ruc_address_condition': False,
                'full_name': False,
                'paternal_surname': False,
                'maternal_surname': False,
            }
            for prefix in ('good_taxpayer', 'retention_agent', 'perception_agent', 'exempted_perception'):
                reset.update(changed._haydato_padron_values(prefix, {}))
            super(ResPartner, changed).write(dict(reset, **vals))
        return True

    l10n_pe_ubigeo = fields.Char(
        string='Ubigeo',
        related='l10n_pe_district.code',
        readonly=True,
    )
    l10n_pe_postal_code_id = fields.Many2one(
        'res.partner.pe.postal.code',
        string='Ubicación del código postal',
        help='Odoo propone automáticamente el código predeterminado del distrito. Cámbielo si la dirección fiscal corresponde a otro C.P.',
        domain="[('district_code', '=', l10n_pe_district.code)]",
        ondelete='set null',
    )
    @api.onchange('l10n_pe_district')
    def _onchange_l10n_pe_district_postal_code(self):
        for partner in self:
            partner.l10n_pe_postal_code_id = False
            if partner.country_id.code != 'PE' or not partner.l10n_pe_district:
                continue

            # The district default is the most frequent postal code in the MTC
            # source rows. Ties are resolved by numeric postal code in the
            # imported catalog. The user can still choose another code or type
            # a different C.P. when the fiscal address requires it.
            default_postal_code = partner._get_pe_postal_code(partner.l10n_pe_district.id)
            partner.l10n_pe_postal_code_id = default_postal_code
            partner.zip = default_postal_code.zipcode or False

    @api.onchange('l10n_pe_postal_code_id')
    def _onchange_l10n_pe_postal_code_id(self):
        for partner in self:
            if partner.l10n_pe_postal_code_id:
                partner.zip = partner.l10n_pe_postal_code_id.zipcode

    @api.onchange('zip')
    def _onchange_zip_clear_postal_candidate(self):
        for partner in self:
            if partner.l10n_pe_postal_code_id and partner.zip != partner.l10n_pe_postal_code_id.zipcode:
                partner.l10n_pe_postal_code_id = False

    state = fields.Selection([
        ('DRAFT', 'BORRADOR'),
        ('ACTIVO', 'ACTIVO'),
        ('BAJA DE OFICIO', 'BAJA DE OFICIO'),
        ('BAJA DEFINITIVA', 'BAJA DEFINITIVA'),
        ('BAJA PROVISIONAL', 'BAJA PROVISIONAL'),
        ('SUSPENSION TEMPORAL', 'BAJA PROVISIONAL'),
        ('INHABILITADO-VENT.UN', 'INHABILITADO-VENT.UN'),
        ('BAJA MULT.INSCR. Y O', 'BAJA MULT.INSCR. Y O'),
        ('PENDIENTE DE INI. DE', 'PENDIENTE DE INI. DE'),
        ('OTROS OBLIGADOS', 'OTROS OBLIGADOS'),
        ('NUM. INTERNO IDENTIF', 'NUM. INTERNO IDENTIF'),
        ('ANUL.PROVI.-ACTO ILI', 'ANUL.PROVI.-ACTO ILI'),
        ('ANULACION - ACTO ILI', 'ANULACION - ACTO ILI'),
        ('BAJA PROV. POR OFICIO', 'BAJA PROV. POR OFICIO'),
        ('ANULACION - ERROR SU', 'ANULACION - ERROR SU')
    ], "Partner State", default="DRAFT")
    condition = fields.Selection([
        ('HABIDO', 'HABIDO'),
        ('NO HABIDO', 'NO HABIDO'),
        ('', 'NO HABIDO'),
        ('NO HALLADO', 'NO HALLADO'),
        ('PENDIENTE', 'PENDIENTE'),
        ('NO HALLADO SE MUDO D', 'NO HALLADO SE MUDO D'),
        ('NO HALLADO NO EXISTE', 'NO HALLADO NO EXISTE'),
        ('NO HALLADO FALLECIO', 'NO HALLADO FALLECIO'),
        ('-', 'NO HABIDO'),
        ('NO HALLADO OTROS MOT','NO HALLADO OTROS MOT'),
        ('NO APLICABLE', 'NO APLICABLE'),
        ('NO HALLADO NRO.PUERT', 'NO HALLADO NRO.PUERT'),
        ('NO HALLADO CERRADO', 'NO HALLADO CERRADO'),
        ('POR VERIFICAR', 'POR VERIFICAR'),
        ('NO HALLADO DESTINATA', 'NO HALLADO DESTINATA'),
        ('NO HALLADO RECHAZADO', 'NO HALLADO RECHAZADO')
    ], 'Condition')
    is_retention_agent = fields.Boolean('Es agente de retención')
    # Nuevos campos
    type_person = fields.Char(string="Tipo de Persona")
    paternal_surname = fields.Char(string="Apellido Paterno", readonly=True)
    maternal_surname = fields.Char(string="Apellido Materno", readonly=True)
    full_name = fields.Char(string="Nombre Completo", readonly=True)
    withholding_agent = fields.Boolean(string="Agente de Retención")
    good_taxpayer = fields.Boolean(string="Buen Contribuyente")
    perception_agent = fields.Boolean(string="Agente de Percepción")
    is_validated = fields.Boolean(string="Esta Validado")
    # datos RUC
    ruc_address_condition = fields.Char(string="Condición de Domicilio")
    show_tabs = fields.Boolean(string="Mostrar Pestañas", default=False)
    # datos Buenos Contribuyentes
    good_taxpayer_success = fields.Boolean(string="Consulta Exitosa")
    good_taxpayer_ruc = fields.Char(string="RUC Buenos Contribuyentes")
    good_taxpayer_business_name = fields.Char(string="Razón Social Buenos Contribuyentes")
    good_taxpayer_start_date = fields.Date(string="Buen contribuyente - A partir del")
    good_taxpayer_resolution = fields.Char(string="Resolución Buenos Contribuyentes")
    # datos Agente de Retención
    retention_agent_success = fields.Boolean(string="Consulta Agente Retención Exitosa")
    retention_agent_ruc = fields.Char(string="RUC Agente Retención")
    retention_agent_business_name = fields.Char(string="Razón Social Agente Retención")
    retention_agent_start_date = fields.Date(string="Agente Retención - A partir del")
    retention_agent_resolution = fields.Char(string="Resolución Agente Retención")
    # datos Agente de Percepción
    perception_agent_success = fields.Boolean(string="Consulta Agente Percepción Exitosa")
    perception_agent_ruc = fields.Char(string="RUC Agente Percepción")
    perception_agent_business_name = fields.Char(string="Razón Social Agente Percepción")
    perception_agent_start_date = fields.Date(string="Agente Percepción - A partir del")
    perception_agent_resolution = fields.Char(string="Resolución Agente Percepción")
    # datos Entidades Exceptuadas de la Percepción del IGV
    exempted_perception_success = fields.Boolean(string="Consulta Exceptuadas Percepción Exitosa")
    exempted_perception_ruc = fields.Char(string="RUC Entidad Exceptuada")
    exempted_perception_business_name = fields.Char(string="Razón Social Entidad Exceptuada")
    exempted_perception_type = fields.Char(string="Tipo de Entidad")

    @api.model
    def default_get(self, fields_list):
        res = super(ResPartner, self).default_get(fields_list)
        try:
            data = str(res.get('name'))
            if len(data) == 11 and data.isdigit():
                res.update({
                    'name': False,
                    'l10n_latam_identification_type_id': self.env.ref('l10n_pe.it_RUC').id,
                    'vat': data
                })
            elif len(data) == 8 and data.isdigit():
                res.update({
                    'name': False,
                    'l10n_latam_identification_type_id': self.env.ref('l10n_pe.it_DNI').id,
                    'vat': data
                })
        except:
            pass
        return res

    def _parse_date(self, date_string, format_string='%Y-%m-%d'):
        """Función auxiliar para parsear fechas de las APIs"""
        if not date_string:
            return None
        try:
            return datetime.strptime(date_string, format_string).date()
        except (ValueError, TypeError) as e:
            _logger.warning("No se pudo parsear la fecha '%s' con formato '%s': %s",
                          date_string, format_string, str(e))
            return None

    def _parse_datetime(self, datetime_string, format_string='%Y-%m-%d %H:%M:%S'):
        """Función auxiliar para parsear datetime de las APIs"""
        if not datetime_string:
            return None
        try:
            return datetime.strptime(datetime_string, format_string)
        except (ValueError, TypeError) as e:
            _logger.warning("No se pudo parsear el datetime '%s' con formato '%s': %s",
                          datetime_string, format_string, str(e))
            return None

    def _log_city_candidates(self, city_records, province_name, state_name):
        if not city_records:
            _logger.warning(
                "No se encontraron candidatos res.city para provincia='%s' departamento='%s'",
                province_name, state_name,
            )
            return
        details = []
        for city in city_records:
            details.append(
                "id=%s name=%s state=%s zipcode=%s" % (
                    city.id,
                    city.name,
                    city.state_id.name if city.state_id else '',
                    getattr(city, 'zipcode', False) or '',
                )
            )
        _logger.warning(
            "Candidatos res.city para provincia='%s' departamento='%s': %s",
            province_name, state_name, " | ".join(details),
        )

    def _select_preferred_pe_city(self, province_name, state_record=False, country_record=False):
        province_name = (province_name or '').strip()
        if not province_name:
            return self.env['res.city']

        domain = [('name', '=ilike', province_name)]
        if country_record:
            domain.append(('country_id', '=', country_record.id))
        if state_record:
            domain.append(('state_id', '=', state_record.id))

        candidates = self.env['res.city'].search(domain)
        self._log_city_candidates(candidates, province_name, state_record.name if state_record else '')

        if not candidates:
            return self.env['res.city']

        normalized_province = self.normalizar_texto(province_name).strip().lower()
        exact_candidates = candidates.filtered(
            lambda c: self.normalizar_texto(c.name or '').strip().lower() == normalized_province
        )
        candidates = exact_candidates or candidates

        # Caso especial: en Lima priorizar la provincia nativa con código 1501,
        # porque en la base existen duplicados creados manualmente.
        if state_record and state_record.country_id.code == 'PE':
            normalized_state = self.normalizar_texto(state_record.name or '').strip().lower()
            if normalized_state == 'lima' and normalized_province == 'lima':
                lima_1501 = candidates.filtered(lambda c: (getattr(c, 'zipcode', False) or '') == '1501')
                if lima_1501:
                    selected = lima_1501[:1]
                    _logger.warning(
                        "Usando res.city preferido para Lima: id=%s name=%s zipcode=%s",
                        selected.id, selected.name, getattr(selected, 'zipcode', False) or '',
                    )
                    return selected

        candidates_with_zip = candidates.filtered(lambda c: bool(getattr(c, 'zipcode', False)))
        selected = (candidates_with_zip[:1] or candidates[:1])
        _logger.warning(
            "Usando res.city seleccionado: id=%s name=%s state=%s zipcode=%s",
            selected.id, selected.name, selected.state_id.name if selected.state_id else '',
            getattr(selected, 'zipcode', False) or '',
        )
        return selected

    def _haydato_check_access(self):
        self.ensure_one()
        if not self.env.user.has_group('base.group_user'):
            raise AccessError(_('Solo usuarios internos pueden realizar consultas de Haydato.'))
        self.check_access_rights('write')
        self.check_access_rule('write')

    def _haydato_number(self, expected_type):
        self._haydato_check_access()
        if self.l10n_latam_identification_type_id.l10n_pe_vat_code != expected_type:
            raise UserError(_('Selecciona el tipo de documento peruano correspondiente.'))
        return (self.vat or '').strip()

    @staticmethod
    def _haydato_key():
        return os.getenv('HAYDATO_API_KEY', '').strip()

    def update_document(self):
        for partner in self:
            code = partner.l10n_latam_identification_type_id.l10n_pe_vat_code
            if code == '1':
                partner.ConsultarDNI(partner.vat, raise_on_error=True)
            elif code == '6':
                partner.ConsultarRUC(partner.vat)
            else:
                raise UserError(_('Selecciona DNI o RUC para consultar Haydato.'))

    def _onchange_city_id(self):
        result = super(ResPartner, self)._onchange_city_id()
        for partner in self:
            if partner.l10n_pe_district and partner.l10n_pe_district.city_id != partner.city_id:
                partner.l10n_pe_district = False
                partner.l10n_pe_postal_code_id = False
                if partner.country_id.code == 'PE':
                    partner.zip = False
        return result

    @api.onchange('state_id')
    def _onchange_state_id_clear_pe_location(self):
        for partner in self:
            partner.city_id = False
            partner.l10n_pe_district = False
            partner.l10n_pe_postal_code_id = False
            if partner.country_id.code == 'PE':
                partner.zip = False

    @api.onchange('company_type')
    def _onchange_company_type(self):
        if not self.vat:
            if self.company_type == 'person':
                self.l10n_latam_identification_type_id = self.env.ref('l10n_pe.it_DNI')
            else:
                self.l10n_latam_identification_type_id = self.env.ref('l10n_pe.it_RUC')

    @api.onchange('l10n_latam_identification_type_id')
    def _onchange_identification_type_clear_vat(self):
        """Avoid cross-validation popups when switching document type with old value still in vat."""
        if not self.vat or not self._origin:
            return
        old_type = self._origin.l10n_latam_identification_type_id.l10n_pe_vat_code
        new_type = self.l10n_latam_identification_type_id.l10n_pe_vat_code
        if old_type == new_type:
            return

        # If user switches between DNI <-> RUC, clear current number to avoid false validations.
        if {old_type, new_type} == {'1', '6'}:
            self.vat = False
            return {
                'warning': {
                    'title': _('Cambio de tipo de documento'),
                    'message': _(
                        'Se limpió el número de documento para evitar validaciones cruzadas.\n'
                        'Ingrese el nuevo número según el tipo seleccionado.'
                    ),
                }
            }

    @api.onchange('vat','l10n_latam_identification_type_id')
    def _vat_change(self):
        vat = self.vat
        vat_type = self.l10n_latam_identification_type_id.l10n_pe_vat_code

        if vat and not self.name:
            self.name = vat

        # Safety net: if user just switched DNI <-> RUC and vat still has previous value,
        # clear it before any validation to avoid cross-type blocking popups.
        if self._origin and vat:
            old_type = self._origin.l10n_latam_identification_type_id.l10n_pe_vat_code
            if {old_type, vat_type} == {'1', '6'} and vat == self._origin.vat:
                self.vat = False
                return
        if vat and vat_type:
            if vat_type == '1':
                # Si el usuario cambia de RUC -> DNI y aún está el RUC en pantalla,
                # no bloquear: limpiar el campo para que ingrese el DNI.
                if (
                    vat.isdigit()
                    and len(vat) == 11
                    and vat.startswith(('10', '15', '16', '17', '20'))
                    and self._origin
                    and self._origin.vat == vat
                ):
                    self.vat = False
                    return {
                        'warning': {
                            'title': _('Cambio de tipo de documento'),
                            'message': _(
                                'El número anterior corresponde a un RUC y se limpió automáticamente. '
                                'Ahora ingrese un DNI de 8 dígitos.'
                            ),
                        }
                    }
                self.company_type = 'person'
                if not vat.isdigit():
                    raise UserError(_('El DNI "%s" es inválido. Solo debe contener números.') % vat)
                if len(vat) != 8:
                    if vat.startswith('20'):
                        raise UserError(_(
                            'El número ingresado "%s" inicia con "20", por lo que corresponde a un RUC.\n'
                            'Por favor, cambie el tipo de documento a "RUC" para continuar.'
                        ) % vat)
                    if len(vat) > 8:
                        raise UserError(_(
                            'El DNI "%s" es inválido: tiene más de 8 dígitos.\n'
                            'Por favor, ingrese un DNI válido de 8 dígitos.'
                        ) % vat)
                    raise UserError(_('El DNI "%s" es inválido. Debe tener exactamente 8 dígitos.') % vat)
            elif vat_type=="6":
                # Only perform RUC validation if the document type name explicitly contains 'RUC'
                # AND does NOT contain 'EXTRANJERA' (to handle cases where both might appear or wrong selection)
                doc_name = (self.l10n_latam_identification_type_id.name or '').upper()

                # Check for RUC validation
                if 'RUC' in doc_name and 'EXTRANJERA' not in doc_name:
                    if len(vat) == 9:
                        # Auto-switch to Carnet de Extranjeria if 9 digits
                        ce_type = self.env['l10n_latam.identification.type'].search([('l10n_pe_vat_code', '=', '4')], limit=1)
                        if ce_type:
                            self.l10n_latam_identification_type_id = ce_type.id
                            self.company_type = 'person'
                            return

                    self.company_type = 'company'
                    self.ValidarRUC(vat)
                else:
                    # Document type has code '6' but is ID Extranjera or other
                    # Do NOT change company_type here to avoid triggering _onchange_company_type behaviors
                    pass
            elif vat_type == '4':
                # Carnet de Extranjería (Code 4)
                self.company_type = 'person'
                # No RUC validation needed for Foreign ID
                pass

    haydato_documento_consultado = fields.Char(string='Documento consultado en Haydato', readonly=True, copy=False)
    haydato_padrones_ruc = fields.Char(string='RUC de los padrones consultados', readonly=True, copy=False)

    def _haydato_ruc_values(self, data):
        country = self.env.ref('base.pe')
        values = {'name': data['razon_social'].strip(), 'company_type': 'company',
                  'country_id': country.id, 'is_validated': True}
        field_mapping = {
            'street': ('direccion_simple', 'direccion', 'domicilio'),
            'type_person': ('tipo_contribuyente',),
        }
        for field, keys in field_mapping.items():
            value = next((value for key in keys if (value := text_value(data, key)) and value != '-'), False)
            if value:
                values[field] = value

        estado = (text_value(data, 'estado') or '').upper()
        condicion = (text_value(data, 'condicion') or '').upper()
        if estado:
            values['state'] = estado if estado in dict(self._fields['state'].selection) else 'DRAFT'
        if condicion:
            values['condition'] = condicion if condicion in dict(self._fields['condition'].selection) else False
            values['ruc_address_condition'] = condicion

        district_model = self.env['l10n_pe.res.city.district']
        ubigeo = text_value(data, 'ubigeo')
        district = district_model.search([('code', '=', ubigeo)], limit=1) if ubigeo else district_model
        if district:
            city = district.city_id
            state = city.state_id
        else:
            departamento = text_value(data, 'departamento')
            provincia = text_value(data, 'provincia')
            distrito = text_value(data, 'distrito')
            state = self.env['res.country.state'].search([
                ('country_id', '=', country.id), ('name', '=ilike', departamento),
            ], limit=1) if departamento else self.env['res.country.state']
            city = self._select_preferred_pe_city(provincia, state, country) if state and provincia else self.env['res.city']
            if city and distrito:
                district = district_model.search([('city_id', '=', city.id), ('name', '=ilike', distrito)], limit=1)

        if state:
            values['state_id'] = state.id
        if city:
            values.update({'city_id': city.id, 'city': district.name or city.name})
        if district and district != self.l10n_pe_district:
            values['l10n_pe_district'] = district.id
        elif not district and self.l10n_pe_district and (
            (city and self.l10n_pe_district.city_id != city)
            or (state and self.l10n_pe_district.city_id.state_id != state)
        ):
            values.update({'l10n_pe_district': False, 'l10n_pe_postal_code_id': False, 'zip': False})
        return values

    def _haydato_padron_values(self, prefix, data):
        values = {
            f'{prefix}_success': bool(data),
            f'{prefix}_ruc': text_value(data, 'ruc'),
            f'{prefix}_business_name': text_value(data, 'nombre_o_razon_social') or text_value(data, 'razon_social'),
        }
        if prefix == 'exempted_perception':
            values['exempted_perception_type'] = text_value(data, 'tipo')
        else:
            values[f'{prefix}_resolution'] = text_value(data, 'resolucion')
            start = text_value(data, 'a_partir_del')
            values[f'{prefix}_start_date'] = self._parse_date(start) if start else False
        for field in {
            'good_taxpayer': ('good_taxpayer',),
            'retention_agent': ('withholding_agent', 'is_retention_agent'),
            'perception_agent': ('perception_agent',),
            'exempted_perception': (),
        }[prefix]:
            values[field] = bool(data)
        return values

    def action_haydato_padrones(self):
        ruc = self._haydato_number('6')
        cases = (
            ('buen-contribuyente', 'good_taxpayer', _('Buenos contribuyentes')),
            ('agente-retencion', 'retention_agent', _('Agentes de retención')),
            ('agente-percepcion', 'perception_agent', _('Agentes de percepción')),
            ('entidades-exceptuadas-percepcion', 'exempted_perception', _('Entidades exceptuadas de percepción')),
        )
        api_key = self._haydato_key()
        if not api_key or len(ruc) != 11 or not ruc.isascii() or not ruc.isdigit():
            raise UserError(_('Ingresa un RUC válido y configura HAYDATO_API_KEY en el servidor.'))
        data = {}
        not_confirmed = []
        successful = False
        for kind, prefix, label in cases:
            try:
                result = lookup_padron(ruc, kind, api_key)
            except HaydatoError:
                not_confirmed.append(label)
                if self.haydato_padrones_ruc != ruc:
                    data.update(self._haydato_padron_values(prefix, {}))
            else:
                successful = True
                data.update(self._haydato_padron_values(prefix, result))
        if not successful:
            raise UserError(_('Haydato no pudo confirmar los padrones. Se conservaron los datos del contacto.'))
        self.write(dict(data, show_tabs=True, haydato_padrones_ruc=ruc))
        if not_confirmed:
            return {'type': 'ir.actions.client', 'tag': 'display_notification', 'params': {
                'title': _('Consulta parcial de padrones'),
                'message': _('Sin confirmación: %s') % ', '.join(not_confirmed),
                'type': 'warning',
                'sticky': True,
                'next': {'type': 'ir.actions.client', 'tag': 'reload'},
            }}
        return {'type': 'ir.actions.client', 'tag': 'reload'}

    def CheckRetentionAgent(self, vat):
        ruc = self._haydato_number('6')
        if (vat or '').strip() != ruc:
            raise UserError(_('El RUC solicitado no corresponde al contacto.'))
        try:
            return bool(lookup_padron(ruc, 'agente-retencion', self._haydato_key()))
        except HaydatoError as error:
            raise UserError(str(error)) from None

    def ConsultarRUC(self, numeroRUC):
        ruc = self._haydato_number('6')
        if (numeroRUC or '').strip() != ruc:
            raise UserError(_('El RUC solicitado no corresponde al contacto.'))
        try:
            data = lookup_ruc(ruc, self._haydato_key())
        except HaydatoError as error:
            raise UserError(str(error)) from None
        values = self._haydato_ruc_values(data)
        values['haydato_documento_consultado'] = ruc
        self.write(values)
        return data

    def ConsultarDNI(self, vat, raise_on_error=False):
        dni = self._haydato_number('1')
        if (vat or '').strip() != dni:
            raise UserError(_('El DNI solicitado no corresponde al contacto.'))
        try:
            data = lookup_dni(dni, self._haydato_key())
        except HaydatoError as error:
            if raise_on_error:
                raise UserError(str(error)) from None
            return {'error': True, 'message': str(error)}
        name = data['nombre_completo'].strip()
        self.write({
            'name': name, 'full_name': name, 'company_type': 'person',
            'is_validated': True, 'haydato_documento_consultado': dni,
        })
        return data

    @api.onchange('parent_id')
    def _onchange_parent_id_address(self):
        if self.parent_id:
            self.city_id = self.parent_id.city_id.id
            self.l10n_pe_district = self.parent_id.l10n_pe_district.id

    def ValidarRUC(self, numeroRUC):
        tipoRespuesta = 2
        mensajeRespuesta = ""
        nValor = len(numeroRUC)
        doc_type = self.l10n_latam_identification_type_id
        doc_type_name = (doc_type.name or '').upper()

        # Solo validar RUC si el tipo de identificación es RUC
        # o si tiene 11 caracteres (procedemos a validar si es un RUC correcto)
        if 'RUC' not in doc_type_name and nValor != 11:
            return 1, ""

        if(nValor == 11):
            if numeroRUC.isdigit():
                tipoRespuesta = 1
            else:
                mensajeRespuesta = _("El número de RUC '%s' solo debe tener caracteres numéricos.") % (numeroRUC)
        else:
            if nValor == 8:
                mensajeRespuesta = _(
                    'El número "%s" tiene 8 dígitos, parece un DNI.\n'
                    'Si corresponde, cambie el tipo de documento a "DNI".'
                ) % numeroRUC
            elif nValor == 9:
                mensajeRespuesta = _(
                    'El número de RUC "%s" tiene 9 dígitos y es inválido para RUC.\n'
                    'Si es un Carnet de Extranjería, cambie el tipo de documento a "Carnet de Extranjería".'
                ) % numeroRUC
            else:
                mensajeRespuesta = _("El número de RUC '%s' tiene %d caracteres y debe tener 11.") % (numeroRUC, nValor)
        if(tipoRespuesta > 1):
            raise UserError(mensajeRespuesta)
        return tipoRespuesta, mensajeRespuesta

    @staticmethod
    def normalizar_texto(texto):
        return unicodedata.normalize('NFD', texto).encode('ascii', 'ignore').decode('utf-8')
