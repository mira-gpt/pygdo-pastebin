import re
import unittest
from pathlib import Path
from unittest.mock import Mock, patch

from gdo.base.Application import Application
from gdo.base.ModuleLoader import ModuleLoader
from gdo.core.GDO_Session import GDO_Session
from gdo.core.connector.Web import Web
from gdo.highlight.module_highlight import module_highlight
from gdo.install.Installer import Installer
from gdo.pastebin.GDO_Paste import GDO_Paste, GDT_PasteText, PASTE_LIMIT
from gdo.pastebin.PasteView import code_block
from gdotest.TestUtil import GDOTestCase, WebPlug


class PasteTextTest(unittest.TestCase):
    def test_limit_is_in_utf8_bytes_and_input_whitespace_is_preserved(self):
        body = ' \n\tExample\n\n'
        field = GDT_PasteText('paste_body').val(body)
        self.assertEqual(body, field.get_val())
        self.assertTrue(field.valid_body('ö' * (PASTE_LIMIT // 2)))
        self.assertFalse(field.valid_body('ö' * (PASTE_LIMIT // 2 + 1)))
        self.assertFalse(field.valid_body('a\x00b'))
        self.assertFalse(field.valid_body('   '))

    def test_html_is_escaped_without_optional_highlighter(self):
        values = {'paste_body': '  </code><script>alert(1)</script>\n', 'paste_language': 'python'}
        paste = Mock(gdo_val=Mock(side_effect=values.get))
        with patch('gdo.pastebin.PasteView.module_enabled', return_value=False):
            self.assertEqual('<pre><code>  &lt;/code&gt;&lt;script&gt;alert(1)&lt;/script&gt;\n</code></pre>',
                             code_block(paste))


class PastebinWebTest(GDOTestCase):
    async def asyncSetUp(self):
        await super().asyncSetUp()
        Application.init('.')
        loader = ModuleLoader.instance()
        loader.load_modules_db(True)
        for name in ('highlight', 'pastebin'):
            if not loader.get_module(name):
                await Installer.install_modules([loader.load_module_fs(name)], strict=True)
        loader.init_modules(True, True)
        loader.init_cli()
        web = Web.get_server()
        self.owner = await web.get_or_create_user('PastebinTestOwner')
        self.other = await web.get_or_create_user('PastebinTestOther')

    @staticmethod
    def page(path, user=None):
        name = Application.config('sess.name', GDO_Session.COOKIE_NAME) or GDO_Session.COOKIE_NAME
        WebPlug.COOKIES = {name: GDO_Session.for_user(user).cookie_value()} if user else {}
        return WebPlug(path)

    async def test_create_read_raw_and_owner_only_post_delete(self):
        body = '  <script>hello</script>\n  indented\n'
        result = self.page('/pastebin.create.html', self.owner).post({
            'paste_title': '<b>Sample</b>', 'paste_body': body, 'paste_language': 'python',
            'csrf': 'test-token', 'submit': '1',
        }).exec()
        match = re.search(r'/pastebin\.view\.([0-9a-f]{32})\.html', result)
        self.assertIsNotNone(match, 'POST did not create an unlisted paste')
        public_id = match[1]
        self.addCleanup(GDO_Paste.table().delete_by_id, public_id)
        self.assertEqual(body, GDO_Paste.find(public_id).gdo_val('paste_body'))

        view = self.page(f'/pastebin.view.{public_id}.html')
        html = view.exec()
        self.assertIn('&lt;script&gt;hello&lt;/script&gt;', html)
        self.assertNotIn('<script>hello</script>', html)
        self.assertIn(('x-robots-tag', 'noindex, nofollow'), view._headers)
        self.assertNotIn('pastebin.delete', html)
        highlighter = module_highlight.instance()
        if Path(highlighter.file_path(highlighter.SCRIPT)).is_file():
            self.assertIn('data-gdo-highlight', html)
            self.assertIn(highlighter.SCRIPT, html)
            self.assertNotIn('highlight.min.js', html)
        mine = self.page('/pastebin.mine.html', self.owner).exec()
        self.assertIn(public_id, mine)
        self.assertNotIn(public_id, self.page('/pastebin.mine.html', self.other).exec())

        raw = self.page(f'/pastebin.view.{public_id}.raw.1.html')
        self.assertEqual(body, raw.exec())
        self.assertIn(('content-type', 'text/plain; charset=UTF-8'), raw._headers)
        self.assertIn(('x-content-type-options', 'nosniff'), raw._headers)

        delete = f'/pastebin.delete.{public_id}.html'
        denied = self.page(delete, self.other).post({'csrf': 'test-token', 'submit': '1'})
        denied.exec()
        self.assertEqual('404 Not Found', denied._status)
        self.assertIsNotNone(GDO_Paste.find(public_id))
        confirmation = self.page(delete, self.owner).exec()
        self.assertIn('Permanently delete', confirmation)
        self.assertIsNotNone(GDO_Paste.find(public_id))
        self.page(delete, self.owner).post({'csrf': 'test-token', 'submit': '1'}).exec()
        self.assertIsNone(GDO_Paste.find(public_id))
