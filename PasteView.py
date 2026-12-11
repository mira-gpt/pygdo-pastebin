from html import escape

from gdo.base.Application import Application
from gdo.base.Method import Method
from gdo.base.Trans import t
from gdo.base.Util import module_enabled
from gdo.core.GDT_String import GDT_String
from gdo.pastebin.GDO_Paste import LANGUAGES


class PasteMethod(Method):
    def gdo_connectors(self):
        return 'web'


def id_field():
    return GDT_String('id').ascii().case_s().maxlen(32).positional().not_null().label('paste_id')


def unlisted_headers():
    Application.header('Cache-Control', 'private, no-store')
    Application.header('Referrer-Policy', 'no-referrer')
    Application.header('X-Robots-Tag', 'noindex, nofollow')


def title_for(paste):
    return paste.gdo_val('paste_title') or t('paste_untitled')


def code_block(paste):
    language = paste.gdo_val('paste_language')
    attrs = ''
    if language in LANGUAGES and language != 'plaintext' and module_enabled('highlight'):
        from gdo.highlight.module_highlight import module_highlight
        if module_highlight.instance().use():
            attrs = ' data-gdo-highlight'
            if language != 'auto':
                attrs += f' class="language-{escape(language, quote=True)}"'
    return f'<pre><code{attrs}>{escape(paste.gdo_val("paste_body"))}</code></pre>'
