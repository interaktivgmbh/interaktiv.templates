from plone import api
from plone.dexterity.interfaces import IDexterityFTI
from plone.dexterity.utils import iterSchemataForType
from plone.restapi.behaviors import IBlocks
from zope.globalrequest import getRequest
from zope.i18n import translate
from zope.interface import provider
from zope.schema.interfaces import IVocabularyFactory
from zope.schema.vocabulary import SimpleTerm
from zope.schema.vocabulary import SimpleVocabulary


EXCLUDED_TYPES = ("Template", "TemplatesContainer", "Plone Site", "LRF")
ALLOWED_TYPES_RECORD = "interaktiv.templates.allowed_types"


def has_blocks(portal_type: str) -> bool:
    return any(
        schema.isOrExtends(IBlocks) for schema in iterSchemataForType(portal_type)
    )


def _term(portal_type: str, title: str) -> SimpleTerm:
    return SimpleTerm(value=portal_type, token=portal_type, title=title)


def _sorted_vocabulary(terms: list[SimpleTerm]) -> SimpleVocabulary:
    return SimpleVocabulary(sorted(terms, key=lambda term: term.title.lower()))


def _blocks_content_type_terms() -> list[SimpleTerm]:
    request = getRequest()
    portal_types = api.portal.get_tool("portal_types")

    return [
        _term(fti.getId(), translate(fti.Title(), context=request))
        for fti in portal_types.listTypeInfo()
        if IDexterityFTI.providedBy(fti)
        and fti.getId() not in EXCLUDED_TYPES
        and has_blocks(fti.getId())
    ]


@provider(IVocabularyFactory)
def blocks_content_types(context=None) -> SimpleVocabulary:
    return _sorted_vocabulary(_blocks_content_type_terms())


@provider(IVocabularyFactory)
def available_content_types(context=None) -> SimpleVocabulary:
    """The choice of the setting: every type with blocks, and what is stored."""
    terms = _blocks_content_type_terms()
    known = {term.value for term in terms}
    stored = api.portal.get_registry_record(ALLOWED_TYPES_RECORD, default=None) or []
    terms += [_term(value, value) for value in stored if value not in known]

    return _sorted_vocabulary(terms)
