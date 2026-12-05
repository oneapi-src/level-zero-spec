<%!
# Copyright (C) 2026 Intel Corporation
# SPDX-License-Identifier: MIT
import re
from templates import helper as th
%><%page args="paginator='', hidden_toctree=None, heading_prefix=None, usage=None"/>\
<%
    # `title` and `objects` are passed in by generate_rst (one call per class/family page).
    # `title` is the page H1 (tier-qualified for ext/exp, e.g. "External Semaphore - Extensions");
    # `heading_prefix` prefixes the section headings ("External Semaphore - Extension Structures").
    # `paginator` is a prebuilt raw-HTML pager (empty for single-page classes).
    # `hidden_toctree` (page 1 of a paginated class only) lists the overflow page slugs so they
    # stay in the doc tree -- keeps the nav branch highlighted on those pages -- without appearing
    # as separate tier-index nav entries.
    n = namespace
    if heading_prefix is None:
        heading_prefix = title
    if hidden_toctree is None:
        hidden_toctree = []
    if usage is None:
        usage = {}
    title_bar = "=" * max(60, len(title))
%>\
${title_bar}
${title}
${title_bar}
%if hidden_toctree:

.. toctree::
   :hidden:

%for entry in hidden_toctree:
   ${entry}
%endfor

%endif
oneAPI Level Zero Specification - Version ${rev}

#################################################################
## Generate API documentation
## (The old in-page links table was removed -- the "In this class"
##  right sidebar now provides the full per-class index.)
#################################################################
## -------------------------
## Handles
## -------------------------
<%isempty = True%>
%for obj in objects:
%if re.match(r"handle", obj['type']):
%if isempty: # only display section title if there is content.
<%heading = heading_prefix + " Handles"%>\
${heading}
${"=" * len(heading)}
<%isempty = False%>
%endif
<%tname = th.make_type_name(n, tags, obj)%>\

.. _${tname.replace("_", "-")}:

${tname}
${"-" * len(tname)}

.. rst-class:: api-version

*Added in version ${obj.get('version', '1.0')}*
%if obj.get('deprecated'):

.. rst-class:: api-deprecated

${th.make_deprecated_rst(n, tags, obj, meta)}
%endif
%if obj['name'] in usage:

${usage[obj['name']]}
%endif

## Opaque declaration: hides the "struct _x *" / alias typedef (not useful to
## readers) and keeps the link target for signatures.
<%hdesc = th.subt(n, tags, obj['desc']).rstrip()%>\
.. cpp:type:: ${tname}

    ${hdesc if hdesc.endswith('.') else hdesc + '.'}

%endif
%endfor # obj in objects

#################################################################
## -------------------------
## Functions
## -------------------------
<%isempty = True%>
%for obj in objects:
%if re.match(r"function", obj['type']) and ("condition" not in obj):
%if isempty: # only display section title if there is content.
<%heading = heading_prefix + " Functions"%>\
${heading}
${"=" * len(heading)}
<%isempty = False%>
%endif
<%fname = th.make_func_name(n, tags, obj)%>\

.. _${fname.replace("_", "-")}:

${fname}
${"-" * len(fname)}

.. rst-class:: api-version

*Added in version ${obj.get('version', '1.0')}*
%if obj.get('deprecated'):

.. rst-class:: api-deprecated

${th.make_deprecated_rst(n, tags, obj, meta)}
%endif

.. doxygenfunction:: ${fname}
    :project: LevelZero

%endif
%endfor # obj in objects

#################################################################
## -------------------------
## Enums
## -------------------------
<%isempty = True%>
%for obj in objects:
%if re.match(r"enum", obj['type']):
%if isempty: # only display section title if there is content.
<%heading = heading_prefix + " Enums"%>\
${heading}
${"=" * len(heading)}
<%isempty = False%>
%endif
<%tname = th.make_type_name(n, tags, obj)%>\

.. _${tname.replace("_", "-")}:

${tname}
${"-" * len(tname)}

.. rst-class:: api-version

*Added in version ${obj.get('version', '1.0')}*
%if obj.get('deprecated'):

.. rst-class:: api-deprecated

${th.make_deprecated_rst(n, tags, obj, meta)}
%endif
%if obj['name'] in usage:

${usage[obj['name']]}
%endif

%if th.type_traits.is_flags(obj['name']):
## Declare the flags typedef so member types can link to it.
.. doxygentypedef:: ${tname}
    :project: LevelZero

%endif
.. doxygenenum:: ${th.make_enum_name(n, tags, obj)}
    :project: LevelZero

%endif
%endfor # obj in objects
#################################################################
## -------------------------
## Typedefs
## -------------------------
<%isempty = True%>
%for obj in objects:
%if re.match(r"typedef", obj['type']):
%if isempty: # only display section title if there is content.
<%heading = heading_prefix + " Typedefs"%>\
${heading}
${"=" * len(heading)}
<%isempty = False%>
%endif
<%tname = th.make_type_name(n, tags, obj)%>\

.. _${tname.replace("_", "-")}:

${tname}
${"-" * len(tname)}

.. rst-class:: api-version

*Added in version ${obj.get('version', '1.0')}*
%if obj.get('deprecated'):

.. rst-class:: api-deprecated

${th.make_deprecated_rst(n, tags, obj, meta)}
%endif
%if obj['name'] in usage:

${usage[obj['name']]}
%endif

.. doxygentypedef:: ${tname}
    :project: LevelZero

%endif
%endfor # obj in objects
#################################################################
## -------------------------
## Callbacks (function-pointer typedefs in the header)
## -------------------------
<%isempty = True%>
%for obj in objects:
%if re.match(r"callback", obj['type']):
%if isempty: # only display section title if there is content.
<%heading = heading_prefix + " Callbacks"%>\
${heading}
${"=" * len(heading)}
<%isempty = False%>
%endif
<%tname = th.make_type_name(n, tags, obj)%>\

.. _${tname.replace("_", "-")}:

${tname}
${"-" * len(tname)}

.. rst-class:: api-version

*Added in version ${obj.get('version', '1.0')}*
%if obj.get('deprecated'):

.. rst-class:: api-deprecated

${th.make_deprecated_rst(n, tags, obj, meta)}
%endif
%if obj['name'] in usage:

${usage[obj['name']]}
%endif

.. doxygentypedef:: ${tname}
    :project: LevelZero

%endif
%endfor # obj in objects
#################################################################
## -------------------------
## Structs/Unions
## -------------------------
 <%isempty = True%>
%for obj in objects:
%if re.match(r"struct|union", obj['type']):
%if isempty: # only display section title if there is content.
<%heading = heading_prefix + " Structures"%>\
${heading}
${"=" * len(heading)}
<%isempty = False%>
%endif
<%tname = th.make_type_name(n, tags, obj)%>\

.. _${tname.replace("_", "-")}:

${tname}
${"-" * len(tname)}

.. rst-class:: api-version

*Added in version ${obj.get('version', '1.0')}*
%if obj.get('deprecated'):

.. rst-class:: api-deprecated

${th.make_deprecated_rst(n, tags, obj, meta)}
%endif
%if obj['name'] in usage:

${usage[obj['name']]}
%endif

%if re.match(r"struct", obj['type']):
.. doxygenstruct:: ${tname}
    :project: LevelZero
    :members:
    :undoc-members:
%endif
%if re.match(r"union", obj['type']):
.. doxygenunion:: ${tname}
    :project: LevelZero
%endif

%endif
%endfor # obj in objects
#################################################################
## Bottom paginator (only when the class spans multiple pages)
#################################################################
%if paginator:

.. raw:: html

   ${paginator}
%endif
