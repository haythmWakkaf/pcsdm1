from odoo import models, fields, api

grades = [
    ('0', 'A+'), ('1', 'A'), ('2', 'B+'), ('3', 'B'),
    ('4', 'C+'), ('5', 'C'), ('6', 'D+'), ('7', 'D')
]
personalities = [
    ('0','Leader'), ('1','Pass the Buck'), ('2','Pushover (Friendly)'),
    ('3','Scientific'), ('4','Demanding')
]
class ResPartner(models.Model):
    _inherit = 'res.partner'
    # _name = 'pcsdm.leads'

    lead_type = fields.Selection([
        ('pharmacy', 'Pharmacy'),
        ('doctor_md', 'Doctor MD'),
        ('hospital', 'Hospital')
    ], string='Lead Type', default='pharmacy', required=False)
    classification = fields.Selection(grades, string='Classification')
    working_hours = fields.Text(string='Working Hours')
    social_media_accounts = fields.Text(string='Social Media Accounts')
    social_media_activity = fields.Selection(grades, string='Social Media Activity')
    personally_used_product_id = fields.Many2one(
        'product.product',
        string='Personally Used Product'
    )

    personally_used_product_ids = fields.Many2many(
        'product.product',
        'partner_product_personal_usage_rel',        # 👈 Name of the relation table
        'partner_id',                # 👈 Current record
        'product_id',                 # 👈 Related partner
        string='Personally Used Products',
    )

    consuming_period = fields.Integer(
        string='Consuming Period (days)',
        default=30
    )
    last_delivery_date = fields.Date(string='Last Delivery Date')
    next_delivery_date = fields.Date(
        string='Next Delivery Date',
        compute='_compute_next_delivery_date',
        store=True
    )
    cosmetic_classification = fields.Selection(grades, string='Cosmetic Classification')
    prescription_importance = fields.Selection(grades, string='Prescription Importace')
    contact_importance = fields.Selection(grades, string='Contact Importace')
    speciality = fields.Char(string='Speciality')
    contact_name = fields.Text(string='Contact Name')
    work_positions = fields.Text(string='Working at')
    # nearby_pharmacies = fields.Many2many(
    #     'res.partner',
    #     string='Nearby Pharmacies',
    #     domain="[('lead_type', '=', 'pharmacy')]"
    # )

    nearby_pharmacies = fields.Many2many(
        'res.partner',
        'partner_nearby_rel',        # 👈 Name of the relation table
        'partner_id',                # 👈 Current record
        'nearby_id',                 # 👈 Related partner
        string='Nearby Pharmacies',
        domain="[('lead_type', '=', 'pharmacy')]"
    )

    nearby_doctors = fields.Many2many(
        'res.partner',
        'partner_nearby_rel',        # 👈 Name of the relation table
        'nearby_id',                # 👈 Current record
        'partner_id',                 # 👈 Related partner
        string='Nearby Doctors',
        domain="[('lead_type', '=', 'doctor_md')]"
    )

    personality_class = fields.Selection(personalities, string='Personality Class')
    birth_date = fields.Date(string='Birth Date')

    city_id = fields.Many2one("res.country.state.city", string='City', ondelete='restrict', domain="[('state_id', '=?', state_id)]")
    region_id = fields.Many2one("res.country.state.city.region", string='Region', required=True, ondelete='restrict', domain="[('city_id', '=?', city_id)]")

    # End of field declaration

    # Change Handlers

    @api.onchange('country_id')
    def _onchange_country_id1(self):
        if not self.country_id or (self.country_id and self.country_id != self.state_id.country_id):
            self.state_id = False
            self.city_id = False
            self.region_id = False

    @api.onchange('state_id')
    def _onchange_state1(self):
        if not self.state_id:
            self.city_id = False
            self.region_id = False
        else:
            if self.state_id != self.city_id.state_id:
                self.city_id = False
                self.region_id = False
            if self.country_id != self.state_id.country_id:
                self.country_id = self.state_id.country_id

    @api.onchange('city_id')
    def _onchange_city(self):
        if not self.city_id:
            self.region_id = False
        else:
            if self.city_id != self.region_id.city_id:
                self.region_id = False
            if self.state_id != self.city_id.state_id:
                self.state_id = self.city_id.state_id
            if self.country_id != self.city_id.country_id:
                self.country_id = self.city_id.country_id

    @api.onchange('region_id')
    def _onchange_region(self):
        if self.region_id:
            if self.city_id != self.region_id.city_id:
                self.city_id = self.region_id.city_id
            if self.state_id != self.region_id.state_id:
                self.state_id = self.region_id.state_id
            if self.country_id != self.region_id.country_id:
                self.country_id = self.region_id.country_id

    # End of Chage Handlers

    @api.depends('last_delivery_date', 'consuming_period')
    def _compute_next_delivery_date(self):
        for partner in self:
            if partner.last_delivery_date and partner.consuming_period:
                partner.next_delivery_date = fields.Date.add(
                    partner.last_delivery_date, 
                    days=partner.consuming_period
                )
            else:
                partner.next_delivery_date = False

    @api.onchange('lead_type')
    def _onchange_lead_type(self):
        if self.lead_type == 'doctor_md':
            self.is_company = False
        else:
            self.is_company = True

    @api.onchange('country_id')
    def _onchange_country_id(self):
        settings = self.env['res.config.settings'].get_values()
        if settings.get('fixed_country'):
            self.country_id = settings.get('default_country')
        if settings.get('fixed_state'):
            self.state_id = settings.get('default_state')