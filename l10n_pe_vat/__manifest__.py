{
    'name': 'Haydato Localización Perú',
    'summary': 'RUC, DNI, padrones y autocompletado fiscal peruano con Haydato.',
    'description': '''
Consulta información de identificación tributaria peruana y permite actualizar
datos de contactos mediante la API de Haydato.
    ''',
    'author': 'AM CODE DESARROLLOS DIGITALES E.I.R.L.',
    'website': 'https://haydato.com/',
    'category': 'Localization/Peruvian',
    'version': '19.0.2.0.0',
    'license': 'LGPL-3',
    'depends': [
        'contacts',
        'l10n_latam_base',
        'l10n_pe',
    ],
    'data': [
        'security/ir.model.access.csv',
        'data/res.partner.pe.postal.code.csv',
        'views/res_country_state_menu.xml',
        'views/res_partner_view.xml',
    ],
    'installable': True,
    'application': False,
    'auto_install': False,
}
