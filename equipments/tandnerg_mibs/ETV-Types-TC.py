#
# PySNMP MIB module ETV-Types-TC (http://pysnmp.sf.net)
# ASN.1 source file://.\Types.mib
# Produced by pysmi-0.1.4 at Thu Dec 14 21:31:32 2017
# On host ? platform ? version ? by user ?
# Using Python version 2.7.14 (v2.7.14:84471935ed, Sep 16 2017, 20:19:30) [MSC v.1500 32 bit (Intel)]
#
Integer, ObjectIdentifier, OctetString = mibBuilder.importSymbols("ASN1", "Integer", "ObjectIdentifier", "OctetString")
NamedValues, = mibBuilder.importSymbols("ASN1-ENUMERATION", "NamedValues")
ConstraintsUnion, SingleValueConstraint, ConstraintsIntersection, ValueSizeConstraint, ValueRangeConstraint = mibBuilder.importSymbols("ASN1-REFINEMENT", "ConstraintsUnion", "SingleValueConstraint", "ConstraintsIntersection", "ValueSizeConstraint", "ValueRangeConstraint")
NotificationGroup, ModuleCompliance = mibBuilder.importSymbols("SNMPv2-CONF", "NotificationGroup", "ModuleCompliance")
Integer32, MibScalar, MibTable, MibTableRow, MibTableColumn, NotificationType, MibIdentifier, IpAddress, TimeTicks, Counter64, Unsigned32, iso, Gauge32, ModuleIdentity, ObjectIdentity, Bits, Counter32 = mibBuilder.importSymbols("SNMPv2-SMI", "Integer32", "MibScalar", "MibTable", "MibTableRow", "MibTableColumn", "NotificationType", "MibIdentifier", "IpAddress", "TimeTicks", "Counter64", "Unsigned32", "iso", "Gauge32", "ModuleIdentity", "ObjectIdentity", "Bits", "Counter32")
DisplayString, TextualConvention = mibBuilder.importSymbols("SNMPv2-TC", "DisplayString", "TextualConvention")
class Uint8(Integer32):
    subtypeSpec = Integer32.subtypeSpec + ValueRangeConstraint(0, 255)

class Uint16(Integer32):
    subtypeSpec = Integer32.subtypeSpec + ValueRangeConstraint(0, 65535)

class Uint32(Unsigned32):
    subtypeSpec = Unsigned32.subtypeSpec + ValueRangeConstraint(0, 4294967295)

class SlotNumber(Integer32):
    subtypeSpec = Integer32.subtypeSpec + ValueRangeConstraint(0, 19)

class SmartcardSlot(Integer32):
    subtypeSpec = Integer32.subtypeSpec + ValueRangeConstraint(1, 32)

class PIDNumber(Integer32):
    subtypeSpec = Integer32.subtypeSpec + ValueRangeConstraint(0, 8191)

class RowStatus(Integer32):
    subtypeSpec = Integer32.subtypeSpec + SingleValueConstraint(1, 2, 3, 4, 5, 6)
    namedValues = NamedValues(("active", 1), ("notInService", 2), ("notReady", 3), ("createAndGo", 4), ("createAndWait", 5), ("destroy", 6))

class ModuleType(Integer32):
    subtypeSpec = Integer32.subtypeSpec + SingleValueConstraint(1, 2, 3, 4, 5, 6, 7, 8, 9, 10, 11, 12, 13, 14, 15, 16, 17, 18, 19, 20, 21, 22, 23, 24, 25, 26, 27, 28, 29, 30, 31, 32, 101, 102, 201, 202, 203, 204, 300, 301, 302)
    namedValues = NamedValues(("compositeAudio", 1), ("compositeVideo", 2), ("dvbAsi", 3), ("ethernet", 4), ("qpsk", 5), ("qam", 6), ("upconverter", 7), ("atm", 8), ("dvbSpi", 9), ("referenceClock", 10), ("ofdmIf", 11), ("ofdmBaseband", 12), ("ofdmUhf", 13), ("gps1Pps", 14), ("externalAlarm", 15), ("aRow", 16), ("bRow", 17), ("satIF", 18), ("aux", 19), ("data", 20), ("serialVideo", 21), ("remoteControl", 22), ("audio", 23), ("ssi", 24), ("optical-asi", 25), ("g703MkII", 26), ("pos", 27), ("smpte310", 28), ("cRow", 29), ("serialVideoHD", 30), ("gpi", 31), ("sVideo", 32), ("plex-encoder", 101), ("plex-advEncoder", 102), ("plex-mcm", 201), ("plex-trm", 202), ("plex-scm", 203), ("plex-fan", 204), ("qpsk-s2", 300), ("qpsk-s2-if", 301), ("vsb", 302))

mibBuilder.exportSymbols("ETV-Types-TC", SmartcardSlot=SmartcardSlot, RowStatus=RowStatus, Uint16=Uint16, ModuleType=ModuleType, PIDNumber=PIDNumber, Uint32=Uint32, Uint8=Uint8, SlotNumber=SlotNumber)
