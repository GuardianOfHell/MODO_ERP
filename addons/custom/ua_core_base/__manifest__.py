{
    "name": "UA ERP Core Base",
    "summary": "Shared Ukrainian company, partner, role, and navigation foundation",
    "version": "18.0.1.0.0",
    "category": "Ukrainian ERP/Base",
    "author": "MODO ERP Contributors",
    "website": "https://example.invalid/modo-erp",
    "license": "LGPL-3",
    "depends": ["base", "contacts", "mail"],
    "data": [
        "security/security.xml",
        "security/ir.model.access.csv",
        "data/res_currency_data.xml",
        "data/res_lang_data.xml",
        "views/res_company_views.xml",
        "views/res_partner_views.xml",
        "views/menu_views.xml",
    ],
    "demo": ["demo/demo_partners.xml"],
    "installable": True,
    "application": True,
    "auto_install": False,
}

