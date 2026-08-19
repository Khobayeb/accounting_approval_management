# -*- coding: utf-8 -*-

from odoo import models, fields, api, _
from odoo.exceptions import ValidationError, UserError


class AccountMoveInherit(models.Model):
    _inherit = 'account.move'
    _description = 'Account move state update'

    show_submitapproval_button = fields.Boolean(compute="_permission_for_show_submitapprove_button")

    show_approve_button = fields.Boolean(compute="_permission_for_show_approve_button")
    # state = fields.Selection(selection=[
    #     ('draft', 'Draft'),
    #     ('waiting_for_approval', 'Waiting For Approval'),
    #     ('posted', 'Posted'),
    #     ('cancel', 'Cancelled')
    # ], string='Status', required=True, readonly=True, copy=False, tracking=True,
    #     default='draft')
    state = fields.Selection(selection_add=[
            ('waiting_for_approval', 'Waiting For Approval'),
            ('lc_attach', 'Attach LC'),
            ('proceed', 'Proceed')
        ],ondelete={'waiting_for_approval': 'set default','lc_attach': 'set default','proceed': 'set default'}, string='Status', required=True, readonly=True, copy=False, tracking=True,
        default='draft')

    state_with_approval = fields.Selection(related='state')
    state_without_approval = fields.Selection(related='state')
    @api.depends('company_id')
    def _permission_for_show_submitapprove_button(self):
        if (isinstance(self.display_name,str) and 'Bill' in self.display_name) or self.env.company.id == 2 or self.env.company.id == 5 or self.invoice_filter_type_domain == 'purchase' or self.move_type=='entry':
            get_company = self.env['invoice.approval'].search(
                [('company_id', '=', self.env.user.company_id.id), ('approve_invoice', '=', True)])
            if get_company:
                self.show_submitapproval_button = True
            else:
                self.show_submitapproval_button = False
        else:
            self.show_submitapproval_button = False
        # if len(self.ids)>0:
        # get_company = self.env['invoice.approval'].search([('company_id', '=', self.env.user.company_id.id)])
        # if get_company:
        #     if get_company.approve_invoice:
        #         self.show_submitapproval_button = True
        #     else:
        #         self.show_submitapproval_button = False
        # else:
        #     self.show_submitapproval_button = False
    @api.depends('company_id')
    def _permission_for_show_approve_button(self):
        self.show_approve_button = False
        if self.invoice_filter_type_domain == 'purchase' or self.env.company.id == 2 or self.env.company.id == 5 or self.move_type=='entry':
            if len(self.ids) > 0:
                self.show_approve_button = False
                get_company = self.env['invoice.approval'].search([('company_id', '=', self.company_id.id)])
                if get_company:
                    have_branch_id = get_company.filtered(
                        lambda x: x.branch_id_int == self.env['all.branch.invoice'].search(
                            [('branch_id', '=', self.branch_id.id)]).id)
                    have_not_branch_id = get_company.filtered(lambda x: x.branch_id_int == 0)

                    if have_branch_id and have_branch_id.approve_invoice:
                        if self.env.user.id in have_branch_id.invoice_approver_ids.ids:
                            if get_company[0].company_id.id == 1:
                                if self.env.user.has_group('base.group_system'):
                                    self.show_approve_button = True
                                else:
                                    if self.create_uid.id == self.env.user.id:
                                        self.show_approve_button = False
                                    else:
                                        self.show_approve_button = True
                            else:
                                self.show_approve_button = True

                    if have_not_branch_id and have_not_branch_id.approve_invoice:
                        if self.env.user.id in have_not_branch_id.invoice_approver_ids.ids:
                            if get_company[0].company_id.id == 1:
                                if self.env.user.has_group('base.group_system'):
                                    self.show_approve_button = True
                                else:
                                    if self.create_uid.id == self.env.user.id:
                                        self.show_approve_button = False
                                    else:
                                        self.show_approve_button = True
                            else:
                                self.show_approve_button = True
        # if len(self.ids)>0:
        #     get_company = self.env['invoice.approval'].search([('company_id', '=', self.company_id.id)])
        #     if get_company:
        #         # for rec in get_company:
        #         if get_company.approve_invoice:
        #             if self.env.user.id in get_company.invoice_approver_ids.ids:
        #                 if get_company.company_id.id==3:
        #                     if self.env.user.has_group('base.group_system'):
        #                         self.show_approve_button = True
        #                     else:
        #                         if self.create_uid.id == self.env.user.id:
        #                             self.show_approve_button = False
        #                         else:
        #                             self.show_approve_button = True
        #                 else:
        #                     self.show_approve_button = True
        #             else:
        #                 self.show_approve_button = False
        #         else:
        #             self.show_approve_button = False
        #     else:
        #         self.show_approve_button = False
        # else:
        #     self.show_approve_button = False

    # @api.depends('company_id')
    # def _permission_for_show_approve_button(self):
    #     get_company = self.env['invoice.approval'].search([('company_id', '=', self.env.user.company_id.id)])
    #     if get_company:
    #         if get_company.approve_invoice:
    #             if self.env.user.id in get_company.invoice_approver_ids.ids:
    #                 self.show_approve_button = True
    #             else:
    #                 self.show_approve_button = False
    #         else:
    #             self.show_approve_button = False
    #     else:
    #         self.show_approve_button = False

    def submit_for_approval(self):
        for rec in self:
            if self.state == 'draft':
                rec.state = 'waiting_for_approval'
            else:
                raise ValidationError('Activity of submit for approval button already done')
        # for move in self:
        #     if move.name == '/' and move.move_type=='entry':
        #         # Get the journal's sequence.
        #         sequence = move._get_sequence()
        #         if not sequence:
        #             raise UserError(_('Please define a sequence on your journal.'))
        #         name_seq = sequence.with_context(ir_sequence_date=move.date).next_by_id()
        #         move.name = name_seq

        # if self.invoice_origin:
        #     deleted_product_list = list()
        #     invoice_product_list = list()
        #     for inv_val in self.invoice_line_ids:
        #         invoice_product_list.append(inv_val.product_id.id)
        #     so_id = self.env['sale.order'].search([('name','=',self.invoice_origin)])
        #     for val in so_id.order_line:
        #         if val.product_id.id not in invoice_product_list:
        #             deleted_product_list.append(val.product_id.id)
        #     if deleted_product_list:
        #         deleted_invoice_product_log = self.env['invoice.product.delete.log']
        #         for del_val in deleted_product_list:
        #             vals = {
        #                 'product_id':del_val,
        #                 'invoice_id':self.id,
        #                 'so_reference':so_id.id,
        #                 'creator': self.env.user.id
        #             }
        #             deleted_invoice_product_log.sudo().create(vals)
        #
        #
        #
        # for rec in self:
        #     # for p in rec.invoice_line_ids:
        #         # print(p.bank_payment)
        #     # print('User', self.env.user)
        #     salesman_default_warehouse = self.env.user.context_default_warehouse_id.id
        #     approved_setting = self.env['invoice.approval'].search([('company_id', '=', self.env.user.company_id.id)])
        #     if approved_setting.approve_invoice:
        #         rec.state = 'waiting_for_approval'
        #         partner_ids = []
        #         display_message = 'An invoice is posted on the "waiting for approval" state. Please approve it.'
        #         for approver in approved_setting.invoice_approver_ids:
        #             # print('Salesman Default warehouse', salesman_default_warehouse)
        #             # print('Approver Default warehouse', approver.context_default_warehouse_id.name)
        #             if approver.context_default_warehouse_id.id == salesman_default_warehouse:
        #                 approver.notify_info(message=display_message)
        #                 partner_ids.append(
        #                     self.env['res.partner'].search([('name', 'ilike', approver.name)], limit=1).id)
        #
        #         # sale_order = self.env['sale.order'].browse(self.env.context.get('active_ids'))
        #         rec.message_post(body=display_message, subtype='mt_note', partner_ids=partner_ids)
        #     else:
        #         rec.state = 'posted'

    def action_post(self):
        print(self)

        if self.state == 'posted' or self.state == 'cancel':
            raise ValidationError('Activity of approval button already done')
        else:

            res = super(AccountMoveInherit, self).action_post()
            self.env['account.move'].browse(self.env.context.get('active_ids'))
            invoice = self.env['account.move'].search([('id', '=', self.id)])
            for order in self:
                order.state = 'posted'
                display_message = '@{} Your sale order is Approved!'.format(order.user_id.name)
                # print(display_message)
                partner_ids = self.env['res.partner'].search([('name', 'ilike', order.user_id.name)], limit=1)
                # partner_ids = self.env['res.partner'].search(['name', '=', order.user_id.name])
                # print(partner_ids)
                order.message_post(body=display_message,  partner_ids=[(partner_ids.id)])
                # order.message_post(body=display_message, subtype='mt_note', moderator_id=order.user_id.id)
                # order.message_post(body=display_message, subtype='mt_comment')
                order.user_id.notify_success(message='Your invoice is Approved!')

                # if invoice.state == 'posted':
                #     raise ValueError('alrady posted')
                # else:
                #     order.state = 'posted'
                #     display_message = '@{} Your sale order is Approved!'.format(order.user_id.name)
                #     # print(display_message)
                #     partner_ids = self.env['res.partner'].search([('name', 'ilike', order.user_id.name)], limit=1)
                #     # partner_ids = self.env['res.partner'].search(['name', '=', order.user_id.name])
                #     # print(partner_ids)
                #     order.message_post(body=display_message, subtype='mt_note', partner_ids=[(partner_ids.id)])
                #     # order.message_post(body=display_message, subtype='mt_note', moderator_id=order.user_id.id)
                #     # order.message_post(body=display_message, subtype='mt_comment')
                #     order.user_id.notify_success(message='Your invoice is Approved!')
            return res

    def cancel_invoice_order(self):
        if  self.state == 'cancel':
            raise ValidationError('Activity of cancel button already done')
        else:
            return super(AccountMoveInherit, self).button_cancel()

