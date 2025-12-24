{
    'name': 'Sample Distribution Management',
    'version': '1.0',
    'company': 'Premium Care',
    'summary': 'Manage sample distribution to healthcare providers',
    'description': """
        Manage and organize leads and visits to pharmacies, doctors, and hospitals 
        with sample delivery tracking and detailed profiling.
    """,
    'author': 'Zainab Mohammed',
    'category': 'Premium Care/Marketing',
    'depends': ['base', 'contacts', 'product'],
    'images': ['static/description/icon.png'],
    'assets': {
        'web.assets_backend': [
            'pcsdm/static/src/css/topbar_icon.css',
            'pcsdm/static/src/scss/visit_form.scss',
        ],
    },
    'data': [
        'security/pcsdm_security.xml',
        'security/ir.model.access.csv',
        # 'views/settings_views.xml',
        # 'views/region_views.xml',
        # 'views/delivery_views.xml',
        # 'views/visits_views.xml',
        'views/pcsdm_lead_form_views.xml',
        'views/pcsdm_lead_list_views.xml',
        'views/pcsdm_visit_views.xml',
        'views/pcsdm_city_views.xml',
        'views/pcsdm_region_views.xml',
        'views/pcsdm_menus.xml',
    ],
    'installable': True,
    'application': True,
    'license': 'LGPL-3',
}