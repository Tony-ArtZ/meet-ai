# -*- mode: python ; coding: utf-8 -*-
"""
PyInstaller spec file for Meet AI application.
This file configures how the application is bundled into an executable.
"""

block_cipher = None

import sys
from pathlib import Path

# Get the project root directory
project_root = Path.cwd()

# Build datas list dynamically
datas_list = []
if Path('data').exists():
    datas_list.append(('data', 'data'))
if Path('.env').exists():
    datas_list.append(('.env', '.'))
if Path('README.md').exists():
    datas_list.append(('README.md', '.'))
if Path('QUICKREF.md').exists():
    datas_list.append(('QUICKREF.md', '.'))
if Path('USAGE_GUIDE.md').exists():
    datas_list.append(('USAGE_GUIDE.md', '.'))

a = Analysis(
    ['main.py'],
    pathex=[str(project_root)],
    binaries=[],
    datas=datas_list,
    hiddenimports=[
        # Core dependencies
        'customtkinter',
        'google.generativeai',
        'speech_recognition',
        'pyaudio',
        'pyaudiowpatch',
        'numpy',
        'matplotlib',
        'PIL',
        'dotenv',
        'pydantic',
        'bs4',
        'requests',
        'selenium',
        'chromadb',
        'langchain',
        'langchain_community',
        'lxml',
        'requests_html',
        'playwright',
        'linkedin_scraper',
        'seleniumwire',
        # Additional hidden imports
        'tiktoken_ext.openai_public',
        'tiktoken_ext',
        'chromadb.api',
        'chromadb.config',
        'sqlite3',
        'pysqlite3',
        # Selenium related
        'selenium.webdriver.edge.service',
        'selenium.webdriver.edge.options',
        'selenium.webdriver.common.by',
        'selenium.webdriver.support.ui',
        'selenium.webdriver.support.expected_conditions',
        # Tkinter components
        'tkinter',
        'tkinter.messagebox',
        '_tkinter',
    ],
    hookspath=[],
    hooksconfig={},
    runtime_hooks=[],
    excludes=[
        'pytest',
        'test',
        'tests',
    ],
    win_no_prefer_redirects=False,
    win_private_assemblies=False,
    cipher=block_cipher,
    noarchive=False,
)

pyz = PYZ(a.pure, a.zipped_data, cipher=block_cipher)

exe = EXE(
    pyz,
    a.scripts,
    [],
    exclude_binaries=True,
    name='MeetAI',
    debug=False,
    bootloader_ignore_signals=False,
    strip=False,
    upx=True,
    console=True,  # Set to False to hide console window
    disable_windowed_traceback=False,
    argv_emulation=False,
    target_arch=None,
    codesign_identity=None,
    entitlements_file=None,
    icon=None,  # Add icon path here if you have one: 'icon.ico'
)

coll = COLLECT(
    exe,
    a.binaries,
    a.zipfiles,
    a.datas,
    strip=False,
    upx=True,
    upx_exclude=[],
    name='MeetAI',
)
