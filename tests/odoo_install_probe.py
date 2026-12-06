"""Run with odoo-bin shell against a disposable database using HAYDATO_API_KEY."""

module = env["ir.module.module"].search([("name", "=", "haydato_ruc")], limit=1)
assert module.state == "installed", "El módulo Haydato RUC debe estar instalado"
partner = env["res.partner"].create({
    "name": "Contacto de prueba Haydato",
    "is_company": True,
    "vat": "20131312955",
})
partner.action_haydato_lookup_ruc()
assert "SUPERINTENDENCIA" in partner.haydato_razon_social.upper(), "Razón social no verificada"
assert partner.haydato_estado == "ACTIVO"
assert partner.haydato_condicion == "HABIDO"
assert partner.name == "Contacto de prueba Haydato"
env.cr.rollback()
print("Odoo 18: módulo instalado; consulta SUNAT, campos fiscales y nombre del contacto verificados.")
