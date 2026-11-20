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

.. _ZES_extension_pci_config:

====================================
 PCI Configuration State Extension
====================================

API
----

* Enumerations

    * ${s}_pci_config_ext_version_t

* Structures

    * ${s}_pci_config_ext_state_t

* Macros

    * ${S}_PCI_CONFIG_EXT_NAME

PCI Configuration State Overview
~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~

The PCI Configuration State extension reports the PCI Express parity error counters of
a device and the current training state of its link.

Checking Extension Support
~~~~~~~~~~~~~~~~~~~~~~~~~~

Query extension support via ${s}DriverGetExtensionProperties before use:

.. parsed-literal::

    uint32_t count = 0;
    ${s}DriverGetExtensionProperties(hDriver, &count, nullptr);

    ${s}_driver_extension_properties_t* props = (${s}_driver_extension_properties_t*)
        malloc(count * sizeof(${s}_driver_extension_properties_t));
    ${s}DriverGetExtensionProperties(hDriver, &count, props);

    bool supported = false;
    for (uint32_t i = 0; i < count; i++) {
        if (strcmp(props[i].name, ${S}_PCI_CONFIG_EXT_NAME) == 0) {
            supported = true;
            break;
        }
    }
    free(props);

If the extension is not reported, the driver ignores the extension structure in the
``pNext`` chain and the values returned in ${s}_pci_config_ext_state_t are not modified.

Querying the PCI Configuration State
~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~

To sample the parity error counters and the link training state, pass
${s}_pci_config_ext_state_t to ${s}DevicePciGetState as the ``pNext`` member of
${s}_pci_state_t.

.. parsed-literal::

    ${s}_pci_config_ext_state_t configState = {};
    configState.stype = ${S}_STRUCTURE_TYPE_PCI_CONFIG_EXT_STATE;
    configState.pNext = nullptr;

    ${s}_pci_state_t pciState = {};
    pciState.stype = ${S}_STRUCTURE_TYPE_PCI_STATE;
    pciState.pNext = &configState;

    if (${s}DevicePciGetState(hDevice, &pciState) == ${X}_RESULT_SUCCESS) {
        output("    LTSSM state:       0x%x\\n", configState.linkPresentState);
        output("    Parity errors:     downstream %u command, %u data\\n",
               configState.dsCommandParityErrors,
               configState.dsDataParityErrors);
        output("                       upstream %u command, %u data\\n",
               configState.usCommandParityErrors,
               configState.usDataParityErrors);
    }
