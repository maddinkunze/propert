from typing_extensions import Generic, Self, Never, TYPE_CHECKING

from .base import _base_property, _cached_property_mixin
from .types import (
    T, R, S, _NoValue,

    _instancemethod_getter_default, _instancemethod_setter_default, _instancemethod_deleter_default,
    _instancemethod_getter_cache, _instancemethod_setter_cache, _instancemethod_deleter_cache,
    _instancemethod_getter_introspect, _instancemethod_setter_introspect, _instancemethod_deleter_introspect,
    _instancemethod_getter_cache_introspect, _instancemethod_setter_cache_introspect, _instancemethod_deleter_cache_introspect,
)

class default_instanceproperty(Generic[T, R, S], _base_property[T, R, S, Never], pass_instance=True):
    if TYPE_CHECKING:
        def __init__(self,
            getter: _instancemethod_getter_default[T, R],
            setter: _instancemethod_setter_default[T, S]|None=None,
            deleter: _instancemethod_deleter_default[T]|None=None,
            *,
            check_metaclass: bool=True,
        ) -> None: ...

        def getter(self, func: _instancemethod_getter_default[T, R]) -> Self: ...

        def setter(self, func: _instancemethod_setter_default[T, S]) -> Self: ...

        def deleter(self, func: _instancemethod_deleter_default[T]) -> Self: ...

class cached_instanceproperty(Generic[T, R, S], _base_property[T, R, S], _cached_property_mixin[R], pass_instance=True, cache=True, special_unwrap=classmethod):
    if TYPE_CHECKING:
        def __init__(self,
            getter: _instancemethod_getter_cache[T, R],
            setter: _instancemethod_setter_cache[T, R, S]|None=None,
            deleter: _instancemethod_deleter_cache[T]|None=None,
            *,
            cache_default: R=_NoValue,
            check_metaclass: bool=True,
        ) -> None: ...

        def getter(self, func: _instancemethod_getter_cache[T, R]) -> Self: ...

        def setter(self, func: _instancemethod_setter_cache[T, R, S]) -> Self: ...

        def deleter(self, func: _instancemethod_deleter_cache[T]) -> Self: ...

class introspected_instanceproperty(Generic[T, R, S], _base_property[T, R, S], pass_instance=True, pass_self=True, special_unwrap=classmethod):
    if TYPE_CHECKING:
        def __init__(self,
            getter: _instancemethod_getter_introspect[T, R, Self],
            setter: _instancemethod_setter_introspect[T, S, Self],
            deleter: _instancemethod_deleter_introspect[T, Self],
            *,
            check_metaclass: bool=True,
        ) -> None: ...

        def getter(self, func: _instancemethod_getter_introspect[T, R, Self]) -> Self: ...

        def setter(self, func: _instancemethod_setter_introspect[T, S, Self]) -> Self: ...

        def deleter(self, func: _instancemethod_deleter_introspect[T, Self]) -> Self: ...

class introspected_cached_instanceproperty(Generic[T, R, S], _base_property[T, R, S], _cached_property_mixin[R], pass_instance=True, pass_self=True, cache=True, special_unwrap=classmethod):
    if TYPE_CHECKING:
        def __init__(self,
            getter: _instancemethod_getter_cache_introspect[T, R, Self],
            setter: _instancemethod_setter_cache_introspect[T, R, S, Self],
            deleter: _instancemethod_deleter_cache_introspect[T, Self],
            *,
            cache_default: R=_NoValue,
            check_metaclass: bool=True,
        ) -> None: ...

        def getter(self, func: _instancemethod_getter_cache_introspect[T, R, Self]) -> Self: ...

        def setter(self, func: _instancemethod_setter_cache_introspect[T, R, S, Self]) -> Self: ...

        def deleter(self, func: _instancemethod_deleter_cache_introspect[T, Self]) -> Self: ...
