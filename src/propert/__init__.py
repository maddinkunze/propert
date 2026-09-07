from .meta import PropertBase, PropertMeta, enable_propert_setters, enable_propert_deleters, enable_propert_modifications
from .autoproperty import default_autoproperty, cached_autoproperty, introspected_autoproperty, introspected_cached_autoproperty
from .instanceproperty import default_instanceproperty, cached_instanceproperty, introspected_instanceproperty, introspected_cached_instanceproperty
from .classproperty import default_classproperty, cached_classproperty, introspected_classproperty, introspected_cached_classproperty
from .staticproperty import default_staticproperty, cached_staticproperty, introspected_staticproperty, introspected_cached_staticproperty
from .shorthands import propert

autoproperty = propert.auto
instanceproperty = propert.inst
classproperty = propert.cls
staticproperty = propert.static
