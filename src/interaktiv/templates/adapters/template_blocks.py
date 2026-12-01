from interaktiv.templates.interfaces import IInteraktivTemplatesLayer
from interaktiv.templates.utilities.helper import template_blocks
from plone.restapi.behaviors import IBlocks
from plone.restapi.types.adapters import JSONFieldSchemaProvider
from plone.restapi.types.interfaces import IJsonSchemaProvider
from plone.schema import IJSONField
from zope.component import adapter
from zope.interface import implementer
from zope.interface import Interface


@adapter(IJSONField, Interface, IInteraktivTemplatesLayer)
@implementer(IJsonSchemaProvider)
class TemplateBlocksSchemaProvider(JSONFieldSchemaProvider):
    """The blocks of the template a request names, as default of the blocks fields."""

    def get_schema(self) -> dict:
        schema = super().get_schema()

        interface = self.field.interface
        if interface is None or not interface.isOrExtends(IBlocks):
            return schema

        blocks = template_blocks(self.request)
        if blocks is not None:
            schema["default"] = blocks[self.field.getName()]

        return schema
