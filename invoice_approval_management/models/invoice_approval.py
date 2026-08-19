from odoo import fields, models, api,_
from odoo.exceptions import ValidationError

class InvoiceApproval(models.Model):
    _name = 'invoice.approval'
    _rec_name = 'name'
    _inherit = ['mail.thread', 'mail.activity.mixin']
    _description = 'Invoice Approval'

    data_fill = fields.Many2one('all.branch.invoice', domain=lambda self: self.insertdb())
    name = fields.Char(default=lambda self: _("New"),)
    approve_invoice = fields.Boolean(string="Approval on Invoice",
                                        help='Enable this field for adding the approvals for the invoice')
    status = fields.Integer()
    company_id = fields.Many2one('res.company', string="Company")
    branch_id = fields.Many2one('all.branch.invoice', domain="[('company_id','=',company_id)]")
    branch_id_int = fields.Integer()
    # invoice_approver_ids = fields.Many2many('res.users', 'invoice_id', string='Invoice Approver',
    #                                            # domain=lambda self: [('groups_id', 'in', self.env.ref('invoice_multi_approval.group_approver').id)],
    #                                            help='In this field you can add the approvers for the Invoice',
    #                                            track_visibility='always' ,domain="[('company_id','=',company_id)]")

    invoice_approver_ids = fields.Many2many('res.users', 'invoice_id', string='Invoice Approver',
                                            # domain=lambda self: [('groups_id', 'in', self.env.ref('invoice_multi_approval.group_approver').id)],
                                            help='In this field you can add the approvers for the Invoice',
                                            track_visibility='always' , domain="[('id','in',users_ids)]")

    users_ids = fields.Many2many('res.users', compute="_get_default_users")

    def insertdb(self):
        get_all_branch = self.env['all.branch.invoice'].search([])
        get_all_branch.unlink()
        # self._cr.execute(query=query)
        self._cr.commit()
        query = """ALTER SEQUENCE all_branch_invoice_id_seq RESTART WITH 1"""
        self._cr.execute(query=query)
        self._cr.commit()

        query = """select id,branch_code,name,company_id from res_branch order by id asc"""
        self._cr.execute(query=query)
        get_res_branch_table = self._cr.fetchall()

        for master in get_res_branch_table:
            vals = {
                'branch_id': master[0],
                'branch_code': master[1],
                'name': master[2],
                'company_id': master[3]
            }
            self.env['all.branch.invoice'].sudo().create(vals)
        for line in self.env['invoice.approval'].search([]):
            line.branch_id = line.branch_id_int if line.branch_id_int > 0 else None

    def _get_default_users(self):
        if not isinstance(self.company_id.id, bool):
            if not isinstance(self.branch_id.id, bool):
                # get_users = self.env['res.users'].search(
                #     [('branch_id', '=', self.branch_id.branch_id), ('company_id', '=', self.company_id.id)])
                # self.users_ids = get_users.ids

                # *****************************allowed branch wise domain*******************************
                query = """select res_users_id from res_branch_res_users_rel where res_branch_id = {}""".format(
                    self.branch_id.branch_id)
                self._cr.execute(query=query)
                get_users = self._cr.fetchall()

                get_actual_users_array = [user[0] for user in get_users]
                get_actual_users = self.env['res.users'].search(
                    [('id', 'in', get_actual_users_array), ('company_id', '=', self.company_id.id)])

                self.users_ids = get_actual_users.ids
                # *****************************allowed branch wise domain*******************************
            else:
                query = """select user_id,cid from res_company_users_rel where cid={}""".format(self.company_id.id)
                self._cr.execute(query=query)
                get_company_wise_user = self._cr.fetchall()
                users = [uid[0] for uid in get_company_wise_user]
                self.users_ids = users

    @api.onchange('branch_id')
    def _get_user_as_branch(self):
        if not isinstance(self.branch_id.id, bool):
            # get_users = self.env['res.users'].search(
            #     [('branch_id', '=', self.branch_id.branch_id), ('company_id', '=', self.company_id.id)])
            query="""select res_users_id from res_branch_res_users_rel where res_branch_id = {}""".format(self.branch_id.branch_id)
            self._cr.execute(query=query)
            get_users=self._cr.fetchall()

            get_actual_users_array=[user[0] for user in get_users]
            get_actual_users=self.env['res.users'].search([('id','in',get_actual_users_array),('company_id', '=', self.company_id.id)])
            return {'domain': {'invoice_approver_ids': [('id', 'in', get_actual_users.ids)]}}
        else:
            users = []
            self.invoice_approver_ids = [(5, 0, 0)]
            if not isinstance(self.company_id.id, bool):
                query = """select user_id from res_company_users_rel where cid={}""".format(self.company_id.id)
                self._cr.execute(query=query)
                get_company_wise_user = self._cr.fetchall()
                users = [uid[0] for uid in get_company_wise_user]
                return {'domain': {'invoice_approver_ids': [('id', 'in', users)]}}

    @api.onchange('company_id')
    def _get_users(self):
        users = []
        self.invoice_approver_ids = [(5, 0, 0)]
        if not isinstance(self.company_id.id, bool):
            query = """select user_id from res_company_users_rel where cid={}""".format(self.company_id.id)
            self._cr.execute(query=query)
            get_company_wise_user = self._cr.fetchall()
            users = [uid[0] for uid in get_company_wise_user]
            return {'domain': {'invoice_approver_ids': [('id', 'in', users)]}}

    # @api.depends('company_id')
    # @api.onchange('company_id')
    # def _get_companies(self):
    #     final_company_id = []
    #     user_default_companies = self.env.user.company_ids.ids
    #     get_done_company = self.env['invoice.approval'].search([]).company_id.ids
    #
    #     for child in get_done_company:
    #         if child in user_default_companies: user_default_companies.remove(child)
    #         # for parent in user_default_companies:
    #         #     if child==parent:
    #     return {"domain": {"company_id": [('id', 'in', user_default_companies)]}}

    @api.onchange('branch_id')
    def _get_branches(self):
        all_branch_id = []
        if not isinstance(self.branch_id.id, bool):
            get_all_branch = self.env['all.branch.invoice'].search([('company_id', '=', self.company_id.id)])
            get_done_branch = self.env['invoice.approval'].search([('company_id', '=', self.company_id.id)]).branch_id.ids
            for br in get_all_branch:
                all_branch_id.append(br.branch_id)
            for child in get_done_branch:
                if child in all_branch_id: all_branch_id.remove(child)
                # for parent in user_default_companies:
                #     if child==parent:
            return {"domain": {"branch_id": [('branch_id', 'in', all_branch_id)]}}

    # @api.model
    # def create(self, vals_list):
    #     if vals_list.get("name", _("New")) == _("New"):
    #         if 'company_id' in vals_list:
    #             get_company_name = self.env['res.company'].search([('id', '=', vals_list['company_id'])]).name
    #             company = get_company_name.split(" ")[0]
    #             name = self.env["ir.sequence"].next_by_code("invoice.approval") or _("New")
    #             vals_list["name"] = company + '-' + name
    #             vals_list["status"] = 1
    #         return super(SaleApproval, self).create(vals_list)

    @api.model
    def create(self, vals_list):
        if 'branch_id' in vals_list:
            chk_exists_or_not = self.env['invoice.approval'].search(
                [('company_id', '=', vals_list['company_id']), ('branch_id', '=', vals_list['branch_id'])])
            if chk_exists_or_not:
                raise ValidationError(
                    _("Already Restriction Created for this Branch, Restriction Name: '" + chk_exists_or_not.name + "'"))

        else:
            chk_exists_for_company = self.env['invoice.approval'].search(
                [('company_id', '=', vals_list['company_id']), ('branch_id', '=', None)])
            if chk_exists_for_company:
                raise ValidationError(
                    _("Already Global Restriction Created for this Company, Restriction Name: '" + chk_exists_for_company.name + "'"))

        if vals_list.get("name", _("New")) == _("New"):
            get_company_name = self.env['res.company'].search([('id', '=', vals_list['company_id'])]).name
            branch_code = self.env['all.branch.invoice'].search(
                [('id', '=', vals_list['branch_id'])]).branch_code
            company = get_company_name.split(" ")[0]
            name = self.env["ir.sequence"].next_by_code("invoice.approval") or _("New")
            vals_list['branch_id_int'] = vals_list['branch_id']
            vals_list["status"] = 1
            if isinstance(branch_code, str):
                vals_list["name"] = company + '-' + branch_code + '-' + name
            else:
                vals_list["name"] = company + '-' + name

        return super(InvoiceApproval, self).create(vals_list)


