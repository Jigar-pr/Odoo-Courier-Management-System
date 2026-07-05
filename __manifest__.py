{
    "name": "Courier Management System",
    "version": "18.0",
    "category": "Courier Management",
    "summary": "Manage courier services and deliveries",
    "depends": ["base", "stock", 'sale', 'account', 'contacts', 'base_address_extended', 'mail'],
    "demo": [
        'demo/mode_demo.xml'
    ],
    "data": [
        'security/security.xml',
        "security/ir.model.access.csv",

        'reports/shipping_mode_report_views.xml',
        'reports/shipping_route_report_views.xml',
        'reports/customer_complaint_status_report_views.xml',
        'reports/customer_complaint_type_report_views.xml',
        'reports/agent_report_views.xml',

        'data/cms_sequences.xml',

        'wizard/assign_delivery_partner_views.xml',
        'wizard/customer_information_views.xml',

        "views/shipping_mode_views.xml",
        "views/shipping_route_views.xml",
        "views/delivery_agent_views.xml",
        "views/courier_booking_views.xml",
        "views/courier_tracking_views.xml",
        "views/customer_complaint_views.xml",
        'views/courier_reports.xml',
        
        "views/cms_menus.xml",
    ],
    "installable": True,
    "application": True,
    "auto_install": False,
    "license": "LGPL-3",
}
