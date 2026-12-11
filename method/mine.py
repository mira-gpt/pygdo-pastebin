from html import escape

from gdo.base.Trans import t
from gdo.message.GDT_HTML import GDT_HTML
from gdo.pastebin.GDO_Paste import GDO_Paste
from gdo.pastebin.PasteView import PasteMethod, title_for, unlisted_headers


class mine(PasteMethod):
    def gdo_needs_authentication(self):
        return True

    def gdo_execute(self):
        unlisted_headers()
        module = self.gdo_module()
        pastes = GDO_Paste.table().select('paste_id,paste_title').where(
            f'paste_creator={int(self._env_user.get_id())}'
        ).order('paste_created DESC, paste_id DESC').limit(50).exec()
        items = []
        for paste in pastes:
            link = module.href('view', positional=(paste.get_id(),))
            items.append(f'<li><a href="{escape(link, quote=True)}">{escape(title_for(paste))}</a></li>')
        create = escape(module.href('create'), quote=True)
        listing = f'<ul>{"".join(items)}</ul>' if items else f'<p>{escape(t("paste_no_pastes"))}</p>'
        return GDT_HTML().html(f'<h1>{escape(t("mt_pastebin_mine"))}</h1>'
                               f'<p><a href="{create}">{escape(t("mt_pastebin_create"))}</a></p>{listing}')
