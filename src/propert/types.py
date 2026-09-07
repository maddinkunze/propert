from __future__ import annotations

from typing_extensions import Protocol, Type, TypeVar, TypeAliasType, ParamSpec, Callable, Concatenate, Any, Sentinel, TYPE_CHECKING

T = TypeVar("T", covariant=True)
R = TypeVar("R", covariant=True)
S = TypeVar("S", contravariant=True)
P = TypeVar("P")

_ArgCallable = Callable[..., Any]
Params = ParamSpec("Params")
_AnyAction = TypeVar("_AnyAction")

_NoValue: Any = Sentinel("_NoValue")
_CacheReset: Any = Sentinel("_CacheReset")


class _automethod_byargname1_base(Protocol[S, Params, R]):
    def __call__(self, self_or_cls: S, /, *args: Params.args, **kwargs: Params.kwargs) -> R: ...

class _automethod_byargname2_base(Protocol[S, Params, R]):
    def __call__(self, cls_or_self: S, /, *args: Params.args, **kwargs: Params.kwargs) -> R: ...

class _instancemethod_byargname_base(Protocol[S, Params, R]):
    def __call__(_, self: S, /, *args: Params.args, **kwargs: Params.kwargs) -> R: ... # pyright: ignore[reportSelfClsParameterName]

class _classmethod_byargname1_base(Protocol[S, Params, R]):
    def __call__(self, cls: S, /, *args: Params.args, **kwargs: Params.kwargs) -> R: ...

class _classmethod_byargname2_base(Protocol[S, Params, R]):
    def __call__(self, cls: Type[S], /, *args: Params.args, **kwargs: Params.kwargs) -> R: ...

class _staticmethod_byargname_base(Protocol[Params, R]):
    def __call__(self, /, *args: Params.args, **kwargs: Params.kwargs) -> R: ...

#_instancemethod_byargnum_base = TypeAliasType("_instancemethod_byargnum_base", Callable[Concatenate[T, Params], R], type_params=(T, Params, R)) # instance method expressed as a plain callable
#_classmethod_byargnum_base = TypeAliasType("_classmethod_byargnum_base", Callable[Concatenate[Type[T], Params], R], type_params=(T, Params, R)) # class method expressed as a plain callable
#_staticmethod_byargnum_base = TypeAliasType("_staticmethod_byargnum_base", Callable[Params, R], type_params=(Params, R)) # static method expressed as a plain callable

if TYPE_CHECKING:
    _classmethod_bybuiltin_base = TypeAliasType("_classmethod_bybuiltin_base", classmethod[T|Any, Params, R], type_params=(T, Params, R)) # class method expressed as an instance of classmethod
    _staticmethod_bybuiltin_base = TypeAliasType("_staticmethod_bybuiltin_base", staticmethod[Params, R], type_params=(Params, R)) # static method expressed as an instance of staticmethod
else:
    _classmethod_bybuiltin_base = TypeAliasType("_classmethod_bybuiltin_base", classmethod, type_params=(T, Params, R))
    _staticmethod_bybuiltin_base = TypeAliasType("_staticmethod_bybuiltin_base", staticmethod, type_params=(Params, R))


_automethod_base = TypeAliasType("_automethod_base", _automethod_byargname1_base[T, Params, R] | _automethod_byargname2_base[T, Params, R], type_params=(T, Params, R)) # any expression that could be interpreted as an instance/class/static method (plain callable with `self_or_cls` or similar argument)
_instancemethod_base = TypeAliasType("_instancemethod_base", _instancemethod_byargname_base[T, Params, R], type_params=(T, Params, R)) # any expression that could be interpreted as an instance method (plain callable with `self` argument)
_classmethod_base = TypeAliasType("_classmethod_base", _classmethod_byargname1_base[T, Params, R] | _classmethod_byargname2_base[T, Params, R] | _classmethod_bybuiltin_base[T, Params, R], type_params=(T, Params, R)) # any expression that could be interpreted as a class method (plain callable with `cls` argument or classmethod)
_staticmethod_base = TypeAliasType("_staticmethod_base", _staticmethod_byargname_base[Params, R] | _staticmethod_bybuiltin_base[Params, R], type_params=(Params, R)) # any expression that could be interpreted as a static method (plain callable with no `self`/`cls` argument or staticmethod)


_automethod_getter = TypeAliasType("_automethod_getter", _automethod_base[T, Params, R], type_params=(T, Params, R))
_automethod_setter = TypeAliasType("_automethod_setter", _automethod_base[T, Concatenate[S, Params], R], type_params=(T, S, Params, R))
_automethod_deleter = TypeAliasType("_automethod_deleter", _automethod_base[T, Params, R], type_params=(T, Params, R))

