"""Module where all interfaces, events and exceptions live."""

from interaktiv.templates import _
from zope import schema
from zope.interface import Interface
from zope.publisher.interfaces.browser import IDefaultBrowserLayer


class IInteraktivTemplatesLayer(IDefaultBrowserLayer):
    """Marker interface that defines a browser layer."""


class IInteraktivTemplatesSettings(Interface):
    allowed_types = schema.List(
        title=_("label_allowed_types", default="Content types with templates"),
        description=_(
            "help_allowed_types",
            default=(
                "Templates are offered for these content types only. "
                "Without a choice they are offered for every content type with blocks."
            ),
        ),
        value_type=schema.Choice(
            vocabulary="interaktiv.templates.AvailableContentTypes"
        ),
        required=False,
        default=[],
        missing_value=[],
    )
