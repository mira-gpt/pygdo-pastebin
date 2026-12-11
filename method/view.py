from html import escape

from gdo.base.Application import Application
from gdo.base.GDT_RawResponse import GDT_RawResponse
from gdo.core.GDT_Bool import GDT_Bool
from gdo.message.GDT_HTML import GDT_HTML
from gdo.pastebin.GDO_Paste import GDO_Paste
from gdo.pastebin.PasteView import PasteMethod, code_block, id_field, title_for, unlisted_headers
from gdo.ui.GDT_Link import GDT_Link


class view(PasteMethod):
    def gdo_parameters(self):
        return [id_field(), GDT_Bool('raw').not_null().initial('0')]

    def gdo_execute(self):
        unlisted_headers()
        paste = GDO_Paste.find(self.param_val('id'))
        if not paste:
            Application.status('404 Not Found')
            return self.err('err_pastebin_missing')
        if self.param_value('raw'):
            Application.header('X-Content-Type-Options', 'nosniff')
            return GDT_RawResponse(paste.gdo_val('paste_body').encode('utf-8'), 'text/plain; charset=UTF-8')
        module = self.gdo_module()
        positional = (paste.get_id(),)
        raw = GDT_Link().href(module.href('view', '&raw=1', positional=positional)).text('paste_raw').render_html()
        controls = [raw]
        if paste.owned_by(self._env_user):
            controls.append(GDT_Link().href(module.href('delete', positional=positional))
                            .text('mt_pastebin_delete').render_html())
        return GDT_HTML().html(f'<h1>{escape(title_for(paste))}</h1>'
                               f'<p>{" · ".join(controls)}</p>{code_block(paste)}')
