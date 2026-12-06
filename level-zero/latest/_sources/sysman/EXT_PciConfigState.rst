
:orphan:

.. _ZES_extension_pci_config:

====================================
 PCI Configuration State Extension
====================================

.. rst-class:: ext-version

*Introduced in Level Zero version 1.22*

API
----

* Enumerations

    * :ref:`zes-pci-config-ext-version-t`

* Structures

    * :ref:`zes-pci-config-ext-state-t`

* Macros

    * ZES_PCI_CONFIG_EXT_NAME

PCI Configuration State Overview
~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~

The PCI Configuration State extension reports the PCI Express parity error counters of
a device and the current training state of its link.

Checking Extension Support
~~~~~~~~~~~~~~~~~~~~~~~~~~

Query extension support via :ref:`zesDriverGetExtensionProperties` before use:

.. parsed-literal::

    uint32_t count = 0;
    :ref:`zesDriverGetExtensionProperties`\(hDriver, &count, nullptr);

    :ref:`zes-driver-extension-properties-t`\* props = (:ref:`zes-driver-extension-properties-t`\*)
        malloc(count * sizeof(:ref:`zes-driver-extension-properties-t`\));
    :ref:`zesDriverGetExtensionProperties`\(hDriver, &count, props);

    bool supported = false;
    for (uint32_t i = 0; i < count; i++) {
        if (strcmp(props[i].name, ZES_PCI_CONFIG_EXT_NAME) == 0) {
            supported = true;
            break;
        }
    }
    free(props);

If the extension is not reported, the driver ignores the extension structure in the
``pNext`` chain and the values returned in :ref:`zes-pci-config-ext-state-t` are not modified.

Querying the PCI Configuration State
~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~

To sample the parity error counters and the link training state, pass
:ref:`zes-pci-config-ext-state-t` to :ref:`zesDevicePciGetState` as the ``pNext`` member of
:ref:`zes-pci-state-t`\.

.. parsed-literal::

    :ref:`zes-pci-config-ext-state-t` configState = {};
    configState.stype = :ref:`ZES_STRUCTURE_TYPE_PCI_CONFIG_EXT_STATE <zes-structure-type-t>`\;
    configState.pNext = nullptr;

    :ref:`zes-pci-state-t` pciState = {};
    pciState.stype = :ref:`ZES_STRUCTURE_TYPE_PCI_STATE <zes-structure-type-t>`\;
    pciState.pNext = &configState;

    if (:ref:`zesDevicePciGetState`\(hDevice, &pciState) == :ref:`ZE_RESULT_SUCCESS <ze-result-t>`\) {
        output("    LTSSM state:       0x%x\\n", configState.linkPresentState);
        output("    Parity errors:     downstream %u command, %u data\\n",
               configState.dsCommandParityErrors,
               configState.dsDataParityErrors);
        output("                       upstream %u command, %u data\\n",
               configState.usCommandParityErrors,
               configState.usDataParityErrors);
    }