_instancemethod_getter = TypeAliasType("_instancemethod_getter", _instancemethod_base[T, Params, R], type_params=(T, Params, R))
_instancemethod_setter = TypeAliasType("_instancemethod_setter", _instancemethod_base[T, Concatenate[S, Params], R], type_params=(T, S, Params, R))
_instancemethod_deleter = TypeAliasType("_instancemethod_deleter", _instancemethod_base[T, Params, R], type_params=(T, Params, R))

_classmethod_getter = TypeAliasType("_classmethod_getter", _classmethod_base[T, Params, R], type_params=(T, Params, R))
_classmethod_setter = TypeAliasType("_classmethod_setter", _classmethod_base[T, Concatenate[S, Params], R], type_params=(T, S, Params, R))
_classmethod_deleter = TypeAliasType("_classmethod_deleter", _classmethod_base[T, Params, R], type_params=(T, Params, R))

_staticmethod_getter = TypeAliasType("_staticmethod_getter", _staticmethod_base[Params, R], type_params=(Params, R))
_staticmethod_setter = TypeAliasType("_staticmethod_setter", _staticmethod_base[Concatenate[S, Params], R], type_params=(S, Params, R))
_staticmethod_deleter = TypeAliasType("_staticmethod_deleter", _staticmethod_base[Params, R], type_params=(Params, R))


_automethod_getter_default = TypeAliasType("_automethod_getter_default", _automethod_getter[T, [], R], type_params=(T, R))
_automethod_setter_default = TypeAliasType("_automethod_setter_default", _automethod_setter[T, S, [], None], type_params=(T, S))
_automethod_deleter_default = TypeAliasType("_automethod_deleter_default", _automethod_deleter[T, [], None], type_params=(T,))

_automethod_getter_cache = TypeAliasType("_automethod_getter_cache", _automethod_getter[T, [], R], type_params=(T, R))
_automethod_setter_cache = TypeAliasType("_automethod_setter_cache", _automethod_setter[T, S, [], R], type_params=(T, R, S))
_automethod_deleter_cache = TypeAliasType("_automethod_deleter_cache", _automethod_deleter[T, [], bool], type_params=(T,))

_automethod_getter_introspect = TypeAliasType("_automethod_getter_introspect", _automethod_getter[T, [P], R], type_params=(T, R, P))
_automethod_setter_introspect = TypeAliasType("_automethod_setter_introspect", _automethod_setter[T, P, [S], None], type_params=(T, S, P))
_automethod_deleter_introspect = TypeAliasType("_automethod_deleter_introspect", _automethod_deleter[T, [P], None], type_params=(T, P))

_automethod_getter_cache_introspect = TypeAliasType("_automethod_getter_cache_introspect", _automethod_getter[T, [P], R], type_params=(T, R, P))
_automethod_setter_cache_introspect = TypeAliasType("_automethod_setter_cache_introspect", _automethod_setter[T, P, [S], R], type_params=(T, R, S, P))
_automethod_deleter_cache_introspect = TypeAliasType("_automethod_deleter_cache_introspect", _automethod_deleter[T, [P], bool], type_params=(T, P))


_instancemethod_getter_default = TypeAliasType("_instancemethod_getter_default", _instancemethod_getter[T, [], R], type_params=(T, R))
_instancemethod_setter_default = TypeAliasType("_instancemethod_setter_default", _instancemethod_setter[T, S, [], None], type_params=(T, S))
_instancemethod_deleter_default = TypeAliasType("_instancemethod_deleter_default", _instancemethod_deleter[T, [], None], type_params=(T,))

_instancemethod_getter_cache = TypeAliasType("_instancemethod_getter_cache", _instancemethod_getter[T, [], R], type_params=(T, R))
_instancemethod_setter_cache = TypeAliasType("_instancemethod_setter_cache", _instancemethod_setter[T, S, [], R], type_params=(T, R, S))
_instancemethod_deleter_cache = TypeAliasType("_instancemethod_deleter_cache", _instancemethod_deleter[T, [], bool], type_params=(T,))

_instancemethod_getter_introspect = TypeAliasType("_instancemethod_getter_introspect", _instancemethod_getter[T, [P], R], type_params=(T, R, P))
_instancemethod_setter_introspect = TypeAliasType("_instancemethod_setter_introspect", _instancemethod_setter[T, P, [S], None], type_params=(T, S, P))
_instancemethod_deleter_introspect = TypeAliasType("_instancemethod_deleter_introspect", _instancemethod_deleter[T, [P], None], type_params=(T, P))

