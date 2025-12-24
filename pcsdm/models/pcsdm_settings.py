from odoo import models, fields, api

class ResConfigSettings(models.TransientModel):
    _inherit = 'res.config.settings'
    _description = 'Sample Distribution Settings'

    default_country = fields.Many2one(
      'res.country',
      string='Default Country',
      default_model='res.company',
              # default=lambda self: self.env.ref('base.sy').id
    )

    fixed_country = fields.Boolean(
        string='Fixed Country',
        default_model='res.company',
        default=True
    )
    default_state = fields.Many2one(
      'res.country.state', 
      string='Default State',
      default_model='res.company',
      domain="[('country_id', '=', default_country)]",
      # default=lambda self: self.env.ref('base.state_sy_di', raise_if_not_found=False) and self.env.ref('base.state_sy_di').id
    )
    fixed_state = fields.Boolean(
      string='Fixed State',
      default_model='res.company',
      default=True
    )