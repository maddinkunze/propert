from typing_extensions import Type, TypeVar, Literal, Callable, Any, Protocol, overload
from inspect import signature, isclass
from functools import cached_property

from .autoproperty import default_autoproperty, cached_autoproperty, introspected_autoproperty, introspected_cached_autoproperty
from .instanceproperty import default_instanceproperty, cached_instanceproperty, introspected_instanceproperty, introspected_cached_instanceproperty
from .classproperty import default_classproperty, cached_classproperty, introspected_classproperty, introspected_cached_classproperty
from .staticproperty import default_staticproperty, cached_staticproperty, introspected_staticproperty, introspected_cached_staticproperty
from .meta import enable_propert_setters, enable_propert_deleters, enable_propert_modifications
from .types import (
    T, R, S, _NoValue, _CacheReset,
    _automethod_getter_default, _automethod_setter_default, _automethod_deleter_default,
    _automethod_getter_introspect, _automethod_setter_introspect, _automethod_deleter_introspect,
    _automethod_getter_cache, _automethod_setter_cache, _automethod_deleter_cache,
    _automethod_getter_cache_introspect, _automethod_setter_cache_introspect, _automethod_deleter_cache_introspect,
    
    _instancemethod_getter_default, _instancemethod_setter_default, _instancemethod_deleter_default,
    _instancemethod_getter_introspect, _instancemethod_setter_introspect, _instancemethod_deleter_introspect,
    _instancemethod_getter_cache, _instancemethod_setter_cache, _instancemethod_deleter_cache,
    _instancemethod_getter_cache_introspect, _instancemethod_setter_cache_introspect, _instancemethod_deleter_cache_introspect,

    _classmethod_getter_default, _classmethod_setter_default, _classmethod_deleter_default,
    _classmethod_getter_introspect, _classmethod_setter_introspect, _classmethod_deleter_introspect,
    _classmethod_getter_cache, _classmethod_setter_cache, _classmethod_deleter_cache,
    _classmethod_getter_cache_introspect, _classmethod_setter_cache_introspect, _classmethod_deleter_cache_introspect,

    _staticmethod_getter_default, _staticmethod_setter_default, _staticmethod_deleter_default,
    _staticmethod_getter_introspect, _staticmethod_setter_introspect, _staticmethod_deleter_introspect,
    _staticmethod_getter_cache, _staticmethod_setter_cache, _staticmethod_deleter_cache,
    _staticmethod_getter_cache_introspect, _staticmethod_setter_cache_introspect, _staticmethod_deleter_cache_introspect,
)

CT = TypeVar('CT', bound=Type[Any])

class _propert_tree_node(Protocol):
    @property
    def cached(self) -> "_propert_tree_node": ...
    @property
    def introspected(self) -> "_propert_tree_node": ...
    def __call__(self, *args: Any, **kwargs: Any) -> Any: ...

class _propert_tree_root:
    def __init__(self, default: Callable[..., Any], cached: Callable[..., Any], introspected: Callable[..., Any], introspected_cached: Callable[..., Any]):
        self._default = default
        self._cached = cached
        self._introspected = introspected
        self._introspected_cached = introspected_cached
        self.introspected_cached = _propert_tree_cached_introspected(self)
        self.cached = _propert_tree_cached(self)
        self.introspected = _propert_tree_introspected(self)

    def __call__(self, *args: Any, **kwargs: Any) -> Any:
        return self._default(*args, **kwargs)

class _propert_tree_cached:
    def __init__(self, root: _propert_tree_root):
        self._root = root
        self.cached = self
        self.introspected = root.introspected_cached

    def __call__(self, *args: Any, **kwargs: Any) -> Any:
        return self._root._cached(*args, **kwargs)

class _propert_tree_introspected:
    def __init__(self, root: _propert_tree_root):
        self._root = root
        self.introspected = self
        self.cached = root.introspected_cached

    def __call__(self, *args: Any, **kwargs: Any) -> Any:
        return self._root._introspected(*args, **kwargs)

class _propert_tree_cached_introspected:
    def __init__(self, root: _propert_tree_root):
        self._root = root
        self.cached = self
        self.introspected = self

    def __call__(self, *args: Any, **kwargs: Any) -> Any:
        return self._root._introspected_cached(*args, **kwargs)

def _default_instanceproperty(getter: Any=None, setter: Any=None, deleter: Any=None, *args: Any, builtin: bool=False, **kwargs: Any) -> Any:
    if builtin:
        return property(getter, setter, deleter)
    return default_instanceproperty(getter, setter, deleter, *args, **kwargs)

def _cached_instanceproperty(getter: Any=None, *args: Any, builtin: bool=False, **kwargs: Any) -> Any:
    if builtin:
        return cached_property(getter)
    return cached_instanceproperty(getter, *args, **kwargs)

class _propert_tree:
    auto = _propert_tree_root(default_autoproperty, cached_autoproperty, introspected_autoproperty, introspected_cached_autoproperty)
    inst = _propert_tree_root(_default_instanceproperty, _cached_instanceproperty, introspected_instanceproperty, introspected_cached_instanceproperty)
    cls = _propert_tree_root(default_classproperty, cached_classproperty, introspected_classproperty, introspected_cached_classproperty)
    static = _propert_tree_root(default_staticproperty, cached_staticproperty, introspected_staticproperty, introspected_cached_staticproperty)

    @classmethod
    def determine(cls, func: Callable) -> _propert_tree_root:
        if isinstance(func, staticmethod):
            return cls.static
        if isinstance(func, classmethod):
            return cls.cls

        if not callable(func):
            raise TypeError(f"Function {func} is not callable and cannot be used with propert.")

        fsig = signature(func)

        if len(fsig.parameters) == 0:
            return cls.static

        param = next(iter(fsig.parameters.keys()))

        if param == "self":
            return cls.inst
        if param == "cls":
            return cls.cls
        if param in ("self_or_cls", "cls_or_self"):
            return cls.auto
        
        raise TypeError(f"Function {func} is not a valid method type for propert. Must be an instance, class, static, or auto method.")
        
