from gdo.base.Application import Application
from gdo.core.GDT_String import GDT_String
from gdo.form.MethodForm import MethodForm
from gdo.pastebin.GDO_Paste import GDO_Paste, GDT_PasteText, paste_language_field
from gdo.ui.GDT_Link import GDT_Link


class create(MethodForm):
    def gdo_connectors(self):
        return 'web'

    def gdo_user_type(self):
        return 'member'

    def gdo_create_form(self, form):
        form.text('paste_create_warning')
        form.add_fields(
            GDT_String('paste_title').maxlen(120),
            GDT_PasteText('paste_body'),
            paste_language_field(),
            GDT_Link('paste_mine_link').href(self.gdo_module().href('mine')).text('mt_pastebin_mine'),
        )
        super().gdo_create_form(form)

    def form_submitted(self):
        if not Application.IS_HTTP or Application.get_request_method() != 'POST':
            return self.empty()
        try:
            paste = GDO_Paste.publish(self._env_user, self.param_val('paste_title'),
                                      self.param_val('paste_body'), self.param_val('paste_language'))
        except ValueError:
            return self.err('err_pastebin_body')
        return self.redirect(self.gdo_module().href('view', positional=(paste.get_id(),)))
