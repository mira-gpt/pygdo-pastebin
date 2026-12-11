from gdo.base.GDO_Module import GDO_Module
from gdo.pastebin.GDO_Paste import GDO_Paste
from gdo.ui.GDT_Link import GDT_Link


class module_pastebin(GDO_Module):
    def gdo_dependencies(self):
        return ['form', 'login']

    def gdo_classes(self):
        return [GDO_Paste]

    def gdo_main_method_name(self):
        return 'create'

    def gdo_init_sidebar(self, page):
        page._left_bar.add_field(GDT_Link().href(self.href('create')).text('module_pastebin').icon('file'))