class _propert_shorthand:
    NO_VALUE = _NoValue
    CACHE_RESET = _CacheReset

    def _create_group(self, group: _propert_tree_node, getter: Any=None, *args, cache: bool=False, introspect: bool=False, **kwargs) -> Any:
        if cache:
            group = group.cached
        if introspect:
            group = group.introspected
        if getter is not None:
            return group(getter, *args, **kwargs)
        return lambda func: group(func, *args, **kwargs)

    def _create_unknown(self, getter: Any=None, *args, **kwargs) -> Any:
        if getter is not None:
            group = _propert_tree.determine(getter)
            return self._create_group(group, getter, *args, **kwargs)
        return lambda func: self._create_unknown(func, *args, **kwargs)

    # --- autoproperty ---

    # Automethod definitions
    @overload
    def auto(self,
        getter: _automethod_getter_default[T, R],
        setter: _automethod_setter_default[T, S]|None = None,
        deleter: _automethod_deleter_default[T]|None = None,
        *,
        cache: Literal[False] = False,
        introspect: Literal[False] = False,
        check_metaclass: bool = True,
    ) -> default_autoproperty[T, R, S]:
        """Create an autoproperty"""

    @overload
    def auto(self,
        getter: _automethod_getter_cache[T, R],
        setter: _automethod_setter_cache[T, R, S]|None = None,
        deleter: _automethod_deleter_cache[T]|None = None,
        *,
        cache: Literal[True],
        cache_default: R = _NoValue,
        introspect: Literal[False] = False,
        check_metaclass: bool = True,
    ) -> cached_autoproperty[T, R, S]:
        """Create a cached autoproperty"""

    @overload
    def auto(self,
        getter: _automethod_getter_introspect[T, R, introspected_autoproperty[T, R, S]],
        setter: _automethod_setter_introspect[T, S, introspected_autoproperty[T, R, S]]|None=None,
        deleter: _automethod_deleter_introspect[T, introspected_autoproperty[T, R, S]]|None=None,
        *,
        cache: Literal[False]=False,
        introspect: Literal[True],
        check_metaclass: bool=True,
    ) -> introspected_autoproperty[T, R, S]:
        """Create an introspected autoproperty"""

    @overload
    def auto(self,
        getter: _automethod_getter_cache_introspect[T, R, introspected_cached_autoproperty[T, R, S]],
        setter: _automethod_setter_cache_introspect[T, R, S, introspected_cached_autoproperty[T, R, S]]|None=None,
        deleter: _automethod_deleter_cache_introspect[T, introspected_cached_autoproperty[T, R, S]]|None=None,
        *,
        cache: Literal[True],
        cache_default: R=_NoValue,
        introspect: Literal[True],
        check_metaclass: bool=True,
    ) -> introspected_cached_autoproperty[T, R, S]:
        """Create an introspected and cached autoproperty"""

    # Deferred definitions
    @overload
    def auto(self,
        getter: None=None,
        setter: None=None,
        deleter: None=None,
        *,
        cache: Literal[False]=False,
        introspect: Literal[False]=False,
        check_metaclass: bool=True,
    ) -> Callable[[_automethod_getter_default[T, R]], default_autoproperty[T, R, S]]: # pyright: ignore[reportInvalidTypeVarUse]
        """Return a decorator to create a autoproperty"""

    @overload
    def auto(self,
        getter: None=None,
        setter: None=None,
        deleter: None=None,
        *,
        cache: Literal[True],
        cache_default: R=_NoValue,
        introspect: Literal[False]=False,
        check_metaclass: bool=True,
    ) -> Callable[[_automethod_getter_cache[T, R]], cached_autoproperty[T, R, S]]: # pyright: ignore[reportInvalidTypeVarUse]
        """Return a decorator to create a cached autoproperty"""

    @overload
    def auto(self,
        getter: None=None,
        setter: None=None,
        deleter: None=None,
        *,
        cache: Literal[False]=False,
        introspect: Literal[True],
        check_metaclass: bool=True,
    ) -> Callable[[_automethod_getter_introspect[T, R, introspected_autoproperty[T, R, S]]], introspected_autoproperty[T, R, S]]:
        """Return a decorator to create an introspected autoproperty"""

    @overload
    def auto(self,
        getter: None=None,
        setter: None=None,
        deleter: None=None,
        *,
        cache: Literal[True],
        cache_default: R=_NoValue,
        introspect: Literal[True],
        check_metaclass: bool=True,
    ) -> Callable[[_automethod_getter_cache_introspect[T, R, introspected_cached_autoproperty[T, R, S]]], introspected_cached_autoproperty[T, R, S]]:
        """Return a decorator to create an introspected and cached autoproperty"""


    # Actual implementation
    def auto(self, *args, **kwargs):
        return self._create_group(_propert_tree.auto, *args, **kwargs)


    # -- instanceproperty ---
    # Instance method definitions
    @overload
    def inst(self,
        getter: _instancemethod_getter_default[T, R],
        setter: _instancemethod_setter_default[T, S]|None = None,
        deleter: _instancemethod_deleter_default[T]|None = None,
        *,
        builtin: Literal[False] = False,
        cache: Literal[False] = False,
        introspect: Literal[False] = False,
        check_metaclass: bool = True,
    ) -> default_instanceproperty[T, R, S]:
        """Create an instance property"""

    @overload
    def inst(self,
        getter: _instancemethod_getter_default[T, R],
        *,
        builtin: Literal[True],
        cache: Literal[False] = False,
    ) -> property:
        """Create an instance property with the builtin property type (i.e. exactly equivalent to calling `@property`)"""
    
    @overload
    def inst(self,
        getter: _instancemethod_getter_cache[T, R],
        setter: _instancemethod_setter_cache[T, R, S]|None = None,
        deleter: _instancemethod_deleter_cache[T]|None = None,
        *,
        builtin: Literal[False] = False,
        cache: Literal[True],
        cache_default: R= _NoValue,
        introspect: Literal[False] = False,
        check_metaclass: bool = True,
    ) -> cached_instanceproperty[T, R, S]:
        """Create a cached instance property"""

    @overload
    def inst(self,
        getter: _instancemethod_getter_cache[T, R],
        setter: _instancemethod_setter_cache[T, R, R]|None = None,
        deleter: _instancemethod_deleter_cache[T]|None = None,
        *,
        builtin: Literal[True],
        cache: Literal[True],
    ) -> cached_property[R]:
        """Create a cached instance property with the builtin property type (i.e. exactly equivalent to calling `@functools.cached_property`)"""
    
    @overload
    def inst(self,
        getter: _instancemethod_getter_introspect[T, R, introspected_instanceproperty[T, R, S]],
        setter: _instancemethod_setter_introspect[T, S, introspected_instanceproperty[T, R, S]]|None=None,
        deleter: _instancemethod_deleter_introspect[T, introspected_instanceproperty[T, R, S]]|None=None,
        *,
        cache: Literal[False]=False,
        introspect: Literal[True],
        check_metaclass: bool=True,
    ) -> introspected_instanceproperty[T, R, S]:
        """Create an introspected instance property"""
    
    @overload
    def inst(self,
        getter: _instancemethod_getter_cache_introspect[T, R, introspected_cached_instanceproperty[T, R, S]],
        setter: _instancemethod_setter_cache_introspect[T, R, S, introspected_cached_instanceproperty[T, R, S]]|None=None,
        deleter: _instancemethod_deleter_cache_introspect[T, introspected_cached_instanceproperty[T, R, S]]|None=None,
        *,
        cache: Literal[True],
        cache_default: R=_NoValue,
        introspect: Literal[True],
        check_metaclass: bool=True,
    ) -> introspected_cached_instanceproperty[T, R, S]:
        """Create an introspected cached instance property"""

    # Deferred definitions
    @overload
    def inst(self,
        getter: None=None,
        setter: None=None,
        deleter: None=None,
        *,
        builtin: Literal[False]=False,
        cache: Literal[False]=False,
        introspect: Literal[False]=False,
        check_metaclass: bool=True,
    ) -> Callable[[_instancemethod_getter_default[T, R]], default_instanceproperty[T, R, S]]: # pyright: ignore[reportInvalidTypeVarUse]
        """Return a decorator to create an instance property"""

    @overload
    def inst(self,
        getter: None=None,
        setter: None=None,
        deleter: None=None,
        *,
        builtin: Literal[True],
        cache: Literal[False]=False,
    ) -> Callable[[_instancemethod_getter_default[T, R]], property]:
        """Return a decorator to create an instance property with the builtin property type (i.e. exactly equivalent to calling `@property`)"""

    @overload
    def inst(self,
        getter: None=None,
        setter: None=None,
        deleter: None=None,
        *,
        builtin: Literal[False]=False,
        cache: Literal[True],
        cache_default: R=_NoValue,
        introspect: Literal[False]=False,
        check_metaclass: bool=True,
    ) -> Callable[[_instancemethod_getter_cache[T, R]], cached_instanceproperty[T, R, S]]: # pyright: ignore[reportInvalidTypeVarUse]
        """Return a decorator to create a cached instance property"""

    @overload
    def inst(self,
        getter: None=None,
        *,
        builtin: Literal[True],
        cache: Literal[True],
    ) -> Callable[[_instancemethod_getter_cache[T, R]], cached_property[R]]:
        """Return a decorator to create a cached instance property with the builtin property type (i.e. exactly equivalent to calling `@functools.cached_property`)"""

    @overload
    def inst(self,
        getter: None=None,
        setter: None=None,
        deleter: None=None,
        *,
        cache: Literal[False]=False,
        introspect: Literal[True],
        check_metaclass: bool=True,
    ) -> Callable[[_instancemethod_getter_introspect[T, R, introspected_instanceproperty[T, R, S]]], introspected_instanceproperty[T, R, S]]:
        """Return a decorator to create an introspected instance property"""

    @overload
    def inst(self,
        getter: None=None,
        setter: None=None,
        deleter: None=None,
        *,
        cache: Literal[True],
        cache_default: R=_NoValue,
        introspect: Literal[True],
        check_metaclass: bool=True,
    ) -> Callable[[_instancemethod_getter_cache_introspect[T, R, introspected_cached_instanceproperty[T, R, S]]], introspected_cached_instanceproperty[T, R, S]]:
        """Return a decorator to create an introspected and cached instance property"""
    
    
    # Actual implementation
    def inst(self, *args, **kwargs):
        return self._create_group(_propert_tree.inst, *args, **kwargs)



    # --- classproperty ---

    # Classmethod definitions
    @overload
    def cls(self,
        getter: _classmethod_getter_default[T, R],
        setter: _classmethod_setter_default[T, S]|None = None,
        deleter: _classmethod_deleter_default[T]|None = None,
        *,
        cache: Literal[False] = False,
        introspect: Literal[False] = False,
        check_metaclass: bool = True,
    ) -> default_classproperty[T, R, S]:
        """Create a classproperty"""

    @overload
    def cls(self,
        getter: _classmethod_getter_cache[T, R],
        setter: _classmethod_setter_cache[T, R, S]|None = None,
        deleter: _classmethod_deleter_cache[T]|None = None,
        *,
        cache: Literal[True],
        cache_default: R= _NoValue,
        introspect: Literal[False] = False,
        check_metaclass: bool = True,
    ) -> cached_classproperty[T, R, S]:
        """Create a cached classproperty"""

    @overload
    def cls(self,
        getter: _classmethod_getter_introspect[T, R, introspected_classproperty[T, R, S]],
        setter: _classmethod_setter_introspect[T, S, introspected_classproperty[T, R, S]]|None=None,
        deleter: _classmethod_deleter_introspect[T, introspected_classproperty[T, R, S]]|None=None,
        *,
        cache: Literal[False]=False,
        introspect: Literal[True],
        check_metaclass: bool=True,
    ) -> introspected_classproperty[T, R, S]:
        """Create an introspected classproperty"""

    @overload
    def cls(self,
        getter: _classmethod_getter_cache_introspect[T, R, introspected_cached_classproperty[T, R, S]],
        setter: _classmethod_setter_cache_introspect[T, R, S, introspected_cached_classproperty[T, R, S]]|None=None,
        deleter: _classmethod_deleter_cache_introspect[T, introspected_cached_classproperty[T, R, S]]|None=None,
        *,
        cache: Literal[True],
        cache_default: R=_NoValue,
        introspect: Literal[True],
        check_metaclass: bool=True,
    ) -> introspected_cached_classproperty[T, R, S]:
        """Create an introspected cached classproperty"""

    # Deferred definitions
    @overload
    def cls(self,
        getter: None=None,
        setter: None=None,
        deleter: None=None,
        *,
        cache: Literal[False]=False,
        introspect: Literal[False]=False,
        check_metaclass: bool=True,
    ) -> Callable[[_classmethod_getter_default[T, R]|_instancemethod_getter_default[T, R]], default_classproperty[T, R, S]]: # pyright: ignore[reportInvalidTypeVarUse]
        """Return a decorator to create a classproperty"""

    @overload
    def cls(self,
        getter: None=None,
        setter: None=None,
        deleter: None=None,
        *,
        cache: Literal[True],
        cache_default: R=_NoValue,
        introspect: Literal[False]=False,
        check_metaclass: bool=True,
    ) -> Callable[[_classmethod_getter_cache[T, R]|_instancemethod_getter_cache[T, R]], cached_classproperty[T, R, S]]: # pyright: ignore[reportInvalidTypeVarUse]
        """Return a decorator to create a cached classproperty"""

    @overload
    def cls(self,
        getter: None=None,
        setter: None=None,
        deleter: None=None,
        *,
        cache: Literal[False]=False,
        introspect: Literal[True],
        check_metaclass: bool=True,
    ) -> Callable[[_classmethod_getter_introspect[T, R, introspected_classproperty[T, R, S]]|_instancemethod_getter_introspect[T, R, introspected_classproperty[T, R, S]]], introspected_classproperty[T, R, S]]:
        """Return a decorator to create an introspected classproperty"""

    @overload
    def cls(self,
        getter: None=None,
        setter: None=None,
        deleter: None=None,
        *,
        cache: Literal[True],
        cache_default: R=_NoValue,
        introspect: Literal[True],
        check_metaclass: bool=True,
    ) -> Callable[[_classmethod_getter_cache_introspect[T, R, introspected_cached_classproperty[T, R, S]]|_instancemethod_getter_cache_introspect[T, R, introspected_cached_classproperty[T, R, S]]], introspected_cached_classproperty[T, R, S]]:
        """Return a decorator to create an introspected cached classproperty"""

    # Actual implementation
    def cls(self, *args: Any, **kwargs: Any) -> Any:
        return self._create_group(_propert_tree.cls, *args, **kwargs)


    # --- staticproperty ---

    @overload
    def static(self,
        getter: _staticmethod_getter_default[R],
        setter: _staticmethod_setter_default[S]|None = None,
        deleter: _staticmethod_deleter_default|None = None,
        *,
        cache: Literal[False] = False,
        introspect: Literal[False] = False,
        check_metaclass: bool = True,
    ) -> default_staticproperty[R, S]: ...

    @overload
    def static(self,
        getter: _staticmethod_getter_cache[R],
        setter: _staticmethod_setter_cache[R, S]|None = None,
        deleter: _staticmethod_deleter_cache|None = None,
        *,
        cache: Literal[True],
        cache_default: R= _NoValue,
        introspect: Literal[False] = False,
        check_metaclass: bool = True,
    ) -> cached_staticproperty[R, S]: ...

    @overload
    def static(self,
        getter: _staticmethod_getter_introspect[R, introspected_staticproperty[R, S]],
        setter: _staticmethod_setter_introspect[S, introspected_staticproperty[R, S]]|None = None,
        deleter: _staticmethod_deleter_introspect[introspected_staticproperty[R, S]]|None = None,
        *,
        cache: Literal[False] = False,
        introspect: Literal[True],
        check_metaclass: bool = True,
    ) -> introspected_staticproperty[R, S]: ...

    @overload
    def static(self,
        getter: _staticmethod_getter_cache_introspect[R, introspected_cached_staticproperty[R, S]],
        setter: _staticmethod_setter_cache_introspect[R, S, introspected_cached_staticproperty[R, S]]|None = None,
        deleter: _staticmethod_deleter_cache_introspect[introspected_cached_staticproperty[R, S]]|None = None,
        *,
        cache: Literal[True],
        cache_default: R= _NoValue,
        introspect: Literal[True],
        check_metaclass: bool = True,
    ) -> introspected_cached_staticproperty[R, S]: ...

    @overload
    def static(self,
        getter: None = None,
        setter: None = None,
        deleter: None = None,
        *,
        cache: Literal[False] = False,
        introspect: Literal[False] = False,
        check_metaclass: bool = True,
    ) -> Callable[[_staticmethod_getter_default[R]], default_staticproperty[R, S]]: ... # pyright: ignore[reportInvalidTypeVarUse]

    @overload
    def static(self,
        getter: None = None,
        setter: None = None,
        deleter: None = None,
        *,
        cache: Literal[True],
        cache_default: R= _NoValue,
        introspect: Literal[False] = False,
        check_metaclass: bool = True,
    ) -> Callable[[_staticmethod_getter_cache[R]], cached_staticproperty[R, S]]: ... # pyright: ignore[reportInvalidTypeVarUse]

    @overload
    def static(self,
        getter: None = None,
        setter: None = None,
        deleter: None = None,
        *,
        cache: Literal[False] = False,
        introspect: Literal[True],
        check_metaclass: bool = True,
    ) -> Callable[[_staticmethod_getter_introspect[R, introspected_staticproperty[R, S]]], introspected_staticproperty[R, S]]: ...

    @overload
    def static(self,
        getter: None = None,
        setter: None = None,
        deleter: None = None,
        *,
        cache: Literal[True],
        cache_default: R= _NoValue,
        introspect: Literal[True],
        check_metaclass: bool = True,
    ) -> Callable[[_staticmethod_getter_cache_introspect[R, introspected_cached_staticproperty[R, S]]], introspected_cached_staticproperty[R, S]]: ...

    def static(self, *args: Any, **kwargs: Any) -> Any:
        return self._create_group(_propert_tree.static, *args, **kwargs)


    # --- implicit call ---

    # Direct autoproperty creation
    @overload
    def __call__(self,
        getter: _automethod_getter_default[T, R],
        setter: _automethod_setter_default[T, S]|None = None,
        deleter: _automethod_deleter_default[T]|None = None,
        *,
        cache: Literal[False] = False,
        introspect: Literal[False] = False,
        check_metaclass: bool = True,
    ) -> default_autoproperty[T, R, S]: ...

    @overload
    def __call__(self,
        getter: _automethod_getter_cache[T, R],
        setter: _automethod_setter_cache[T, R, S]|None = None,
        deleter: _automethod_deleter_cache[T]|None = None,
        *,
        cache: Literal[True],
        cache_default: R= _NoValue,
        introspect: Literal[False] = False,
        check_metaclass: bool = True,
    ) -> cached_autoproperty[T, R, S]: ...

    @overload
    def __call__(self,
        getter: _automethod_getter_introspect[T, R, introspected_autoproperty[T, R, S]],
        setter: _automethod_setter_introspect[T, S, introspected_autoproperty[T, R, S]]|None = None,
        deleter: _automethod_deleter_introspect[T, introspected_autoproperty[T, R, S]]|None = None,
        *,
        cache: Literal[False] = False,
        introspect: Literal[True],
        check_metaclass: bool = True,
    ) -> introspected_autoproperty[T, R, S]: ...

    @overload
    def __call__(self,
        getter: _automethod_getter_cache_introspect[T, R, introspected_cached_autoproperty[T, R, S]],
        setter: _automethod_setter_cache_introspect[T, R, S, introspected_cached_autoproperty[T, R, S]]|None = None,
        deleter: _automethod_deleter_cache_introspect[T, introspected_cached_autoproperty[T, R, S]]|None = None,
        *,
        cache: Literal[True],
        cache_default: R= _NoValue,
        introspect: Literal[True],
        check_metaclass: bool = True,
    ) -> introspected_cached_autoproperty[T, R, S]: ...

    # Direct instanceproperty creation
    @overload
    def __call__(self,
        getter: _instancemethod_getter_default[T, R],
        setter: _instancemethod_setter_default[T, S]|None = None,
        deleter: _instancemethod_deleter_default[T]|None = None,
        *,
        builtin: Literal[False] = False,
        cache: Literal[False] = False,
        introspect: Literal[False] = False,
        check_metaclass: bool = True,
    ) -> default_instanceproperty[T, R, S]: ...

    @overload
    def __call__(self,
        getter: _instancemethod_getter_default[T, R],
        setter: _instancemethod_setter_default[T, S]|None = None,
        deleter: _instancemethod_deleter_default[T]|None = None,
        *,
        builtin: Literal[True],
        cache: Literal[False] = False,
    ) -> property: ...

    @overload
    def __call__(self,
        getter: _instancemethod_getter_cache[T, R],
        setter: _instancemethod_setter_cache[T, R, S]|None = None,
        deleter: _instancemethod_deleter_cache[T]|None = None,
        *,
        cache: Literal[True],
        cache_default: R= _NoValue,
        introspect: Literal[False] = False,
        check_metaclass: bool = True,
    ) -> cached_instanceproperty[T, R, S]: ...

    @overload
    def __call__(self,
        getter: _instancemethod_getter_default[T, R],
        *,
        builtin: Literal[True],
        cache: Literal[True],
    ) -> cached_property: ...

    @overload
    def __call__(self,
        getter: _instancemethod_getter_introspect[T, R, introspected_instanceproperty[T, R, S]],
        setter: _instancemethod_setter_introspect[T, S, introspected_instanceproperty[T, R, S]]|None = None,
        deleter: _instancemethod_deleter_introspect[T, introspected_instanceproperty[T, R, S]]|None = None,
        *,
        cache: Literal[False] = False,
        introspect: Literal[True],
        check_metaclass: bool = True,
    ) -> introspected_instanceproperty[T, R, S]: ...

    @overload
    def __call__(self,
        getter: _instancemethod_getter_cache_introspect[T, R, introspected_cached_instanceproperty[T, R, S]],
        setter: _instancemethod_setter_cache_introspect[T, R, S, introspected_cached_instanceproperty[T, R, S]]|None = None,
        deleter: _instancemethod_deleter_cache_introspect[T, introspected_cached_instanceproperty[T, R, S]]|None = None,
        *,
        cache: Literal[True],
        cache_default: R= _NoValue,
        introspect: Literal[True],
        check_metaclass: bool = True,
    ) -> introspected_cached_instanceproperty[T, R, S]: ...

    # Direct classproperty creation
    @overload
    def __call__(self,
        getter: _classmethod_getter_default[T, R],
        setter: _classmethod_setter_default[T, S]|None = None,
        deleter: _classmethod_deleter_default[T]|None = None,
        *,
        cache: Literal[False] = False,
        introspect: Literal[False] = False,
        check_metaclass: bool = True,
    ) -> default_classproperty[T, R, S]: ...

    @overload
    def __call__(self,
        getter: _classmethod_getter_cache[T, R],
        setter: _classmethod_setter_cache[T, R, S]|None = None,
        deleter: _classmethod_deleter_cache[T]|None = None,
        *,
        cache: Literal[True],
        cache_default: R= _NoValue,
        introspect: Literal[False] = False,
        check_metaclass: bool = True,
    ) -> cached_classproperty[T, R, S]: ...

    @overload
    def __call__(self,
        getter: _classmethod_getter_introspect[T, R, introspected_classproperty[T, R, S]],
        setter: _classmethod_setter_introspect[T, S, introspected_classproperty[T, R, S]]|None = None,
        deleter: _classmethod_deleter_introspect[T, introspected_classproperty[T, R, S]]|None = None,
        *,
        cache: Literal[False] = False,
        introspect: Literal[True],
        check_metaclass: bool = True,
    ) -> introspected_classproperty[T, R, S]: ...

    @overload
    def __call__(self,
        getter: _classmethod_getter_cache_introspect[T, R, introspected_cached_classproperty[T, R, S]],
        setter: _classmethod_setter_cache_introspect[T, R, S, introspected_cached_classproperty[T, R, S]]|None = None,
        deleter: _classmethod_deleter_cache_introspect[T, introspected_cached_classproperty[T, R, S]]|None = None,
        *,
        cache: Literal[True],
        cache_default: R= _NoValue,
        introspect: Literal[True],
        check_metaclass: bool = True,
    ) -> introspected_cached_classproperty[T, R, S]: ...

    # Direct staticproperty creation
    @overload
    def __call__(self,
        getter: _staticmethod_getter_default[R],
        setter: _staticmethod_setter_default[S]|None = None,
        deleter: _staticmethod_deleter_default|None = None,
        *,
        cache: Literal[False] = False,
        introspect: Literal[False] = False,
        check_metaclass: bool = True,
    ) -> default_staticproperty[R, S]: ...

    @overload
    def __call__(self,
        getter: _staticmethod_getter_cache[R],
        setter: _staticmethod_setter_cache[R, S]|None = None,
        deleter: _staticmethod_deleter_cache|None = None,
        *,
        cache: Literal[True],
        cache_default: R= _NoValue,
        introspect: Literal[False] = False,
        check_metaclass: bool = True,
    ) -> cached_staticproperty[R, S]: ...

    @overload
    def __call__(self,
        getter: _staticmethod_getter_introspect[R, introspected_staticproperty[R, S]],
        setter: _staticmethod_setter_introspect[S, introspected_staticproperty[R, S]]|None = None,
        deleter: _staticmethod_deleter_introspect[introspected_staticproperty[R, S]]|None = None,
        *,
        cache: Literal[False] = False,
        introspect: Literal[True],
        check_metaclass: bool = True,
    ) -> introspected_staticproperty[R, S]: ...

    @overload
    def __call__(self,
        getter: _staticmethod_getter_cache_introspect[R, introspected_cached_staticproperty[R, S]],
        setter: _staticmethod_setter_cache_introspect[R, S, introspected_cached_staticproperty[R, S]]|None = None,
        deleter: _staticmethod_deleter_cache_introspect[introspected_cached_staticproperty[R, S]]|None = None,
        *,
        cache: Literal[True],
        cache_default: R= _NoValue,
        introspect: Literal[True],
        check_metaclass: bool = True,
    ) -> introspected_cached_staticproperty[R, S]: ...

    # Deferred autoproperty definitions
    @overload
    def __call__(self,
        getter: None = None,
        *,
        setter: _automethod_setter_default[T, S],
        deleter: _automethod_deleter_default[T]|None = None,
        cache: Literal[False] = False,
        introspect: Literal[False] = False,
        check_metaclass: bool = True,
    ) -> Callable[[_automethod_getter_default[T, R]], default_autoproperty[T, R, S]]: ...

    @overload
    def __call__(self,
        getter: None = None,
        *,
        setter: _automethod_setter_default[T, S]|None = None,
        deleter: _automethod_deleter_default[T],
        cache: Literal[False] = False,
        introspect: Literal[False] = False,
        check_metaclass: bool = True,
    ) -> Callable[[_automethod_getter_default[T, R]], default_autoproperty[T, R, S]]: ...

    @overload
    def __call__(self,
        getter: None=None,
        *,
        setter: _automethod_setter_cache[T, R, S],
        deleter: _automethod_deleter_cache[T]|None = None,
        cache: Literal[True],
        cache_default: R= _NoValue,
        introspect: Literal[False] = False,
        check_metaclass: bool = True,
    ) -> Callable[[_automethod_getter_cache[T, R]], cached_autoproperty[T, R, S]]: ...

    @overload
    def __call__(self,
        getter: None=None,
        *,
        setter: _automethod_setter_cache[T, R, S]|None=None,
        deleter: _automethod_deleter_cache[T],
        cache: Literal[True],
        cache_default: R= _NoValue,
        introspect: Literal[False] = False,
        check_metaclass: bool = True,
    ) -> Callable[[_automethod_getter_cache[T, R]], cached_autoproperty[T, R, S]]: ...

    @overload
    def __call__(self,
        getter: None=None,
        *,
        setter: _automethod_setter_introspect[T, S, introspected_autoproperty[T, R, S]],
        deleter: _automethod_deleter_introspect[T, introspected_autoproperty[T, R, S]]|None = None,
        cache: Literal[False] = False,
        introspect: Literal[True],
        check_metaclass: bool = True,
    ) -> Callable[[_automethod_getter_introspect[T, R, introspected_autoproperty[T, R, S]]], introspected_autoproperty[T, R, S]]: ...

    @overload
    def __call__(self,
        getter: None=None,
        *,
        setter: _automethod_setter_introspect[T, S, introspected_autoproperty[T, R, S]]|None = None,
        deleter: _automethod_deleter_introspect[T, introspected_autoproperty[T, R, S]],
        cache: Literal[False] = False,
        introspect: Literal[True],
        check_metaclass: bool = True,
    ) -> Callable[[_automethod_getter_introspect[T, R, introspected_autoproperty[T, R, S]]], introspected_autoproperty[T, R, S]]: ...

    @overload
    def __call__(self,
        getter: None=None,
        *,
        setter: _automethod_setter_cache_introspect[T, R, S, introspected_cached_autoproperty[T, R, S]],
        deleter: _automethod_deleter_cache_introspect[T, introspected_cached_autoproperty[T, R, S]]|None = None,
        cache: Literal[True],
        cache_default: R= _NoValue,
        introspect: Literal[True],
        check_metaclass: bool = True,
    ) -> Callable[[_automethod_getter_cache_introspect[T, R, introspected_cached_autoproperty[T, R, S]]], introspected_cached_autoproperty[T, R, S]]: ...

    @overload
    def __call__(self,
        getter: None=None,
        *,
        setter: _automethod_setter_cache_introspect[T, R, S, introspected_cached_autoproperty[T, R, S]]|None = None,
        deleter: _automethod_deleter_cache_introspect[T, introspected_cached_autoproperty[T, R, S]],
        cache: Literal[True],
        cache_default: R= _NoValue,
        introspect: Literal[True],
        check_metaclass: bool = True,
    ) -> Callable[[_automethod_getter_cache_introspect[T, R, introspected_cached_autoproperty[T, R, S]]], introspected_cached_autoproperty[T, R, S]]: ...

    # Deferred instanceproperty definitions
    @overload
    def __call__(self,
        getter: None=None,
        *,
        setter: _instancemethod_setter_default[T, S],
        deleter: _instancemethod_deleter_default[T]|None = None,
        builtin: Literal[False] = False,
        cache: Literal[False] = False,
        introspect: Literal[False] = False,
        check_metaclass: bool = True,
    ) -> Callable[[_instancemethod_getter_default[T, R]], default_instanceproperty[T, R, S]]: ...

    @overload
    def __call__(self,
        getter: None=None,
        *,
        setter: _instancemethod_setter_default[T, S],
        deleter: _instancemethod_deleter_default[T]|None = None,
        builtin: Literal[True],
        cache: Literal[False] = False,
    ) -> Callable[[_instancemethod_getter_default[T, R]], property]: ...

    @overload
    def __call__(self,
        getter: None=None,
        *,
        setter: _instancemethod_setter_default[T, S]|None = None,
        deleter: _instancemethod_deleter_default[T],
        builtin: Literal[False] = False,
        cache: Literal[False] = False,
        introspect: Literal[False] = False,
        check_metaclass: bool = True,
    ) -> Callable[[_instancemethod_getter_default[T, R]], default_instanceproperty[T, R, S]]: ...

    @overload
    def __call__(self,
        getter: None=None,
        *,
        builtin: Literal[True],
        cache: Literal[True],
    ) -> Callable[[_instancemethod_getter_default[T, R]], cached_property[R]]: ...

    @overload
    def __call__(self,
        getter: None=None,
        *,
        setter: _instancemethod_setter_cache[T, R, S],
        deleter: _instancemethod_deleter_cache[T]|None = None,
        cache: Literal[True],
        cache_default: R= _NoValue,
        introspect: Literal[False] = False,
        check_metaclass: bool = True,
    ) -> Callable[[_instancemethod_getter_cache[T, R]], cached_instanceproperty[T, R, S]]: ...

    @overload
    def __call__(self,
        getter: None=None,
        *,
        setter: _instancemethod_setter_cache[T, R, S]|None = None,
        deleter: _instancemethod_deleter_cache[T],
        cache: Literal[True],
        cache_default: R= _NoValue,
        introspect: Literal[False] = False,
        check_metaclass: bool = True,
    ) -> Callable[[_instancemethod_getter_cache[T, R]], cached_instanceproperty[T, R, S]]: ...

    @overload
    def __call__(self,
        getter: None=None,
        *,
        setter: _instancemethod_setter_introspect[T, S, introspected_instanceproperty[T, R, S]],
        deleter: _instancemethod_deleter_introspect[T, introspected_instanceproperty[T, R, S]]|None = None,
        cache: Literal[False] = False,
        introspect: Literal[True],
        check_metaclass: bool = True,
    ) -> Callable[[_instancemethod_getter_introspect[T, R, introspected_instanceproperty[T, R, S]]], introspected_instanceproperty[T, R, S]]: ...

    @overload
    def __call__(self,
        getter: None=None,
        *,
        setter: _instancemethod_setter_introspect[T, S, introspected_instanceproperty[T, R, S]]|None = None,
        deleter: _instancemethod_deleter_introspect[T, introspected_instanceproperty[T, R, S]],
        cache: Literal[False] = False,
        introspect: Literal[True],
        check_metaclass: bool = True,
    ) -> Callable[[_instancemethod_getter_introspect[T, R, introspected_instanceproperty[T, R, S]]], introspected_instanceproperty[T, R, S]]: ...

    @overload
    def __call__(self,
        getter: None=None,
        *,
        setter: _instancemethod_setter_cache_introspect[T, R, S, introspected_cached_instanceproperty[T, R, S]],
        deleter: _instancemethod_deleter_cache_introspect[T, introspected_cached_instanceproperty[T, R, S]]|None = None,
        cache: Literal[True],
        cache_default: R= _NoValue,
        introspect: Literal[True],
        check_metaclass: bool = True,
    ) -> Callable[[_instancemethod_getter_cache_introspect[T, R, introspected_cached_instanceproperty[T, R, S]]], introspected_cached_instanceproperty[T, R, S]]: ...

    @overload
    def __call__(self,
        getter: None=None,
        *,
        setter: _instancemethod_setter_cache_introspect[T, R, S, introspected_cached_instanceproperty[T, R, S]]|None = None,
        deleter: _instancemethod_deleter_cache_introspect[T, introspected_cached_instanceproperty[T, R, S]],
        cache: Literal[True],
        cache_default: R= _NoValue,
        introspect: Literal[True],
        check_metaclass: bool = True,
    ) -> Callable[[_instancemethod_getter_cache_introspect[T, R, introspected_cached_instanceproperty[T, R, S]]], introspected_cached_instanceproperty[T, R, S]]: ...

    # Deferred classproperty definitions
    @overload
    def __call__(self,
        getter: None = None,
        *,
        setter: _classmethod_setter_default[T, S],
        deleter: _classmethod_deleter_default[T]|None = None,
        cache: Literal[False] = False,
        introspect: Literal[False] = False,
        check_metaclass: bool = True,
    ) -> Callable[[_classmethod_getter_default[T, R]], default_classproperty[T, R, S]]: ...

    @overload
    def __call__(self,
        getter: None = None,
        *,
        setter: _classmethod_setter_default[T, S]|None = None,
        deleter: _classmethod_deleter_default[T],
        cache: Literal[False] = False,
        introspect: Literal[False] = False,
        check_metaclass: bool = True,
    ) -> Callable[[_classmethod_getter_default[T, R]], default_classproperty[T, R, S]]: ...

    @overload
    def __call__(self,
        getter: None=None,
        *,
        setter: _classmethod_setter_cache[T, R, S],
        deleter: _classmethod_deleter_cache[T]|None = None,
        cache: Literal[True],
        cache_default: R= _NoValue,
        introspect: Literal[False] = False,
        check_metaclass: bool = True,
    ) -> Callable[[_classmethod_getter_cache[T, R]], cached_classproperty[T, R, S]]: ...

    @overload
    def __call__(self,
        getter: None=None,
        *,
        setter: _classmethod_setter_cache[T, R, S]|None = None,
        deleter: _classmethod_deleter_cache[T],
        cache: Literal[True],
        cache_default: R= _NoValue,
        introspect: Literal[False] = False,
        check_metaclass: bool = True,
    ) -> Callable[[_classmethod_getter_cache[T, R]], cached_classproperty[T, R, S]]: ...

    @overload
    def __call__(self,
        getter: None=None,
        *,
        setter: _classmethod_setter_introspect[T, S, introspected_classproperty[T, R, S]],
        deleter: _classmethod_deleter_introspect[T, introspected_classproperty[T, R, S]]|None = None,
        cache: Literal[False] = False,
        introspect: Literal[True],
        check_metaclass: bool = True,
    ) -> Callable[[_classmethod_getter_introspect[T, R, introspected_classproperty[T, R, S]]], introspected_classproperty[T, R, S]]: ...

    @overload
    def __call__(self,
        getter: None=None,
        *,
        setter: _classmethod_setter_introspect[T, S, introspected_classproperty[T, R, S]]|None = None,
        deleter: _classmethod_deleter_introspect[T, introspected_classproperty[T, R, S]],
        cache: Literal[False] = False,
        introspect: Literal[True],
        check_metaclass: bool = True,
    ) -> Callable[[_classmethod_getter_introspect[T, R, introspected_classproperty[T, R, S]]], introspected_classproperty[T, R, S]]: ...

    @overload
    def __call__(self,
        getter: None=None,
        *,
        setter: _classmethod_setter_cache_introspect[T, R, S, introspected_cached_classproperty[T, R, S]],
        deleter: _classmethod_deleter_cache_introspect[T, introspected_cached_classproperty[T, R, S]]|None = None,
        cache: Literal[True],
        cache_default: R= _NoValue,
        introspect: Literal[True],
        check_metaclass: bool = True,
    ) -> Callable[[_classmethod_getter_cache_introspect[T, R, introspected_cached_classproperty[T, R, S]]], introspected_cached_classproperty[T, R, S]]: ...

    @overload
    def __call__(self,
        getter: None=None,
        *,
        setter: _classmethod_setter_cache_introspect[T, R, S, introspected_cached_classproperty[T, R, S]]|None = None,
        deleter: _classmethod_deleter_cache_introspect[T, introspected_cached_classproperty[T, R, S]],
        cache: Literal[True],
        cache_default: R= _NoValue,
        introspect: Literal[True],
        check_metaclass: bool = True,
    ) -> Callable[[_classmethod_getter_cache_introspect[T, R, introspected_cached_classproperty[T, R, S]]], introspected_cached_classproperty[T, R, S]]: ...

    # Deferred staticproperty definitions
    @overload
    def __call__(self,
        getter: None = None,
        *,
        setter: _staticmethod_setter_default[S],
        deleter: _staticmethod_deleter_default|None = None,
        cache: Literal[False] = False,
        introspect: Literal[False] = False,
        check_metaclass: bool = True,
    ) -> Callable[[_staticmethod_getter_default[R]], default_staticproperty[R, S]]: ...

    @overload
    def __call__(self,
        getter: None = None,
        *,
        setter: _staticmethod_setter_default[S]|None = None,
        deleter: _staticmethod_deleter_default,
        cache: Literal[False] = False,
        introspect: Literal[False] = False,
        check_metaclass: bool = True,
    ) -> Callable[[_staticmethod_getter_default[R]], default_staticproperty[R, S]]: ...

    @overload
    def __call__(self,
        getter: None=None,
        *,
        setter: _staticmethod_setter_cache[R, S],
        deleter: _staticmethod_deleter_cache|None = None,
        cache: Literal[True],
        cache_default: R= _NoValue,
        introspect: Literal[False] = False,
        check_metaclass: bool = True,
    ) -> Callable[[_staticmethod_getter_cache[R]], cached_staticproperty[R, S]]: ...

    @overload
    def __call__(self,
        getter: None=None,
        *,
        setter: _staticmethod_setter_cache[R, S]|None = None,
        deleter: _staticmethod_deleter_cache,
        cache: Literal[True],
        cache_default: R= _NoValue,
        introspect: Literal[False] = False,
        check_metaclass: bool = True,
    ) -> Callable[[_staticmethod_getter_cache[R]], cached_staticproperty[R, S]]: ...

    @overload
    def __call__(self,
        getter: None=None,
        *,
        setter: _staticmethod_setter_introspect[S, introspected_staticproperty[R, S]],
        deleter: _staticmethod_deleter_introspect[introspected_staticproperty[R, S]]|None = None,
        cache: Literal[False] = False,
        introspect: Literal[True],
        check_metaclass: bool = True,
    ) -> Callable[[_staticmethod_getter_introspect[R, introspected_staticproperty[R, S]]], introspected_staticproperty[R, S]]: ...

    @overload
    def __call__(self,
        getter: None=None,
        *,
        setter: _staticmethod_setter_introspect[S, introspected_staticproperty[R, S]]|None = None,
        deleter: _staticmethod_deleter_introspect[introspected_staticproperty[R, S]],
        cache: Literal[False] = False,
        introspect: Literal[True],
        check_metaclass: bool = True,
    ) -> Callable[[_staticmethod_getter_introspect[R, introspected_staticproperty[R, S]]], introspected_staticproperty[R, S]]: ...

    @overload
    def __call__(self,
        getter: None=None,
        *,
        setter: _staticmethod_setter_cache_introspect[R, S, introspected_cached_staticproperty[R, S]],
        deleter: _staticmethod_deleter_cache_introspect[introspected_cached_staticproperty[R, S]]|None = None,
        cache: Literal[True],
        cache_default: R= _NoValue,
        introspect: Literal[True],
        check_metaclass: bool = True,
    ) -> Callable[[_staticmethod_getter_cache_introspect[R, introspected_cached_staticproperty[R, S]]], introspected_cached_staticproperty[R, S]]: ...

    @overload
    def __call__(self,
        getter: None=None,
        *,
        setter: _staticmethod_setter_cache_introspect[R, S, introspected_cached_staticproperty[R, S]]|None = None,
        deleter: _staticmethod_deleter_cache_introspect[introspected_cached_staticproperty[R, S]],
        cache: Literal[True],
        cache_default: R= _NoValue,
        introspect: Literal[True],
        check_metaclass: bool = True,
    ) -> Callable[[_staticmethod_getter_cache_introspect[R, introspected_cached_staticproperty[R, S]]], introspected_cached_staticproperty[R, S]]: ...

    # Deferred definitions for all property types
    @overload
    def __call__(self,
        getter: None = None,
        setter: None = None,
        deleter: None = None,
        *,
        cache: Literal[False] = False,
        introspect: Literal[False] = False,
        check_metaclass: bool = True,
    ) -> (
        Callable[[_automethod_getter_default[T, R]], default_autoproperty[T, R, S]] |
        Callable[[_instancemethod_getter_default[T, R]], default_instanceproperty[T, R, S]] |
        Callable[[_classmethod_getter_default[T, R]], default_classproperty[T, R, S]] |
        Callable[[_staticmethod_getter_default[R]], default_staticproperty[R, S]]
    ): ...

    @overload
    def __call__(self,
        getter: None = None,
        setter: None = None,
        deleter: None = None,
        *,
        cache: Literal[True],
        cache_default: R= _NoValue,
        introspect: Literal[False] = False,
        check_metaclass: bool = True,
    ) -> (
        Callable[[_automethod_getter_cache[T, R]], cached_autoproperty[T, R, S]] |
        Callable[[_instancemethod_getter_cache[T, R]], cached_instanceproperty[T, R, S]] |
        Callable[[_classmethod_getter_cache[T, R]], cached_classproperty[T, R, S]] |
        Callable[[_staticmethod_getter_cache[R]], cached_staticproperty[R, S]]
    ): ...

    @overload
    def __call__(self,
        getter: None = None,
        setter: None = None,
        deleter: None = None,
        *,
        cache: Literal[False] = False,
        introspect: Literal[True],
        check_metaclass: bool = True,
    ) -> (
        Callable[[_automethod_getter_introspect[T, R, introspected_autoproperty[T, R, S]]], introspected_autoproperty[T, R, S]] |
        Callable[[_instancemethod_getter_introspect[T, R, introspected_instanceproperty[T, R, S]]], introspected_instanceproperty[T, R, S]] |
        Callable[[_classmethod_getter_introspect[T, R, introspected_classproperty[T, R, S]]], introspected_classproperty[T, R, S]] |
        Callable[[_staticmethod_getter_introspect[R, introspected_staticproperty[R, S]]], introspected_staticproperty[R, S]]
    ): ...

    @overload
    def __call__(self,
        getter: None = None,
        setter: None = None,
        deleter: None = None,
        *,
        cache: Literal[True],
        cache_default: R= _NoValue,
        introspect: Literal[True],
        check_metaclass: bool = True,
    ) -> (
        Callable[[_automethod_getter_cache_introspect[T, R, introspected_cached_autoproperty[T, R, S]]], introspected_cached_autoproperty[T, R, S]] |
        Callable[[_instancemethod_getter_cache_introspect[T, R, introspected_cached_instanceproperty[T, R, S]]], introspected_cached_instanceproperty[T, R, S]] |
        Callable[[_classmethod_getter_cache_introspect[T, R, introspected_cached_classproperty[T, R, S]]], introspected_cached_classproperty[T, R, S]] |
        Callable[[_staticmethod_getter_cache_introspect[R, introspected_cached_staticproperty[R, S]]], introspected_cached_staticproperty[R, S]]
    ): ...

    @overload
    def __call__(self,
        getter: CT,
    ) -> CT: ...

    def __call__(self, getter: Any=None, *args: Any, **kwargs: Any) -> Any:
        if isclass(getter):
            return enable_propert_modifications(getter)
        return self._create_unknown(getter, *args, **kwargs)

    # --- cached ---

    # Direct property creation
    @overload
    def cached(self,
        getter: _automethod_getter_cache[T, R],
        setter: _automethod_setter_cache[T, R, S]|None = None,
        deleter: _automethod_deleter_cache[T]|None = None,
        *,
        cache_default: R= _NoValue,
        introspect: Literal[False] = False,
        check_metaclass: bool = True,
    ) -> cached_autoproperty[T, R, S]: ...

    @overload
    def cached(self,
        getter: _automethod_getter_cache_introspect[T, R, introspected_cached_autoproperty[T, R, S]],
        setter: _automethod_setter_cache_introspect[T, R, S, introspected_cached_autoproperty[T, R, S]]|None = None,
        deleter: _automethod_deleter_cache_introspect[T, introspected_cached_autoproperty[T, R, S]]|None = None,
        *,
        cache_default: R= _NoValue,
        introspect: Literal[True],
        check_metaclass: bool = True,
    ) -> introspected_cached_autoproperty[T, R, S]: ...

    @overload
    def cached(self,
        getter: _instancemethod_getter_cache[T, R],
        setter: _instancemethod_setter_cache[T, R, S]|None = None,
        deleter: _instancemethod_deleter_cache[T]|None = None,
        *,
        cache_default: R= _NoValue,
        introspect: Literal[False] = False,
        check_metaclass: bool = True,
    ) -> cached_instanceproperty[T, R, S]: ...

    @overload
    def cached(self,
        getter: _instancemethod_getter_cache_introspect[T, R, introspected_cached_classproperty[T, R, S]],
        setter: _instancemethod_setter_cache_introspect[T, R, S, introspected_cached_classproperty[T, R, S]]|None = None,
        deleter: _instancemethod_deleter_cache_introspect[T, introspected_cached_classproperty[T, R, S]]|None = None,
        *,
        cache_default: R= _NoValue,
        introspect: Literal[True],
        check_metaclass: bool = True,
    ) -> introspected_cached_instanceproperty[T, R, S]: ...

    @overload
    def cached(self,
        getter: _classmethod_getter_cache[T, R],
        setter: _classmethod_setter_cache[T, R, S]|None = None,
        deleter: _classmethod_deleter_cache[T]|None = None,
        *,
        cache_default: R= _NoValue,
        introspect: Literal[False] = False,
        check_metaclass: bool = True,
    ) -> cached_classproperty[T, R, S]: ...

    @overload
    def cached(self,
        getter: _classmethod_getter_cache_introspect[T, R, introspected_cached_classproperty[T, R, S]],
        setter: _classmethod_setter_cache_introspect[T, R, S, introspected_cached_classproperty[T, R, S]]|None = None,
        deleter: _classmethod_deleter_cache_introspect[T, introspected_cached_classproperty[T, R, S]]|None = None,
        *,
        cache_default: R= _NoValue,
        introspect: Literal[True],
        check_metaclass: bool = True,
    ) -> introspected_cached_classproperty[T, R, S]: ...

    @overload
    def cached(self,
        getter: _staticmethod_getter_cache[R],
        setter: _staticmethod_setter_cache[R, S]|None = None,
        deleter: _staticmethod_deleter_cache|None = None,
        *,
        cache_default: R= _NoValue,
        introspect: Literal[False] = False,
        check_metaclass: bool = True,
    ) -> cached_staticproperty[R, S]: ...

    @overload
    def cached(self,
        getter: _staticmethod_getter_cache_introspect[R, introspected_cached_staticproperty[R, S]],
        setter: _staticmethod_setter_cache_introspect[R, S, introspected_cached_staticproperty[R, S]]|None = None,
        deleter: _staticmethod_deleter_cache_introspect[introspected_cached_staticproperty[R, S]]|None = None,
        *,
        cache_default: R= _NoValue,
        introspect: Literal[True],
        check_metaclass: bool = True,
    ) -> introspected_cached_staticproperty[R, S]: ...

    @overload
    def cached(self,
        getter: None = None,
        setter: None = None,
        deleter: None = None,
        *,
        cache_default: R= _NoValue,
        introspect: Literal[False] = False,
        check_metaclass: bool = True,
    ) -> (
        Callable[[_classmethod_getter_cache[T, R]], cached_classproperty[T, R, S]] |
        Callable[[_instancemethod_getter_cache[T, R]], cached_classproperty[T, R, S]] |
        Callable[[_staticmethod_getter_cache[R]], cached_staticproperty[R, S]]
    ): ...

    @overload
    def cached(self,
        getter: None = None,
        setter: None = None,
        deleter: None = None,
        *,
        cache_default: R= _NoValue,
        introspect: Literal[True],
        check_metaclass: bool = True,
    ) -> (
        Callable[[_classmethod_getter_cache_introspect[T, R, introspected_cached_classproperty[T, R, S]]], introspected_cached_classproperty[T, R, S]] |
        Callable[[_instancemethod_getter_cache_introspect[T, R, introspected_cached_classproperty[T, R, S]]], introspected_cached_classproperty[T, R, S]] |
        Callable[[_staticmethod_getter_cache_introspect[R, introspected_cached_staticproperty[R, S]]], introspected_cached_staticproperty[R, S]]
    ): ...

    def cached(self, *args: Any, **kwargs: Any) -> Any:
        return self._create_unknown(*args, cached=True, **kwargs)


    # --- introspected ---

    @overload
    def introspected(self,
        getter: _automethod_getter_introspect[T, R, introspected_autoproperty[T, R, S]],
        setter: _automethod_setter_introspect[T, S, introspected_autoproperty[T, R, S]]|None=None,
        deleter: _automethod_deleter_introspect[T, introspected_autoproperty[T, R, S]]|None=None,
        *,
        cache: Literal[False]=False,
        check_metaclass: bool=True,
    ) -> introspected_autoproperty[T, R, S]: ...

    @overload
    def introspected(self,
        getter: _automethod_getter_cache_introspect[T, R, introspected_cached_autoproperty[T, R, S]],
        setter: _automethod_setter_cache_introspect[T, R, S, introspected_cached_autoproperty[T, R, S]]|None=None,
        deleter: _automethod_deleter_cache_introspect[T, introspected_cached_autoproperty[T, R, S]]|None=None,
        *,
        cache: Literal[True],
        cache_default: R=_NoValue,
        check_metaclass: bool=True,
    ) -> introspected_cached_autoproperty[T, R, S]: ...

    @overload
    def introspected(self,
        getter: _instancemethod_getter_introspect[T, R, introspected_instanceproperty[T, R, S]],
        setter: _instancemethod_setter_introspect[T, S, introspected_instanceproperty[T, R, S]]|None=None,
        deleter: _instancemethod_deleter_introspect[T, introspected_instanceproperty[T, R, S]]|None=None,
        *,
        cache: Literal[False]=False,
        check_metaclass: bool=True,
    ) -> introspected_instanceproperty[T, R, S]: ...

    @overload
    def introspected(self,
        getter: _instancemethod_getter_cache_introspect[T, R, introspected_cached_instanceproperty[T, R, S]],
        setter: _instancemethod_setter_cache_introspect[T, R, S, introspected_cached_instanceproperty[T, R, S]]|None=None,
        deleter: _instancemethod_deleter_cache_introspect[T, introspected_cached_instanceproperty[T, R, S]]|None=None,
        *,
        cache: Literal[True],
        cache_default: R=_NoValue,
        check_metaclass: bool=True,
    ) -> introspected_cached_instanceproperty[T, R, S]: ...

    @overload
    def introspected(self,
        getter: _classmethod_getter_introspect[T, R, introspected_classproperty[T, R, S]],
        setter: _classmethod_setter_introspect[T, S, introspected_classproperty[T, R, S]]|None=None,
        deleter: _classmethod_deleter_introspect[T, introspected_classproperty[T, R, S]]|None=None,
        *,
        cache: Literal[False]=False,
        check_metaclass: bool=True,
    ) -> introspected_classproperty[T, R, S]: ...

    @overload
    def introspected(self,
        getter: _classmethod_getter_cache_introspect[T, R, introspected_cached_classproperty[T, R, S]],
        setter: _classmethod_setter_cache_introspect[T, R, S, introspected_cached_classproperty[T, R, S]]|None=None,
        deleter: _classmethod_deleter_cache_introspect[T, introspected_cached_classproperty[T, R, S]]|None=None,
        *,
        cache: Literal[True],
        cache_default: R=_NoValue,
        check_metaclass: bool=True,
    ) -> introspected_cached_classproperty[T, R, S]: ...

    @overload
    def introspected(self,
        getter: _staticmethod_getter_introspect[R, introspected_staticproperty[R, S]],
        setter: _staticmethod_setter_introspect[S, introspected_staticproperty[R, S]]|None=None,
        deleter: _staticmethod_deleter_introspect[introspected_staticproperty[R, S]]|None=None,
        *,
        cache: Literal[False]=False,
        check_metaclass: bool=True,
    ) -> introspected_staticproperty[R, S]: ...

    @overload
    def introspected(self,
        getter: _staticmethod_getter_cache_introspect[R, introspected_staticproperty[R, S]],
        setter: _staticmethod_setter_cache_introspect[R, S, introspected_staticproperty[R, S]]|None=None,
        deleter: _staticmethod_deleter_cache_introspect[introspected_staticproperty[R, S]]|None=None,
        *,
        cache: Literal[True],
        cache_default: R=_NoValue,
        check_metaclass: bool=True,
    ) -> introspected_cached_staticproperty[R, S]: ...

    @overload
    def introspected(self,
        getter: None = None,
        setter: None = None,
        deleter: None = None,
        *,
        cache: Literal[False]=False,
        check_metaclass: bool=True,
    ) -> (
        Callable[[_classmethod_getter_introspect[T, R, introspected_classproperty[T, R, S]]], introspected_classproperty[T, R, S]] |
        Callable[[_instancemethod_getter_introspect[T, R, introspected_classproperty[T, R, S]]], introspected_classproperty[T, R, S]] |
        Callable[[_staticmethod_getter_introspect[R, introspected_staticproperty[R, S]]], introspected_staticproperty[R, S]]
    ): ...

    @overload
    def introspected(self,
        getter: None = None,
        setter: None = None,
        deleter: None = None,
        *,
        cache: Literal[True],
        cache_default: R=_NoValue,
        check_metaclass: bool=True,
    ) -> (
        Callable[[_classmethod_getter_cache_introspect[T, R, introspected_cached_classproperty[T, R, S]]], introspected_cached_classproperty[T, R, S]] |
        Callable[[_instancemethod_getter_cache_introspect[T, R, introspected_cached_classproperty[T, R, S]]], introspected_cached_classproperty[T, R, S]] |
        Callable[[_staticmethod_getter_cache_introspect[R, introspected_cached_staticproperty[R, S]]], introspected_cached_staticproperty[R, S]]
    ): ...

    def introspected(self, *args: Any, **kwargs: Any) -> Any:
        return self._create_unknown(*args, introspected=True, **kwargs)
    
    # --- modification enablers ---

    def enable_setters(self, cls: Type[T]) -> Type[T]:
        return enable_propert_setters(cls)

    def enable_deleters(self, cls: Type[T]) -> Type[T]:
        return enable_propert_deleters(cls)

    def enable_modifications(self, cls: Type[T]) -> Type[T]:
        return enable_propert_modifications(cls)

propert = _propert_shorthand()
