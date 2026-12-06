
:orphan:

.. _ZES_extension_mem_host_visible_state:

======================================
 Memory Host Visible State Extension
======================================

.. rst-class:: ext-version

*Introduced in Level Zero version 1.22*

API
----

* Enumerations

    * :ref:`zes-mem-host-visible-state-ext-version-t`

* Structures

    * :ref:`zes-mem-host-visible-ext-state-t`

* Macros

    * ZES_MEM_HOST_VISIBLE_STATE_EXT_NAME

Memory Host Visible State Overview
~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~

The Memory Host Visible State extension reports the portion of a device local memory
module that the host can access directly, and how much of that portion is in use.
On some systems the host can map only part of the device local memory, so the host
visible size can be smaller than the size of the memory module.

Querying the Host Visible Memory
~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~

Pass :ref:`zes-mem-host-visible-ext-state-t` to :ref:`zesMemoryGetState` as the ``pNext`` member of
:ref:`zes-mem-state-t`\. The free host visible memory is ``hostVisibleSize - hostVisibleUsed``.

.. parsed-literal::

    :ref:`zes-mem-host-visible-ext-state-t` hostVisibleState = {};
    hostVisibleState.stype = :ref:`ZES_STRUCTURE_TYPE_MEM_HOST_VISIBLE_EXT_STATE <zes-structure-type-t>`\;
    hostVisibleState.pNext = nullptr;

    :ref:`zes-mem-state-t` memState = {};
    memState.stype = :ref:`ZES_STRUCTURE_TYPE_MEM_STATE <zes-structure-type-t>`\;
    memState.pNext = &hostVisibleState;

    if (:ref:`zesMemoryGetState`\(hMemory, &memState) == :ref:`ZE_RESULT_SUCCESS <ze-result-t>`\) {
        output("    Host visible size: %llu bytes\\n", hostVisibleState.hostVisibleSize);
        output("    Host visible used: %llu bytes\\n", hostVisibleState.hostVisibleUsed);
        output("    Host visible free: %llu bytes\\n",
               hostVisibleState.hostVisibleSize - hostVisibleState.hostVisibleUsed);
    }