class AllBranch(models.Model):
    _name = 'all.branch.invoice'

    branch_id = fields.Integer()
    branch_code = fields.Char()
    name = fields.Char()
    company_id = fields.Integer()

    # def _get_default_users(self):
    #     if not isinstance(self.company_id.id, bool):
    #         query = """select user_id,cid from res_company_users_rel where cid={}""".format(self.company_id.id)
    #         self._cr.execute(query=query)
    #         get_company_wise_user = self._cr.fetchall()
    #         users = [uid[0] for uid in get_company_wise_user]
    #         self.users_ids = users
    # 
    # @api.onchange('company_id')
    # def _get_users(self):
    #     users = []
    #     self.invoice_approver_ids=[(5,0,0)]
    #     if not isinstance(self.company_id.id,bool):
    # 
    #         query="""select user_id from res_company_users_rel where cid={}""".format(self.company_id.id)
    #         self._cr.execute(query=query)
    #         get_company_wise_user=self._cr.fetchall()
    #         users=[uid[0] for uid in get_company_wise_user]
    #         return {'domain': {'invoice_approver_ids': [('id','in',users)]}}
    #         # return [('id','in',users)]
    # 
    # @api.onchange('company_id')
    # def _get_companies(self):
    #     final_company_id = []
    #     user_default_companies = self.env.user.company_ids.ids
    #     get_done_company = self.env['invoice.approval'].search([]).company_id.ids
    # 
    #     for child in get_done_company:
    #         if child in user_default_companies: user_default_companies.remove(child)
    #         # for parent in user_default_companies:
    #         #     if child==parent:
    #     return {"domain": {"company_id": [('id', 'in', user_default_companies)]}}
    # 
  
     
    # @api.model
    # def create(self, vals_list):
    #     if vals_list.get("name", _("New")) == _("New"):
    #         if 'company_id' in vals_list:
    #             get_company_name = self.env['res.company'].search([('id', '=', vals_list['company_id'])]).name
    #             company = get_company_name.split(" ")[0]
    #             name = self.env["ir.sequence"].next_by_code("invoice.approval") or _("New")
    #             vals_list["name"] = company + '-' + name
    #             vals_list["status"] = 1
    #             # res_groups = self.env['res.groups'].search([('name', 'ilike', 'Invoice Approver')], limit=1)
    #             # res_groups.write({'users': self.invoice_approver_ids})
    #         return super(InvoiceApproval, self).create(vals_list)

    
