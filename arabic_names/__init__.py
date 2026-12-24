"""تحليل الأسماء العربية: أول واسم أب وعائلة، ألقاب، أسماء مركبة، وتوحيد للبحث."""

from .parser import (NameParts, clean_text, format_name, normalize, parse_name,
                     unique_names)

__version__ = "1.0.0"
__all__ = ["NameParts", "clean_text", "format_name", "normalize", "parse_name",
           "unique_names"]
