#
# PySNMP MIB module RX-DUAL-GIGE (http://pysnmp.sf.net)
# ASN.1 source file://.\rxDualGigE.mib
# Produced by pysmi-0.1.4 at Thu Dec 14 23:07:46 2017
# On host ? platform ? version ? by user ?
# Using Python version 2.7.14 (v2.7.14:84471935ed, Sep 16 2017, 20:19:30) [MSC v.1500 32 bit (Intel)]
#
Integer, ObjectIdentifier, OctetString = mibBuilder.importSymbols("ASN1", "Integer", "ObjectIdentifier", "OctetString")
NamedValues, = mibBuilder.importSymbols("ASN1-ENUMERATION", "NamedValues")
ConstraintsUnion, SingleValueConstraint, ConstraintsIntersection, ValueSizeConstraint, ValueRangeConstraint = mibBuilder.importSymbols("ASN1-REFINEMENT", "ConstraintsUnion", "SingleValueConstraint", "ConstraintsIntersection", "ValueSizeConstraint", "ValueRangeConstraint")
modules, = mibBuilder.importSymbols("ETV-Base-MIB", "modules")
NotificationGroup, ModuleCompliance = mibBuilder.importSymbols("SNMPv2-CONF", "NotificationGroup", "ModuleCompliance")
Integer32, MibScalar, MibTable, MibTableRow, MibTableColumn, NotificationType, MibIdentifier, IpAddress, TimeTicks, Counter64, Unsigned32, iso, Gauge32, ModuleIdentity, ObjectIdentity, Bits, Counter32 = mibBuilder.importSymbols("SNMPv2-SMI", "Integer32", "MibScalar", "MibTable", "MibTableRow", "MibTableColumn", "NotificationType", "MibIdentifier", "IpAddress", "TimeTicks", "Counter64", "Unsigned32", "iso", "Gauge32", "ModuleIdentity", "ObjectIdentity", "Bits", "Counter32")
DisplayString, TextualConvention = mibBuilder.importSymbols("SNMPv2-TC", "DisplayString", "TextualConvention")
etv_rxDualGigE = MibIdentifier((1, 3, 6, 1, 4, 1, 1773, 1, 3, 1087)).setLabel("etv-rxDualGigE")
rcMLR = MibScalar((1, 3, 6, 1, 4, 1, 1773, 1, 3, 1087, 1), Integer32().subtype(subtypeSpec=SingleValueConstraint(1)).clone(namedValues=NamedValues(("initialVersion", 1)))).setMaxAccess("readonly")
if mibBuilder.loadTexts: rcMLR.setStatus('mandatory')
rcDF = MibScalar((1, 3, 6, 1, 4, 1, 1773, 1, 3, 1087, 2), Integer32().subtype(subtypeSpec=SingleValueConstraint(1)).clone(namedValues=NamedValues(("initialVersion", 1)))).setMaxAccess("readonly")
if mibBuilder.loadTexts: rcDF.setStatus('mandatory')
mibBuilder.exportSymbols("RX-DUAL-GIGE", rcMLR=rcMLR, etv_rxDualGigE=etv_rxDualGigE, rcDF=rcDF)
