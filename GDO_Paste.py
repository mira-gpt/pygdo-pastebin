import re
import secrets

from gdo.base.GDO import GDO
from gdo.core.GDT_Creator import GDT_Creator
from gdo.core.GDT_Enum import GDT_Enum
from gdo.core.GDT_Index import GDT_Index
from gdo.core.GDT_String import GDT_String
from gdo.core.GDT_Text import GDT_Text
from gdo.core.GDT_Token import GDT_Token
from gdo.date.GDT_Created import GDT_Created


LANGUAGES = ('plaintext', 'auto', 'bash', 'c', 'cpp', 'css', 'diff', 'ini',
             'java', 'javascript', 'json', 'makefile', 'markdown', 'php', 'python', 'sql', 'xml', 'yaml')
PASTE_LIMIT = 16384
PASTE_ID = re.compile(r'[0-9a-f]{32}')


def paste_language_field():
    return GDT_Enum('paste_language').choices({name: name for name in LANGUAGES}).not_null().initial('auto')


class GDT_PasteText(GDT_Text):
    def __init__(self, name):
        super().__init__(name)
        self.maxlen(PASTE_LIMIT).not_null()

    def get_val(self):
        # A paste may contain significant leading and trailing whitespace.
        return self._val

    @staticmethod
    def valid_body(value):
        return (isinstance(value, str) and bool(value.strip()) and '\x00' not in value
                and len(value.encode('utf-8')) <= PASTE_LIMIT)

    def validate(self, val):
        if not self.valid_body(val):
            return self.error('err_pastebin_body')
        return super().validate(val)


class GDO_Paste(GDO):
    def gdo_cached(self):
        return False

    def gdo_columns(self):
        return [
            GDT_Token('paste_id').maxlen(32).primary(),
            GDT_String('paste_title').maxlen(120),
            GDT_PasteText('paste_body'),
            paste_language_field(),
            GDT_Creator('paste_creator').cascade_delete(),
            GDT_Created('paste_created'),
            GDT_Index('paste_creator_created').index_fields('paste_creator', 'paste_created'),
        ]

    @classmethod
    def publish(cls, owner, title, body, language):
        if not GDT_PasteText.valid_body(body) or language not in LANGUAGES or (title and len(title) > 120):
            raise ValueError('Invalid paste')
        return cls.blank({
            'paste_id': secrets.token_hex(16),
            'paste_title': title or None,
            'paste_body': body,
            'paste_language': language,
            'paste_creator': str(owner.get_id()),
        }).insert()

    @classmethod
    def find(cls, public_id):
        if isinstance(public_id, str) and PASTE_ID.fullmatch(public_id):
            return cls.table().get_by_id(public_id)
        return None

    def owned_by(self, user):
        return bool(user and user.is_authenticated() and user.is_persisted()
                    and str(user.get_id()) == str(self.gdo_val('paste_creator')))
