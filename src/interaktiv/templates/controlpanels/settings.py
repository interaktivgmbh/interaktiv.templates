from interaktiv.templates import _
from interaktiv.templates.interfaces import IInteraktivTemplatesLayer
from interaktiv.templates.interfaces import IInteraktivTemplatesSettings
from plone.app.registry.browser.controlpanel import ControlPanelFormWrapper
from plone.app.registry.browser.controlpanel import RegistryEditForm
from plone.restapi.controlpanels import RegistryConfigletPanel
from zope.component import adapter
from zope.interface import Interface


SCHEMA_PREFIX = "interaktiv.templates"


class TemplatesSettingsForm(RegistryEditForm):
    schema = IInteraktivTemplatesSettings
    schema_prefix = SCHEMA_PREFIX
    label = _("label_templates_controlpanel", default="Templates")


class TemplatesSettingsView(ControlPanelFormWrapper):
    form = TemplatesSettingsForm


@adapter(Interface, IInteraktivTemplatesLayer)
class TemplatesSettingsPanel(RegistryConfigletPanel):
    schema = IInteraktivTemplatesSettings
    schema_prefix = SCHEMA_PREFIX
    configlet_id = "interaktiv-templates"
    configlet_category_id = "Products"
