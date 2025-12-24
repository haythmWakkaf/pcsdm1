from odoo import models, fields, api

class SampleVisits(models.Model):
    _name = 'pcsdm.visit'
    _description = 'Represantative visits to leads'

    lead_id = fields.Many2one(
        'res.partner',
        string='Lead',
        required=True
    )
    visit_date = fields.Date(
        string='Visit Date',
        default=fields.Date.today(),
        required=True
    )
    internal_notes = fields.Text(string='Notes')
    delivered_samples_ids = fields.One2many(
        'pcsdm.delivery',
        'visit_id',
        string='Delivered Samples'
    )

    # Fields copied from lead model to preserve visit consistency against lead data change, also good for KPI performance
    representative_id = fields.Many2one(
        'res.users',
        string='Representative',
    )

    lead_type = fields.Selection([
        ('pharmacy', 'Pharmacy'),
        ('doctor_md', 'Doctor MD'),
        ('hospital', 'Hospital')
    ], string='Lead Type')

    country_id = fields.Many2one(
        'res.country', string='Country'
    )
    state_id = fields.Many2one(
        'res.country.state', string='State'
    )
    city_id = fields.Many2one(
        'res.country.state.city', string='City'
    )
    region_id = fields.Many2one(
        'res.country.state.city.region', string='Region'
    )

    @api.onchange('lead_id')
    def _onchange_lead(self):
        if self.lead_id:
        #   self.lead_type = self.lead_id.lead_type
          self.representative_id = self.lead_id.user_id
          self.region_id = self.lead_id.region_id
          self.city_id = self.lead_id.city_id
          self.state_id = self.lead_id.state_id
          self.country_id = self.lead_id.country_id
        else:
        #   self.lead_type = False
          self.representative_id = False
          self.region_id = False
          self.city_id = False
          self.state_id = False
          self.country_id = False

    @api.model
    def create(self, vals):
        lead = self.env['res.partner'].browse(vals.get('lead_id'))
        if lead:
            vals.setdefault('representative_id', lead.user_id.id)
            vals.setdefault('lead_type', lead.lead_type)
            vals.setdefault('region_id', lead.region_id.id)
            vals.setdefault('city_id', lead.city_id.id)
            vals.setdefault('state_id', lead.state_id.id)
            vals.setdefault('country_id', lead.country_id.id)
        return super().create(vals)

    def write(self, vals):
        if 'lead_id' in vals:
            lead = self.env['res.partner'].browse(vals['lead_id'])
            if lead:
                vals.setdefault('representative_id', lead.user_id.id)
                vals.setdefault('lead_type', lead.lead_type)
                vals.setdefault('region_id', lead.region_id.id)
                vals.setdefault('city_id', lead.city_id.id)
                vals.setdefault('state_id', lead.state_id.id)
                vals.setdefault('country_id', lead.country_id.id)
        return super().write(vals)

    def action_save_and_new_similar(self):
        self.ensure_one()
        delivered_lines = [(0, 0, {
            'product_id': line.product_id.id,
            'quantity': line.quantity,
        }) for line in self.delivered_samples_ids]

        return {
            'type': 'ir.actions.act_window',
            'res_model': 'pcsdm.visit',
            'view_mode': 'form',
            'target': 'current',
            'context': {
                'default_lead_type': self.lead_type,
                'default_visit_date': self.visit_date,
                'default_delivered_samples_ids': delivered_lines,
            },
        }
    def action_save_and_new(self):
        self.ensure_one()
        return {
            'type': 'ir.actions.act_window',
            'res_model': 'pcsdm.visit',
            'view_mode': 'form',
            'target': 'current',
            'context': {
                'default_lead_type': self.lead_type,
                'default_visit_date': self.visit_date,
            },
        }
