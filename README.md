# pygdo-pastebin

Simple web pastebin for PyGDO. Install it with `./gdo_adm.sh install pastebin`.
Signed-in members can create a paste with an optional title, keep track of their
most recent pastes, and permanently delete their own entries. Anybody with a
paste link can read it or open the exact UTF-8 bytes as plain text. There is no
public paste index. The size limit is 16 KiB per paste.

Install the optional `highlight` module for syntax colours in the HTML view.
See [pygdo-highlight](../highlight/README.md) for installing its local assets.
Without that module or its assets, Pastebin displays the original text
without syntax colours.
