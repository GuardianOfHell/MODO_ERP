{
    "name": "UA ERP Documents",
    "summary": "Independent primary document registry and approval workflow",
    "version": "18.0.1.0.0",
    "category": "Ukrainian ERP/Documents",
    "author": "MODO ERP Contributors",
    "website": "https://example.invalid/modo-erp",
    "license": "LGPL-3",
    "depends": ["ua_core_base", "mail"],
    "data": [
        "security/security.xml",
        "security/ir.model.access.csv",
        "data/sequence_data.xml",
        "data/document_category_data.xml",
        "views/ua_document_category_views.xml",
        "views/ua_document_views.xml",
        "views/menu_views.xml",
    ],
    "demo": ["demo/demo_documents.xml"],
    "installable": True,
    "application": True,
    "auto_install": False,
}

