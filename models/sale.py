# -*- coding: utf-8 -*-
from odoo import api, fields, models         # type: ignore
from odoo.exceptions import ValidationError  # type: ignore



class SaleOrder2(models.Model):
    _inherit = "sale.order"

    #TODO : Il n'existe pas de solution propre pour ajouter des options et en même temps changer l'ordre de celles-ci
    # Cela fait un warning lors de la mise à jour du module, mais cela fonctionne tout de mmême
    state = fields.Selection(
        selection=[
            ('devis_technique'         , 'Devis technique'),
            ('devis_technique_finalise', 'Devis technique finalisé'),
            ('devis_a_finaliser'       , 'Devis à finaliser'),
            # Les états standards d’Odoo ensuite
            ('draft' , 'Devis finalisé'),
            ('sent'  , 'Devis envoyé'),
            ('sale'  , 'Commande'),
            ('cancel', 'Annulé'),
        ],
        default='devis_technique',
    )
    is_numero_dossier     = fields.Char('N°dossier', copy=False)
    is_devis_technique_id = fields.Many2one('sale.order', 'Devis technique', readonly=True, copy=False)


    @api.model_create_multi
    def create(self, vals_list):
        context = self._context
        default_state = context.get('default_state')
        for vals in vals_list:
            if default_state not in ['devis_a_finaliser','draft']:
                vals['name'] = self.env['ir.sequence'].next_by_code('devis.technique')
        res=super().create(vals_list)
        return res


    def write(self,vals):
        for obj in self:
            if obj.state=='devis_technique_finalise':
               raise ValidationError("Il n'est pas possible de modifier un devis technique finalisé")
        res=super().write(vals)
        return res


    def vers_devis_technique_finalise(self):
        for obj in self:
            obj.state='devis_technique_finalise'
            copy = obj.with_context(default_state='devis_a_finaliser').copy()
            copy.is_devis_technique_id = obj.id
            copy.is_numero_dossier     = obj.is_numero_dossier

   
    def vers_devis_finalise(self):
        for obj in self:
            obj.state='draft'


class SaleOrderLine(models.Model):
    _inherit = "sale.order.line"

    @api.depends('product_id', 'linked_line_id', 'linked_line_ids')
    def _compute_name(self):
        for line in self:
            if line.product_id:
                if line.product_id.is_description_devis:
                    name=line.product_id.is_description_devis
                else:
                    name=line.product_id.name
                line.name = name
                    

