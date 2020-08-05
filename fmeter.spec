# -*- mode: python ; coding: utf-8 -*-
import PyInstaller.config
block_cipher = None

# Set the dist folder
PyInstaller.config.CONF['distpath'] = "./distribution/opt"

a = Analysis(['manage.py'],
             pathex=['/home/kristofg/git/fmeter'],
             binaries=[],
             datas=[
                ('equipments/fmeter.yaml', 'equipments/'),
                ('fmeter.sh', '.'),
                ('changelog', '.'),
             ],
             hiddenimports=[
                'engineio.async_eventlet',

                'pyvisa-sim',
                'pyvisa-py',
                'pysnmp',
                'pysnmp.hlapi',
                'pymodbus3',
                'pymodbus3.client',
                'pymodbus3.client.common',
                'pymodbus3.client.sync',

                'dns.dnssec',
                'dns.e164',
                'dns.edns',
                'dns.entropy',
                'dns.exception',
                'dns.flags',
                'dns.grange',
                'dns.hash',
                'dns.inet',
                'dns.ipv4',
                'dns.ipv6',
                'dns.message',
                'dns.name',
                'dns.namedict',
                'dns.node',
                'dns.opcode',
                'dns.query',
                'dns.rcode',
                'dns.rdata',
                'dns.rdataclass',
                'dns.rdataset',
                'dns.rdatatype',
                'dns.renderer',
                'dns.resolver',
                'dns.reversename',
                'dns.rrset',
                'dns.set',
                'dns.tokenizer',
                'dns.tsig',
                'dns.tsigkeyring',
                'dns.ttl',
                'dns.update',
                'dns.version',
                'dns.wiredata',
                'dns.zone'
            ],
             hookspath=[],
             runtime_hooks=[],
             excludes=[],
             win_no_prefer_redirects=False,
             win_private_assemblies=False,
             cipher=block_cipher,
             noarchive=False)

a.datas += Tree('fmeter/templates', prefix='fmeter/templates', typecode='DATA')
a.datas += Tree('fmeter/translations', prefix='fmeter/translations', typecode='DATA')
a.datas += Tree('fmeter/static', prefix='fmeter/static', typecode='DATA')
a.datas += Tree('equipments', prefix='equipments', typecode='DATA')
a.datas += Tree('.git', prefix='.git', typecode='DATA')

pyz = PYZ(
    a.pure,
    a.zipped_data,
    cipher=block_cipher
)

exe = EXE(
    pyz,
    a.scripts,
    [],
    exclude_binaries=True,
    name='manage',
    debug=False,
    bootloader_ignore_signals=False,
    strip=False,
    upx=True,
    console=True
)

coll = COLLECT(
    exe,
    a.binaries,
    a.zipfiles,
    a.datas,
    strip=False,
    upx=True,
    upx_exclude=[],
    name='fmeter'
)