_instancemethod_getter_cache_introspect = TypeAliasType("_instancemethod_getter_cache_introspect", _instancemethod_getter[T, [P], R], type_params=(T, R, P))
_instancemethod_setter_cache_introspect = TypeAliasType("_instancemethod_setter_cache_introspect", _instancemethod_setter[T, P, [S], R], type_params=(T, R, S, P))
_instancemethod_deleter_cache_introspect = TypeAliasType("_instancemethod_deleter_cache_introspect", _instancemethod_deleter[T, [P], bool], type_params=(T, P))


_classmethod_getter_default = TypeAliasType("_classmethod_getter_default", _classmethod_getter[T, [], R], type_params=(T, R))
_classmethod_setter_default = TypeAliasType("_classmethod_setter_default", _classmethod_setter[T, S, [], None], type_params=(T, S))
_classmethod_deleter_default = TypeAliasType("_classmethod_deleter_default", _classmethod_deleter[T, [], None], type_params=(T,))

_classmethod_getter_cache = TypeAliasType("_classmethod_getter_cache", _classmethod_getter[T, [], R], type_params=(T, R))
_classmethod_setter_cache = TypeAliasType("_classmethod_setter_cache", _classmethod_setter[T, S, [], R], type_params=(T, R, S))
_classmethod_deleter_cache = TypeAliasType("_classmethod_deleter_cache", _classmethod_deleter[T, [], bool], type_params=(T,))

_classmethod_getter_introspect = TypeAliasType("_classmethod_getter_introspect", _classmethod_getter[T, [P], R], type_params=(T, R, P))
_classmethod_setter_introspect = TypeAliasType("_classmethod_setter_introspect", _classmethod_setter[T, P, [S], None], type_params=(T, S, P))
_classmethod_deleter_introspect = TypeAliasType("_classmethod_deleter_introspect", _classmethod_deleter[T, [P], None], type_params=(T, P))

_classmethod_getter_cache_introspect = TypeAliasType("_classmethod_getter_cache_introspect", _classmethod_getter[T, [P], R], type_params=(T, R, P))
_classmethod_setter_cache_introspect = TypeAliasType("_classmethod_setter_cache_introspect", _classmethod_setter[T, P, [S], R], type_params=(T, R, S, P))
_classmethod_deleter_cache_introspect = TypeAliasType("_classmethod_deleter_cache_introspect", _classmethod_deleter[T, [P], bool], type_params=(T, P))


_staticmethod_getter_default = TypeAliasType("_staticmethod_getter_default", _staticmethod_getter[[], R], type_params=(R,))
_staticmethod_setter_default = TypeAliasType("_staticmethod_setter_default", _staticmethod_setter[S, [], None], type_params=(S,))
_staticmethod_deleter_default = TypeAliasType("_staticmethod_deleter_default", _staticmethod_deleter[[], None], type_params=())

_staticmethod_getter_cache = TypeAliasType("_staticmethod_getter_cache", _staticmethod_getter[[], R], type_params=(R,))
_staticmethod_setter_cache = TypeAliasType("_staticmethod_setter_cache", _staticmethod_setter[S, [], R], type_params=(R, S))
_staticmethod_deleter_cache = TypeAliasType("_staticmethod_deleter_cache", _staticmethod_deleter[[], bool], type_params=())

_staticmethod_getter_introspect = TypeAliasType("_staticmethod_getter_introspect", _staticmethod_getter[[P], R], type_params=(R, P))
_staticmethod_setter_introspect = TypeAliasType("_staticmethod_setter_introspect", _staticmethod_setter[P, [S], None], type_params=(S, P))
_staticmethod_deleter_introspect = TypeAliasType("_staticmethod_deleter_introspect", _staticmethod_deleter[[P], None], type_params=(P,))

_staticmethod_getter_cache_introspect = TypeAliasType("_staticmethod_getter_cache_introspect", _staticmethod_getter[[P], R], type_params=(R, P))
_staticmethod_setter_cache_introspect = TypeAliasType("_staticmethod_setter_cache_introspect", _staticmethod_setter[P, [S], R], type_params=(R, S, P))
_staticmethod_deleter_cache_introspect = TypeAliasType("_staticmethod_deleter_cache_introspect", _staticmethod_deleter[[P], bool], type_params=(P,))
