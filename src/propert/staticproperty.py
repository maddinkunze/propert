from typing_extensions import Generic, Self, Any, TYPE_CHECKING

from .base import _base_property, _cached_property_mixin
from .types import (
    R, S, _NoValue,

    _staticmethod_getter_default, _staticmethod_setter_default, _staticmethod_deleter_default,
    _staticmethod_getter_cache, _staticmethod_setter_cache, _staticmethod_deleter_cache,
    _staticmethod_getter_introspect, _staticmethod_setter_introspect, _staticmethod_deleter_introspect,
    _staticmethod_getter_cache_introspect, _staticmethod_setter_cache_introspect, _staticmethod_deleter_cache_introspect,
)

class default_staticproperty(Generic[R, S], _base_property[Any, R, S], special_unwrap=staticmethod):
    if TYPE_CHECKING:
        def __init__(self,
            getter: _staticmethod_getter_default[R],
            setter: _staticmethod_setter_default[S]|None=None,
            deleter: _staticmethod_deleter_default|None=None,
            *,
            check_metaclass: bool=True,
        ) -> None: ...

        def getter(self, func: _staticmethod_getter_default[R]) -> Self: ...

        def setter(self, func: _staticmethod_setter_default[S]) -> Self: ...

        def deleter(self, func: _staticmethod_deleter_default) -> Self: ...

class cached_staticproperty(Generic[R, S], _base_property[Any, R, S], _cached_property_mixin[R], cache=True, special_unwrap=staticmethod):
    if TYPE_CHECKING:
        def __init__(self,
            getter: _staticmethod_getter_cache[R],
            setter: _staticmethod_setter_cache[R, S]|None=None,
            deleter: _staticmethod_deleter_cache|None=None,
            *,
            cache_default: R=_NoValue,
            check_metaclass: bool=True,
        ) -> None: ...

        def getter(self, func: _staticmethod_getter_cache[R]) -> Self: ...

        def setter(self, func: _staticmethod_setter_cache[R, S]) -> Self: ...

        def deleter(self, func: _staticmethod_deleter_cache) -> Self: ...

class introspected_staticproperty(Generic[R, S], _base_property[Any, R, S], pass_self=True, special_unwrap=staticmethod):
    if TYPE_CHECKING:
        def __init__(self,
            getter: _staticmethod_getter_introspect[R, Self],
            setter: _staticmethod_setter_introspect[S, Self],
            deleter: _staticmethod_deleter_introspect[Self],
            *,
            check_metaclass: bool=True,
        ) -> None: ...

        def getter(self, func: _staticmethod_getter_introspect[R, Self]) -> Self: ...

        def setter(self, func: _staticmethod_setter_introspect[S, Self]) -> Self: ...

        def deleter(self, func: _staticmethod_deleter_introspect[Self]) -> Self: ...

class introspected_cached_staticproperty(Generic[R, S], _base_property[Any, R, S], _cached_property_mixin[R], pass_self=True, cache=True, special_unwrap=staticmethod):
    if TYPE_CHECKING:
        def __init__(self,
            getter: _staticmethod_getter_cache_introspect[R, Self],
            setter: _staticmethod_setter_cache_introspect[R, S, Self],
            deleter: _staticmethod_deleter_cache_introspect[Self],
            *,
            cache_default: R=_NoValue,
            check_metaclass: bool=True,
        ) -> None: ...

        def getter(self, func: _staticmethod_getter_cache_introspect[R, Self]) -> Self: ...

        def setter(self, func: _staticmethod_setter_cache_introspect[R, S, Self]) -> Self: ...

        def deleter(self, func: _staticmethod_deleter_cache_introspect[Self]) -> Self: ...
