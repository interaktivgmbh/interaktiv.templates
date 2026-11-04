from interaktiv.templates.contenttypes.template import ITemplate
from plone.indexer.decorator import indexer
from typing import NoReturn
from zope.interface import Interface


@indexer(ITemplate)
def template_types_indexer(obj: ITemplate) -> list[str]:
    return obj.template_types or []


@indexer(Interface)
def template_types_not_indexed(obj: Interface) -> NoReturn:
    # without it, content inside a template acquires the template's value
    raise AttributeError("template_types")
