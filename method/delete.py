from gdo.base.Application import Application
from gdo.form.MethodForm import MethodForm
from gdo.pastebin.GDO_Paste import GDO_Paste
from gdo.pastebin.PasteView import id_field, title_for, unlisted_headers


class delete(MethodForm):
    def gdo_connectors(self):
        return 'web'

    def gdo_parameters(self):
        return [id_field().hidden()]

    def gdo_create_form(self, form):
        form.add_field(self.parameters()['id'])
        super().gdo_create_form(form)

    def gdo_submit_button(self):
        return super().gdo_submit_button().text('mt_pastebin_delete')

    def owned_paste(self):
        paste = GDO_Paste.find(self.param_val('id'))
        return paste if paste and paste.owned_by(self._env_user) else None

    def unavailable(self):
        Application.status('404 Not Found')
        return self.err('err_pastebin_missing')

    def gdo_execute(self):
        unlisted_headers()
        if not (paste := self.owned_paste()):
            return self.unavailable()
        self.get_form().text('paste_delete_confirm', (title_for(paste),), escaped=True)
        return super().gdo_execute()

    def form_submitted(self):
        if not Application.IS_HTTP or Application.get_request_method() != 'POST':
            return self.empty()
        if not (paste := self.owned_paste()):
            return self.unavailable()
        paste.delete()
        return self.redirect(self.gdo_module().href('mine'))
