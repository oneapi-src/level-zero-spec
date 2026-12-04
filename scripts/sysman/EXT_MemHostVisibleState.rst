<%
import re
from templates import helper as th
%><%
    OneApi=tags['$OneApi']
    x=tags['$x']
    X=x.upper()
    s=tags['$s']
    S=s.upper()
%>
:orphan:

.. _ZES_extension_mem_host_visible_state:

======================================
 Memory Host Visible State Extension
======================================

API
----

* Enumerations

    * ${s}_mem_host_visible_state_ext_version_t

* Structures

    * ${s}_mem_host_visible_ext_state_t

* Macros

    * ${S}_MEM_HOST_VISIBLE_STATE_EXT_NAME

Memory Host Visible State Overview
~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~

The Memory Host Visible State extension reports the portion of a device local memory
module that the host can access directly, and how much of that portion is in use.
On some systems the host can map only part of the device local memory, so the host
visible size can be smaller than the size of the memory module.

Querying the Host Visible Memory
~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~

Pass ${s}_mem_host_visible_ext_state_t to ${s}MemoryGetState as the ``pNext`` member of
${s}_mem_state_t. The free host visible memory is ``hostVisibleSize - hostVisibleUsed``.

.. parsed-literal::

    ${s}_mem_host_visible_ext_state_t hostVisibleState = {};
    hostVisibleState.stype = ${S}_STRUCTURE_TYPE_MEM_HOST_VISIBLE_EXT_STATE;
    hostVisibleState.pNext = nullptr;

    ${s}_mem_state_t memState = {};
    memState.stype = ${S}_STRUCTURE_TYPE_MEM_STATE;
    memState.pNext = &hostVisibleState;

    if (${s}MemoryGetState(hMemory, &memState) == ${X}_RESULT_SUCCESS) {
        output("    Host visible size: %llu bytes\\n", hostVisibleState.hostVisibleSize);
        output("    Host visible used: %llu bytes\\n", hostVisibleState.hostVisibleUsed);
        output("    Host visible free: %llu bytes\\n",
               hostVisibleState.hostVisibleSize - hostVisibleState.hostVisibleUsed);
    }
