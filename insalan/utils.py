from typing import TypeAlias

from django_stubs_ext import StrOrPromise, FieldOpts




FieldSets: TypeAlias = list[tuple[StrOrPromise | None, FieldOpts]] | tuple[
    tuple[StrOrPromise | None, FieldOpts], ...
] | tuple[()]
