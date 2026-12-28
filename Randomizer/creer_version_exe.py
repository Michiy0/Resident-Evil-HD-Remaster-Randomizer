"""Informations de version de l'exe Windows (propriétés du fichier > Détails), pour PyInstaller (--version-file).

    python creer_version_exe.py <fichier de sortie>

La version est lue dans appli/version.py (VERSION) : version de la nouvelle appli (lancer.pyw). Un exe sans aucune information (éditeur, produit, version) est jugé
plus suspect par les antivirus à apprentissage automatique (VirusTotal, 08/12/2026 : Microsoft « Wacapew.C!ml »).
"""
import re
import sys
from pathlib import Path

ICI = Path(__file__).resolve().parent
version = re.search(r'^VERSION = "([^"]+)"', (ICI / "appli" / "version.py").read_text(encoding="utf-8"), re.M).group(1)
nombres = [int(n) for n in version.split(".")][:4]
nombres += [0] * (4 - len(nombres))
quatre = tuple(nombres)

texte = f"""# UTF-8
VSVersionInfo(
  ffi=FixedFileInfo(filevers={quatre}, prodvers={quatre}, mask=0x3f, flags=0x0, OS=0x40004, fileType=0x1,
                    subtype=0x0, date=(0, 0)),
  kids=[
    StringFileInfo([
      StringTable('040904B0', [
        StringStruct('CompanyName', 'Michiy0'),
        StringStruct('FileDescription', 'Resident Evil HD Remaster Randomizer'),
        StringStruct('FileVersion', '{version}'),
        StringStruct('InternalName', 'Resident Evil HD Remaster Randomizer'),
        StringStruct('LegalCopyright', '(C) 2026 Jojo / Michiyo (Michiy0) and contributors - GPL-3.0 - fan project, not affiliated with Capcom'),
        StringStruct('OriginalFilename', 'Resident Evil HD Remaster Randomizer.exe'),
        StringStruct('ProductName', 'Resident Evil HD Remaster Randomizer'),
        StringStruct('ProductVersion', '{version}'),
        StringStruct('Comments', 'https://github.com/Michiy0/Resident-Evil-HD-Remaster-Randomizer')])
    ]),
    VarFileInfo([VarStruct('Translation', [1033, 1200])])
  ]
)
"""
Path(sys.argv[1]).write_text(texte, encoding="utf-8")
print(f"Informations de version {version} -> {sys.argv[1]}")
